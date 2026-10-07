"""Generate the PL bring-up top (pascal_top.v) and GTH/timing XDC from hardware/pinout/pascal_pl_pins.csv.

Every PL pin in the plan is instantiated so that synthesis, placement, DRC and power analysis see the real
I/O load. Low-speed pins go to PS EMIO GPIO; GTH lanes go to a jesd204_phy (4 lanes, 9.8304 Gb/s) fed by an
LFSR. This is a pin/power validation design, not the ADI JESD datapath.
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


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    gt = [r for r in rows if r["dir"] == "GT"]
    io = [r for r in rows if r["dir"] != "GT"]

    lvds_in, lvds_out, cin, cout, cio, eth = [], [], [], [], [], []
    for r in io:
        p = r["port"]
        if p in RGMII_MAP:
            eth.append(r)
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
    for r in eth:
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

  ps_wrapper u_ps (
    .emio_gpio_i(gpio_i), .emio_gpio_o(gpio_o), .emio_gpio_t(gpio_t),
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

    # low-speed inputs -> XOR reduce -> 2-flop sync -> gpio_i[0]
    ins = []
    for b in lvds_in:
        body.append(f"  wire {b}_i; IBUFDS #(.DIFF_TERM(\"FALSE\")) u_ib_{b} (.I({b}_p), .IB({b}_n), .O({b}_i));")
        ins.append(f"{b}_i")
    ins += cin
    k = 0
    for b in lvds_out:
        body.append(f"  OBUFDS u_ob_{b} (.I(gpio_o[{k % NGPIO}]), .O({b}_p), .OB({b}_n));")
        k += 1
    for p in cout:
        body.append(f"  assign {p} = gpio_o[{k % NGPIO}];")
        k += 1
    for p in cio:
        body.append(f"  wire {p}_i; IOBUF u_io_{p} (.I(gpio_o[{k % NGPIO}]), .T(gpio_t[{k % NGPIO}]), .O({p}_i), .IO({p}));")
        ins.append(f"{p}_i")
        k += 1
    body.append(f"""
  (* ASYNC_REG = "TRUE" *) reg [1:0] in_sync_meta = 2'b00;
  always @(posedge pl_clk0) in_sync_meta <= {{in_sync_meta[0], ^{{{', '.join(ins)}}}}};
  assign gpio_i[0] = in_sync_meta[1];
""")

    # GTH: refclk -> QPLL0 + core clock (245.76 MHz = 9.8304 Gb/s / 40)
    body.append("""  wire refclk0, refclk0_div2, core_clk;
  IBUFDS_GTE4 #(.REFCLK_HROW_CK_SEL(2'b00)) u_refclk0 (.I(gth_refclk0_p), .IB(gth_refclk0_n), .CEB(1'b0), .O(refclk0), .ODIV2(refclk0_div2));
  BUFG_GT u_coreclk (.I(refclk0_div2), .CE(1'b1), .CEMASK(1'b0), .CLR(1'b0), .CLRMASK(1'b0), .DIV(3'd0), .O(core_clk));

  wire gt_rst = ~pl_aresetn[0];
  reg [31:0] lfsr = 32'h1;
  always @(posedge core_clk) lfsr <= {lfsr[30:0], lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0]};

  wire [3:0] txp, txn;
  wire [63:0] rxd0, rxd1, rxd2, rxd3;
  wire tx_done, rx_done, qpll_lock;
  jphy u_jphy (
    .qpll0_refclk(refclk0), .drpclk(pl_clk0),
    .tx_reset_gt(gt_rst), .rx_reset_gt(gt_rst), .tx_sys_reset(gt_rst), .rx_sys_reset(gt_rst),
    .txp_out(txp), .txn_out(txn),
    .rxp_in({gth_rx3_p, gth_rx2_p, gth_rx1_p, gth_rx0_p}), .rxn_in({gth_rx3_n, gth_rx2_n, gth_rx1_n, gth_rx0_n}),
    .tx_core_clk(core_clk), .rx_core_clk(core_clk), .txoutclk(), .rxoutclk(),
    .gt0_txdata({32'd0, lfsr}), .gt0_txcharisk(4'd0), .gt0_txheader(2'd0),
    .gt1_txdata({32'd0, ~lfsr}), .gt1_txcharisk(4'd0), .gt1_txheader(2'd0),
    .gt2_txdata({32'd0, {lfsr[15:0], lfsr[31:16]}}), .gt2_txcharisk(4'd0), .gt2_txheader(2'd0),
    .gt3_txdata({32'd0, {lfsr[7:0], lfsr[31:8]}}), .gt3_txcharisk(4'd0), .gt3_txheader(2'd0),
    .tx_reset_done(tx_done), .gt_powergood(),
    .gt0_rxdata(rxd0), .gt0_rxcharisk(), .gt0_rxdisperr(), .gt0_rxnotintable(), .gt0_rxheader(), .gt0_rxmisalign(), .gt0_rxblock_sync(),
    .gt1_rxdata(rxd1), .gt1_rxcharisk(), .gt1_rxdisperr(), .gt1_rxnotintable(), .gt1_rxheader(), .gt1_rxmisalign(), .gt1_rxblock_sync(),
    .gt2_rxdata(rxd2), .gt2_rxcharisk(), .gt2_rxdisperr(), .gt2_rxnotintable(), .gt2_rxheader(), .gt2_rxmisalign(), .gt2_rxblock_sync(),
    .gt3_rxdata(rxd3), .gt3_rxcharisk(), .gt3_rxdisperr(), .gt3_rxnotintable(), .gt3_rxheader(), .gt3_rxmisalign(), .gt3_rxblock_sync(),
    .rx_reset_done(rx_done), .rxencommaalign(1'b1),
    .common0_qpll0_clk_out(), .common0_qpll0_refclk_out(), .common0_qpll0_lock_out(qpll_lock));
""")
    for i in range(4):
        body.append(f"  assign gth_tx{i}_p = txp[{i}]; assign gth_tx{i}_n = txn[{i}];")
    body.append("""
  reg rx_x = 1'b0;
  always @(posedge core_clk) rx_x <= ^{rxd0[31:0], rxd1[31:0], rxd2[31:0], rxd3[31:0]};
  (* ASYNC_REG = "TRUE" *) reg [3:0] gt_sync_meta [1:0];
  always @(posedge pl_clk0) begin
    gt_sync_meta[0] <= {rx_x, tx_done, rx_done, qpll_lock};
    gt_sync_meta[1] <= gt_sync_meta[0];
  end
  assign gpio_i[4:1] = gt_sync_meta[1];
  assign gpio_i[%d:5] = 0;
""" % (NGPIO - 1))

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
    print(f"lvds_in={len(lvds_in)} lvds_out={len(lvds_out)} in={len(cin)} out={len(cout)} inout={len(cio)} eth={len(eth)} gt={len(gt)}")


if __name__ == "__main__":
    main()
