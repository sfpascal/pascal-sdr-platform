"""Generate Pascal SDR PL I/O plan (Tcl for Vivado pin-planning + XDC + CSV).

Signals reference pins by bank-local name (e.g. "65:L12P", "65:T1U") so balls are
resolved from the Vivado pin export instead of typed by hand.
"""
import csv, re, os

SRC = r"C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\lib\src\xazu4ev-sfvc784-vivado2025.2-pins.csv"
OUT = r"D:\pascal-build\vivado-io"

pins = {}
for r in csv.reader(open(SRC)):
    if len(r) > 2:
        pins[r[1].strip()] = (r[0].strip(), r[2].strip())

def ball(key):
    bank, loc = key.split(":")
    if loc.startswith("T") and loc.endswith("U"):
        pat = re.compile(rf"^IO_{loc}_N12(_VRP)?_{bank}$")
    elif bank == "224":
        pat = re.compile(rf"^{loc}_224$")
    else:
        pat = re.compile(rf"^IO_{loc}_.*_{bank}$|^IO_{loc}_{bank}$")
    hits = [n for n in pins if pat.match(n)]
    assert len(hits) == 1, (key, hits)
    return pins[hits[0]][0], hits[0]

# (port, dir, std, pin-key, note) ; diff ports: port ends with _p, negative auto
SE, DIFF = [], []

def se(port, d, std, key, note=""):
    SE.append((port, d, std, key, note))

def diff(base, d, key_p, note="", term=False):
    DIFF.append((base, d, key_p, note, term))

# ---------------- bank 65 : ADRV9009 + AD9528 (HP 1.8 V) ----------------
diff("adrv9009_sysref", "IN", "65:L12P", "AD9528 SYSREF -> FPGA, GC", term=True)
diff("tx_sync", "IN", "65:L11P", "9009 SYNCOUT0 -> FPGA, GC", term=True)
diff("tx_sync_1", "IN", "65:L10P", "9009 SYNCOUT1 -> FPGA", term=True)
diff("rx_sync", "OUT", "65:L9P", "FPGA -> 9009 SYNCIN0")
diff("rx_os_sync", "OUT", "65:L8P", "FPGA -> 9009 SYNCIN1")

t0 = ["L1P", "L1N", "L2P", "L2N", "L3P", "L3N", "L4P", "L4N", "L5P", "L5N", "L6P", "L6N"]
for (port, d, note), loc in zip([
    ("spi_clk", "OUT", "shared SPI"),
    ("spi_mosi", "OUT", "shared SPI"),
    ("spi_miso", "IN", "shared SPI"),
    ("spi_csn_adrv9009", "OUT", "pull-up 10k"),
    ("spi_csn_ad9528", "OUT", "pull-up 10k"),
    ("ad9528_reset_b", "OUT", "pull-down: held in reset until PL up"),
    ("ad9528_sysref_req", "OUT", "pull-down"),
    ("ad9528_status0", "IN", "STATUS0/SP0 strap - check AD9528 strap before adding pulls"),
    ("ad9528_status1", "IN", "STATUS1/SP1 strap - check AD9528 strap before adding pulls"),
    ("adrv9009_reset_b", "OUT", "pull-down"),
    ("adrv9009_gpint", "IN", ""),
    ("adrv9009_test", "OUT", "pull-down, drive 0"),
], t0):
    se(port, d, "LVCMOS18", "65:" + loc, note)

t2 = ["L13P", "L13N", "L14P", "L14N", "L15P", "L15N", "L16P", "L16N", "L17P", "L17N", "L18P", "L18N", "T2U"]
names = ["adrv9009_tx1_enable", "adrv9009_tx2_enable", "adrv9009_rx1_enable", "adrv9009_rx2_enable"] + \
        [f"adrv9009_gpio_{i:02d}" for i in range(0, 9)]
for port, loc in zip(names, t2):
    se(port, "OUT" if "enable" in port else "INOUT", "LVCMOS18", "65:" + loc,
       "pull-down" if "enable" in port else "")

t3 = ["L19P", "L19N", "L20P", "L20N", "L21P", "L21N", "L22P", "L22N", "L23P", "L23N"]
for i, loc in zip(range(9, 19), t3):
    se(f"adrv9009_gpio_{i:02d}", "INOUT", "LVCMOS18", "65:" + loc)

# ---------------- bank 64 : display / IMU / AD9545 (HP 1.8 V) ----------------
for (port, d, note), loc in zip([
    ("lcd_sclk", "OUT", "RM67162 QSPI"),
    ("lcd_csn", "OUT", "pull-up"),
    ("lcd_d0", "INOUT", ""),
    ("lcd_d1", "INOUT", ""),
    ("lcd_d2", "INOUT", ""),
    ("lcd_d3", "INOUT", ""),
    ("lcd_reset_n", "OUT", "pull-down"),
    ("lcd_te", "IN", ""),
    ("lcd_swire", "OUT", "SGM3833B CTRL threshold TBD"),
    ("lcd_ol_en", "OUT", "0R option"),
], t0[:10]):
    se(port, d, "LVCMOS18", "64:" + loc, note)

for (port, d), loc in zip([
    ("imu_csn", "OUT"), ("imu_sck", "OUT"), ("imu_sdi", "OUT"), ("imu_sdo", "IN"),
    ("imu_int1", "IN"), ("imu_int2", "IN"),
    ("ad9545_m0", "INOUT"), ("ad9545_m1", "INOUT"), ("ad9545_m2", "INOUT"), ("ad9545_m3", "INOUT"),
], ["L19P", "L19N", "L20P", "L20N", "L21P", "L21N", "L22P", "L22N", "L23P", "L23N"]):
    se(port, d, "LVCMOS18", "64:" + loc, "AD9545 Mx strap at reset - check" if "ad9545" in port else "")

# ---------------- bank 66 : DF40 group A incl. RGMII (HP 1.8 V) ----------------
rgmii = [
    ("rgmii_rxc", "IN", "L13P", "GC_QBC"),
    ("rgmii_rx_ctl", "IN", "L13N", ""),
    ("rgmii_rxd0", "IN", "L14P", ""),
    ("rgmii_rxd1", "IN", "L14N", ""),
    ("rgmii_rxd2", "IN", "L15P", ""),
    ("rgmii_rxd3", "IN", "L15N", ""),
    ("rgmii_txc", "OUT", "L19P", ""),
    ("rgmii_tx_ctl", "OUT", "L19N", ""),
    ("rgmii_txd0", "OUT", "L20P", ""),
    ("rgmii_txd1", "OUT", "L20N", ""),
    ("rgmii_txd2", "OUT", "L21P", ""),
    ("rgmii_txd3", "OUT", "L21N", ""),
    ("mdio_mdc", "OUT", "L22P", ""),
    ("mdio_mdio", "INOUT", "L22N", "pull-up 1.5k on PHY side"),
]
used66 = set()
for port, d, loc, note in rgmii:
    se(port, d, "LVCMOS18", "66:" + loc, note)
    used66.add(loc)

def all_locs(bank, hd=False):
    n = 12 if hd else 24
    locs = [f"L{i}{s}" for i in range(1, n + 1) for s in "PN"]
    if not hd:
        locs += ["T0U", "T1U", "T2U", "T3U"]
    return locs

# J1301 (FX23L-60S, 1.8 V): RGMII/MDIO + 14 pairs; L18/L23/L24 pairs and T0U-T3U stay spare.
for loc in [f"L{i}{s}" for i in list(range(1, 13)) + [16, 17] for s in "PN"]:
    se(f"df40_b66_{loc}", "INOUT", "LVCMOS18", "66:" + loc, "B2B J1301 expansion")

# ---------------- bank 44 : on-board 3.3 V (HD) ----------------
# Fan PWM/TACH/EN moved to the supervisor MCU (2026-10-08); 44:L1P/L1N/L2P are spare.
b44 = [
    ("led_din", "OUT", "L2N", "-> SN74LVC1T45 3V3->5V, pull-down"),
    ("gnss_reset_drv", "OUT", "L3P", "-> N-MOSFET to F9P RESET_N, pull-down"),
    ("gnss_safeboot_drv", "OUT", "L3N", "-> N-MOSFET to F9P SAFEBOOT_N, pull-down"),
    ("gnss_ant_short", "IN", "L4P", "antenna supervisor"),
    ("gnss_ant_open", "IN", "L4N", "antenna supervisor"),
    ("gnss_timepulse", "IN", "L5P", "HDGC, buffered TIMEPULSE"),
    ("gnss_timepulse2", "IN", "L6P", "HDGC, if ordering code provides it"),
    ("gnss_ant_off_drv", "OUT", "L6N", "-> open-drain, pull-down"),
    ("adc_csn", "OUT", "L9P", "ADS7953, VBD 3V3, pull-up"),
    ("adc_sclk", "OUT", "L9N", "ADS7953"),
    ("adc_sdi", "OUT", "L10P", "ADS7953"),
    ("adc_sdo", "IN", "L10N", "ADS7953"),
    ("rf_en", "OUT", "L11P", "-> TPS62916 EN (1P3_RF), 100k pull-down; PUDC_B high = Hi-Z until configured"),
]
for i, loc in enumerate(["L11N", "L12P", "L12N", "L7P", "L7N", "L8P", "L8N"], start=1):
    b44.append((f"pwr_status{i}", "IN", loc, "open-drain PG/fault, pull-up 3V3; mapping TBD"))
for port, d, loc, note in b44:
    se(port, d, "LVCMOS33", "44:" + loc, note)

# ---------------- banks 45 + 46 : B2B J1302 (HD 3.3 V) ----------------
for loc in all_locs("45", hd=True):
    se(f"df40_b45_{loc}", "INOUT", "LVCMOS33", "45:" + loc, "B2B J1302 expansion")
# J1302 also carries PS-GTR lane 3 + REFCLK3 (bank 505, not in this list); bank 46 L7-L12 stay spare.
for loc in [f"L{i}{s}" for i in range(1, 7) for s in "PN"]:
    se(f"df40_b46_{loc}", "INOUT", "LVCMOS33", "46:" + loc, "B2B J1302 expansion")

# ---------------- GTH 224 / refclk (documentation; lane order may be swapped in layout) ----
GT = [
    ("gth_refclk0", "MGTREFCLK0P", "AD9528 -> GTH REFCLK (AC-coupled)"),
    ("gth_refclk1", "MGTREFCLK1P", "spare / second AD9528 output"),
] + [(f"gth_rx{i}", f"MGTHRXP{i}", f"9009 SERDOUT{'ABCD'[i]} -> FPGA RX{i}") for i in range(4)] \
  + [(f"gth_tx{i}", f"MGTHTXP{i}", f"FPGA TX{i} -> 9009 SERDIN{'ABCD'[i]}") for i in range(4)]

# ---------------- emit ----------------
rows, tcl, xdc = [], [], []
tcl += [
    "create_project -force pascal_io D:/pascal-build/vivado-io/pascal_io -part xazu4ev-sfvc784-1Q-q",
    "set_property design_mode PinPlanning [current_fileset]",
    "open_io_design -name io_1",
]
seen = set()
for base, d, key, note, term in DIFF:
    b, name = ball(key)
    nkey = key[:-1] + "N"
    bn, nname = ball(nkey)
    for x in (b, bn):
        assert x not in seen, x
        seen.add(x)
    p, n = base + "_p", base + "_n"
    tcl.append(f"create_port -direction {d} -diff_pair {p} {n}")
    tcl.append(f"set_property PACKAGE_PIN {b} [get_ports {p}]")
    tcl.append(f"set_property IOSTANDARD LVDS [get_ports {{{p} {n}}}]")
    xdc.append(f"set_property -dict {{PACKAGE_PIN {b} IOSTANDARD LVDS}} [get_ports {p}] ; # {name} {note}")
    xdc.append(f"set_property -dict {{PACKAGE_PIN {bn} IOSTANDARD LVDS}} [get_ports {n}] ; # {nname}")
    if term:
        tcl.append(f"set_property DIFF_TERM_ADV TERM_100 [get_ports {{{p} {n}}}]")
        xdc.append(f"set_property DIFF_TERM_ADV TERM_100 [get_ports {{{p} {n}}}]")
    rows += [(p, d, "LVDS", b, name, note), (n, d, "LVDS", bn, nname, "")]

for port, d, std, key, note in SE:
    b, name = ball(key)
    assert b not in seen, (port, b)
    seen.add(b)
    tcl.append(f"create_port -direction {d} {port}")
    tcl.append(f"set_property PACKAGE_PIN {b} [get_ports {port}]")
    tcl.append(f"set_property IOSTANDARD {std} [get_ports {port}]")
    extra = ""
    if std == "LVCMOS33" and d != "IN":
        tcl.append(f"set_property DRIVE 8 [get_ports {port}]")
        extra = " DRIVE 8"
    if d != "IN":
        tcl.append(f"set_property SLEW SLOW [get_ports {port}]")
        extra += " SLEW SLOW"
    xdc.append(f"set_property -dict {{PACKAGE_PIN {b} IOSTANDARD {std}{extra}}} [get_ports {port}] ; # {name} {note}".rstrip())
    rows.append((port, d, std, b, name, note))

gtrows = []
for port, loc, note in GT:
    b, name = ball("224:" + loc)
    bn, nname = ball("224:" + re.sub(r"P(\d?)$", r"N\1", loc))
    gtrows += [(port + "_p", b, name, note), (port + "_n", bn, nname, "")]

tcl += [
    "report_drc -file D:/pascal-build/vivado-io/drc.rpt",
    "catch {report_ssn -format txt -file D:/pascal-build/vivado-io/ssn.rpt}",
    "report_io -file D:/pascal-build/vivado-io/io.rpt",
    "write_xdc -force D:/pascal-build/vivado-io/pascal_io_vivado.xdc",
    "write_csv -force D:/pascal-build/vivado-io/pascal_io_vivado.csv",
    "save_constraints -force",
    "close_project",
]
open(os.path.join(OUT, "io_plan.tcl"), "w").write("\n".join(tcl) + "\n")
open(os.path.join(OUT, "pascal_pl_pins.xdc"), "w").write(
    "# Pascal SDR PL pin plan (generated by gen_io_plan.py) - XAZU4EV SFVC784\n"
    "# HP 64/65/66 VCCO = 1.8 V ; HD 43/44/45/46 VCCO = 3.3 V\n" + "\n".join(xdc) + "\n")
with open(os.path.join(OUT, "pascal_pl_pins.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["port", "dir", "iostandard", "ball", "pin_name", "bank", "note"])
    for port, d, std, b, name, note in rows:
        w.writerow([port, d, std, b, name, name.rsplit("_", 1)[-1], note])
    for port, b, name, note in gtrows:
        w.writerow([port, "GT", "", b, name, "224", note])

from collections import Counter
cnt = Counter(r[4].rsplit("_", 1)[-1] for r in rows)
print("ports:", len(rows), "per bank:", dict(cnt), "GT pins:", len(gtrows))
