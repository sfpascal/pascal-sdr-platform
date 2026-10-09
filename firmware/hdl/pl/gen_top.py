"""Generate the PL bring-up top (pascal_top.v) and GTH/timing XDC from hardware/pinout/pascal_pl_pins.csv.

Every PL pin in the plan is instantiated so that synthesis, placement, DRC and power analysis see the real
I/O load. Low-speed pins go to PS EMIO GPIO; GTH lanes go to two jesd204_phy instances fed by an LFSR, with
the same lane rates and PLL as the firmware (profile tx_bw200_ir245p76_rx_bw200_or245p76_orx_bw200_or245p76):
  RX  framer A  SERDOUTA/B -> GTH RX0/1  L=2  9.8304 Gb/s  QPLL0 D=1  link clk 245.76 MHz
  ORx framer B  SERDOUTC/D -> GTH RX2/3  L=2  4.9152 Gb/s  QPLL0 D=2  link clk 122.88 MHz
  TX  deframer  GTH TX0..3 -> SERDINA..D L=4  4.9152 Gb/s  QPLL0 D=2  link clk 122.88 MHz
QPLL0 VCO = 9.8304 GHz from MGTREFCLK0 245.76 MHz; jphy_rx owns GTHE4_COMMON, jphy_orx borrows it.
On -1Q the GTH CPLL is not offered at 9.8304 Gb/s, so every link sits on QPLL0.
Control pins follow the ADI ZCU102 ADRV9009 EMIO map that firmware/no-OS-pascal parameters.h uses
(GPIO number = 78 + EMIO bit); SPI goes to PS SPI0 over EMIO (SS0 = AD9528, SS1 = ADRV9009).
Remaining low-speed pins share the free EMIO bits round-robin, only so they are placed and loaded.
This is a pin/power validation design, not the ADI JESD datapath.
"""
import csv
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
CSV = REPO / "hardware" / "pinout" / "pascal_pl_pins.csv"

RGMII_MAP = {
    "rgmii_rxc": "rgmii_rxc", "rgmii_rx_ctl": "rgmii_rx_ctl",
    "rgmii_rxd0": "rgmii_rd[0]", "rgmii_rxd1": "rgmii_rd[1]", "rgmii_rxd2": "rgmii_rd[2]", "rgmii_rxd3": "rgmii_rd[3]",
    "rgmii_txc": "rgmii_txc", "rgmii_tx_ctl": "rgmii_tx_ctl",
    "rgmii_txd0": "rgmii_td[0]", "rgmii_txd1": "rgmii_td[1]", "rgmii_txd2": "rgmii_td[2]", "rgmii_txd3": "rgmii_td[3]",
    "mdio_mdc": "mdio_phy_mdc", "mdio_mdio": "mdio_phy_mdio_io",
}
NGPIO = 95
# EMIO bits fixed by firmware/no-OS-pascal/src/devices/adi_hal/parameters.h
EMIO_OUT = {
    "adrv9009_reset_b": 52, "adrv9009_test": 53,
    "adrv9009_rx2_enable": 54, "adrv9009_rx1_enable": 55,
    "adrv9009_tx2_enable": 56, "adrv9009_tx1_enable": 57,
    "ad9528_sysref_req": 58, "ad9528_reset_b": 59,
}
EMIO_IN = {"adrv9009_gpint": 51, "ad9528_status0": 61, "ad9528_status1": 62}
EMIO_IO = {f"adrv9009_gpio_{n:02d}": 32 + n for n in range(19)}
EMIO_RESERVED = {0, 1, 2, 3, 4, 60}  # 0: input XOR, 1..4: GTH status, 60: DAC FIFO bypass (PL-internal)
SPI_MAP = {
    "spi_clk": "spi0_sclk_o", "spi_mosi": "spi0_m_o", "spi_miso": "spi0_m_i",
    "spi_csn_ad9528": "spi0_ss_o_n", "spi_csn_adrv9009": "spi0_ss1_o_n",
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    gt = [r for r in rows if r["dir"] == "GT"]
    io = [r for r in rows if r["dir"] != "GT"]

    lvds_in, lvds_out, cin, cout, cio, eth, spi = [], [], [], [], [], [], []
    for r in io:
        p = r["port"]
        if p in RGMII_MAP:
            eth.append(r)
        elif p in SPI_MAP:
            spi.append(r)
        elif r["iostandard"] == "LVDS":
            if p.endswith("_p"):
                (lvds_in if r["dir"] == "IN" else lvds_out).append(p[:-2])
        elif r["dir"] == "IN":
            cin.append(p)
        elif r["dir"] == "OUT":
            cout.append(p)
        else:
            cio.append(p)

    ports, body = [], []
    for b in lvds_in:
        ports += [f"  input  wire {b}_p", f"  input  wire {b}_n"]
    for b in lvds_out:
        ports += [f"  output wire {b}_p", f"  output wire {b}_n"]
    ports += [f"  input  wire {p}" for p in cin]
    ports += [f"  output wire {p}" for p in cout]
    ports += [f"  inout  wire {p}" for p in cio]
    for r in eth + spi:
        d = {"IN": "input  wire", "OUT": "output wire", "INOUT": "inout  wire"}[r["dir"]]
        ports.append(f"  {d} {r['port']}")
    ports += ["  input  wire gth_refclk0_p", "  input  wire gth_refclk0_n"]
    for i in range(4):
        ports += [f"  input  wire gth_rx{i}_p", f"  input  wire gth_rx{i}_n",
                  f"  output wire gth_tx{i}_p", f"  output wire gth_tx{i}_n"]

    body.append(f"""  wire [{NGPIO-1}:0] gpio_i, gpio_o, gpio_t;
  wire pl_clk0;
  wire [0:0] pl_aresetn;
  wire [3:0] rgmii_rd, rgmii_td;
  wire rgmii_rxc, rgmii_rx_ctl, rgmii_txc, rgmii_tx_ctl, mdio_phy_mdc;
  wire spi0_sclk_o, spi0_m_o, spi0_ss_o_n, spi0_ss1_o_n;

  ps_wrapper u_ps (
    .emio_gpio_i(gpio_i), .emio_gpio_o(gpio_o), .emio_gpio_t(gpio_t),
    .spi0_sclk_i(1'b0), .spi0_sclk_o(spi0_sclk_o), .spi0_m_i(spi_miso), .spi0_m_o(spi0_m_o),
    .spi0_s_i(1'b0), .spi0_ss_i_n(1'b1), .spi0_ss_o_n(spi0_ss_o_n), .spi0_ss1_o_n(spi0_ss1_o_n),
    .mdio_phy_mdc(mdio_phy_mdc), .mdio_phy_mdio_io(mdio_mdio),
    .pl_aresetn(pl_aresetn), .pl_clk0(pl_clk0),
    .rgmii_rd(rgmii_rd), .rgmii_rx_ctl(rgmii_rx_ctl), .rgmii_rxc(rgmii_rxc),
    .rgmii_td(rgmii_td), .rgmii_tx_ctl(rgmii_tx_ctl), .rgmii_txc(rgmii_txc));
""")
    for r in eth:
        p, m = r["port"], RGMII_MAP[r["port"]]
        if p == "mdio_mdio":
            continue
        body.append(f"  assign {m if r['dir'] == 'IN' else p} = {p if r['dir'] == 'IN' else m};")
    for r in spi:
        if r["dir"] == "OUT":
            body.append(f"  assign {r['port']} = {SPI_MAP[r['port']]};")

    gi = ["1'b0"] * NGPIO
    gi[0] = "in_sync_meta[1]"
    for b in range(4):
        gi[1 + b] = f"gt_sync_meta[1][{b}]"
    used = set(EMIO_RESERVED) | set(EMIO_OUT.values()) | set(EMIO_IN.values()) | set(EMIO_IO.values())
    free = [b for b in range(NGPIO) if b not in used]
    k = 0

    def nxt():
        nonlocal k
        b = free[k % len(free)]
        k += 1
        return b

    # low-speed inputs not owned by firmware -> XOR reduce -> 2-flop sync -> gpio_i[0]
    ins = []
    for b in lvds_in:
        body.append(f"  wire {b}_i; IBUFDS #(.DIFF_TERM(\"FALSE\")) u_ib_{b} (.I({b}_p), .IB({b}_n), .O({b}_i));")
        ins.append(f"{b}_i")
    for p in cin:
        if p in EMIO_IN:
            gi[EMIO_IN[p]] = p
        else:
            ins.append(p)
    for b in lvds_out:
        body.append(f"  OBUFDS u_ob_{b} (.I(gpio_o[{nxt()}]), .O({b}_p), .OB({b}_n));")
    for p in cout:
        body.append(f"  assign {p} = gpio_o[{EMIO_OUT[p] if p in EMIO_OUT else nxt()}];")
    for p in cio:
        b = EMIO_IO[p] if p in EMIO_IO else nxt()
        body.append(f"  wire {p}_i; IOBUF u_io_{p} (.I(gpio_o[{b}]), .T(gpio_t[{b}]), .O({p}_i), .IO({p}));")
        if p in EMIO_IO:
            gi[b] = f"{p}_i"
        else:
            ins.append(f"{p}_i")
    missing = (set(EMIO_OUT) - set(cout)) | (set(EMIO_IN) - set(cin)) | (set(EMIO_IO) - set(cio)) | (set(SPI_MAP) - {r["port"] for r in spi})
    assert not missing, f"firmware-owned pins missing from CSV: {sorted(missing)}"
    body.append(f"""
  (* ASYNC_REG = "TRUE" *) reg [1:0] in_sync_meta = 2'b00;
  always @(posedge pl_clk0) in_sync_meta <= {{in_sync_meta[0], ^{{{', '.join(ins)}}}}};
""")

    # GTH: refclk -> QPLL0; link clocks = lane rate / 40 (RX 245.76 MHz, TX / ORx 122.88 MHz)
    body.append("""  wire refclk0, refclk0_div2, rx_link_clk, tx_link_clk;
  IBUFDS_GTE4 #(.REFCLK_HROW_CK_SEL(2'b00)) u_refclk0 (.I(gth_refclk0_p), .IB(gth_refclk0_n), .CEB(1'b0), .O(refclk0), .ODIV2(refclk0_div2));
  BUFG_GT u_rx_link_clk (.I(refclk0_div2), .CE(1'b1), .CEMASK(1'b0), .CLR(1'b0), .CLRMASK(1'b0), .DIV(3'd0), .O(rx_link_clk));
  BUFG_GT u_tx_link_clk (.I(refclk0_div2), .CE(1'b1), .CEMASK(1'b0), .CLR(1'b0), .CLRMASK(1'b0), .DIV(3'd1), .O(tx_link_clk));

  wire gt_rst = ~pl_aresetn[0];
  reg [31:0] lfsr = 32'h1;
  always @(posedge tx_link_clk) lfsr <= {lfsr[30:0], lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0]};

  wire [1:0] txp_a, txn_a, txp_b, txn_b;
  wire [63:0] rxd0, rxd1, rxd2, rxd3;
  wire tx_done_a, rx_done_a, tx_done_b, rx_done_b, qpll_lock, qpll_clk, qpll_refclk;
  // SERDOUTA/B (Rx framer) + SERDINA/B; owns QPLL0
  jphy_rx u_jphy_rx (
    .qpll0_refclk(refclk0), .drpclk(pl_clk0),
    .tx_reset_gt(gt_rst), .rx_reset_gt(gt_rst), .tx_sys_reset(gt_rst), .rx_sys_reset(gt_rst),
    .txp_out(txp_a), .txn_out(txn_a),
    .rxp_in({gth_rx1_p, gth_rx0_p}), .rxn_in({gth_rx1_n, gth_rx0_n}),
    .tx_core_clk(tx_link_clk), .rx_core_clk(rx_link_clk), .txoutclk(), .rxoutclk(),
    .gt0_txdata({32'd0, lfsr}), .gt0_txcharisk(4'd0), .gt0_txheader(2'd0),
    .gt1_txdata({32'd0, ~lfsr}), .gt1_txcharisk(4'd0), .gt1_txheader(2'd0),
    .tx_reset_done(tx_done_a), .gt_powergood(),
    .gt0_rxdata(rxd0), .gt0_rxcharisk(), .gt0_rxdisperr(), .gt0_rxnotintable(), .gt0_rxheader(), .gt0_rxmisalign(), .gt0_rxblock_sync(),
    .gt1_rxdata(rxd1), .gt1_rxcharisk(), .gt1_rxdisperr(), .gt1_rxnotintable(), .gt1_rxheader(), .gt1_rxmisalign(), .gt1_rxblock_sync(),
    .rx_reset_done(rx_done_a), .rxencommaalign(1'b1),
    .common0_qpll0_clk_out(qpll_clk), .common0_qpll0_refclk_out(qpll_refclk), .common0_qpll0_lock_out(qpll_lock));
  // SERDOUTC/D (ORx framer) + SERDINC/D; shares QPLL0 of u_jphy_rx
  jphy_orx u_jphy_orx (
    .drpclk(pl_clk0),
    .tx_reset_gt(gt_rst), .rx_reset_gt(gt_rst), .tx_sys_reset(gt_rst), .rx_sys_reset(gt_rst),
    .txp_out(txp_b), .txn_out(txn_b),
    .rxp_in({gth_rx3_p, gth_rx2_p}), .rxn_in({gth_rx3_n, gth_rx2_n}),
    .tx_core_clk(tx_link_clk), .rx_core_clk(tx_link_clk), .txoutclk(), .rxoutclk(),
    .gt0_txdata({32'd0, {lfsr[15:0], lfsr[31:16]}}), .gt0_txcharisk(4'd0), .gt0_txheader(2'd0),
    .gt1_txdata({32'd0, {lfsr[7:0], lfsr[31:8]}}), .gt1_txcharisk(4'd0), .gt1_txheader(2'd0),
    .tx_reset_done(tx_done_b), .gt_powergood(),
    .gt0_rxdata(rxd2), .gt0_rxcharisk(), .gt0_rxdisperr(), .gt0_rxnotintable(), .gt0_rxheader(), .gt0_rxmisalign(), .gt0_rxblock_sync(),
    .gt1_rxdata(rxd3), .gt1_rxcharisk(), .gt1_rxdisperr(), .gt1_rxnotintable(), .gt1_rxheader(), .gt1_rxmisalign(), .gt1_rxblock_sync(),
    .rx_reset_done(rx_done_b), .rxencommaalign(1'b1),
    .common0_qpll0_clk_in(qpll_clk), .common0_qpll0_refclk_in(qpll_refclk), .common0_qpll0_lock_in(qpll_lock),
    .qpll0_reset_out());
""")
    for i in range(4):
        v, j = ("a", i) if i < 2 else ("b", i - 2)
        body.append(f"  assign gth_tx{i}_p = txp_{v}[{j}]; assign gth_tx{i}_n = txn_{v}[{j}];")
    body.append("""
  reg rx_x = 1'b0, orx_x = 1'b0;
  always @(posedge rx_link_clk) rx_x <= ^{rxd0[31:0], rxd1[31:0]};
  always @(posedge tx_link_clk) orx_x <= ^{rxd2[31:0], rxd3[31:0]};
  (* ASYNC_REG = "TRUE" *) reg [3:0] gt_sync_meta [1:0];
  always @(posedge pl_clk0) begin
    gt_sync_meta[0] <= {rx_x ^ orx_x, tx_done_a & tx_done_b, rx_done_a & rx_done_b, qpll_lock};
    gt_sync_meta[1] <= gt_sync_meta[0];
  end
""")
    body.append("  assign gpio_i = {" + ", ".join(reversed(gi)) + "};")

    v = ["// Generated by gen_top.py from hardware/pinout/pascal_pl_pins.csv - do not edit", "`timescale 1ns/1ps",
         "module pascal_top (", ",\n".join(ports), ");", *body, "endmodule", ""]
    (HERE / "pascal_top.v").write_text("\n".join(v), encoding="utf-8")

    x = ["# Generated by gen_top.py - GTH quad 224 pins (UG1075) and bring-up timing",
         "create_clock -period 4.069 -name gth_refclk0 [get_ports gth_refclk0_p]",
         "create_clock -period 8.000 -name rgmii_rxc [get_ports rgmii_rxc]",
         "# PL1 = IOPLL 1500 MHz / 4 = 375.0 MHz; the PS IP rounds it to 2.666 ns, which breaks the 8.000 ns GMII TX",
         "# clock min-period check and disagrees with the IDELAY REFCLK_FREQUENCY of the GMII-to-RGMII core",
         "create_clock -period 2.667 -name clk_pl_1 [get_pins -hier -filter {NAME =~ *PS8_i/PLCLK[1]}]",
         "set_max_delay -datapath_only -from [get_clocks clk_pl_1] -to [get_clocks mdio3_mdc_clock] 10.000",
         "set_max_delay -datapath_only -from [get_clocks mdio3_mdc_clock] -to [get_clocks clk_pl_1] 10.000"]
    for r in gt:
        if r["port"].endswith("_p") and not r["port"].startswith("gth_refclk1"):
            x.append(f"set_property PACKAGE_PIN {r['ball']} [get_ports {r['port']}] ; # {r['pin_name']}")
    x.append("set_false_path -to [get_cells -hier -filter {NAME =~ *in_sync_meta_reg*}]")
    x.append("set_false_path -to [get_cells -hier -filter {NAME =~ *gt_sync_meta_reg*}]")
    (HERE / "pascal_gth_timing.xdc").write_text("\n".join(x) + "\n", encoding="utf-8")
    print(f"lvds_in={len(lvds_in)} lvds_out={len(lvds_out)} in={len(cin)} out={len(cout)} inout={len(cio)} "
          f"eth={len(eth)} spi={len(spi)} gt={len(gt)} emio_free={len(free)} shared={max(0, k - len(free))}")


if __name__ == "__main__":
    main()
