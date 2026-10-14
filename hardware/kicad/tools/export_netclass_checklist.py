"""Export net → netclass checklist for routing gate review.

  python export_netclass_checklist.py
"""
from __future__ import annotations

import collections
import csv
import json
import re
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb"
OUT_DIR = Path(r"D:/pascal-build/pcb")
SKIP = re.compile(r"^unconnected", re.I)
CRIT = re.compile(
    r"(DDR|DQS|CA_|CK_|MGT|GTH|SERDOUT|SERDIN|SYSREF|DEV_CLK|REFCLK|USB_SS|"
    r"ULPI|PCIE|RF_|ORX|TX[12]_|RX[12]_|JESD|JSYNC|GPPO|RB_10)",
    re.I,
)


def main() -> int:
    b = pcbnew.LoadBoard(str(BOARD))
    netinfo = b.GetNetInfo()
    rows = []
    for i in range(netinfo.GetNetCount()):
        ni = netinfo.GetNetItem(i)
        if not ni:
            continue
        n = ni.GetNetname()
        if not n or SKIP.match(n):
            continue
        nc = ni.GetNetClassName()
        rows.append({"net": n, "netclass": nc, "critical": bool(CRIT.search(n))})
    rows.sort(key=lambda r: (r["netclass"], r["net"]))
    by = collections.Counter(r["netclass"] for r in rows)
    crit_default = [r for r in rows if r["critical"] and r["netclass"] == "Default"]
    report = {
        "n_nets": len(rows),
        "by_class": dict(by.most_common()),
        "rf_diff_n": sum(1 for r in rows if r["netclass"] == "RF_DIFF"),
        "rf_50_n": sum(1 for r in rows if r["netclass"] == "RF_50"),
        "critical_in_default_n": len(crit_default),
        "critical_in_default": [r["net"] for r in crit_default],
        "nets": rows,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jpath = OUT_DIR / "netclass_checklist_2026-10-15.json"
    cpath = OUT_DIR / "netclass_checklist_2026-10-15.csv"
    jpath.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    with cpath.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["netclass", "net", "critical"])
        w.writeheader()
        for r in rows:
            w.writerow(
                {
                    "netclass": r["netclass"],
                    "net": r["net"],
                    "critical": int(r["critical"]),
                }
            )
    print("nets", len(rows))
    print("by_class", dict(by.most_common()))
    print("RF_DIFF", report["rf_diff_n"], "RF_50", report["rf_50_n"])
    print("critical Default", len(crit_default))
    for n in crit_default[:50]:
        print(" ", n["net"])
    print("wrote", jpath)
    print("wrote", cpath)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
