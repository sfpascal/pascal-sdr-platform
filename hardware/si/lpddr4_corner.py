"""Pre-layout LPDDR4 write-channel corner sweep (34 / 39 / 44 Ω).

Why not full Micron IBIS 5.0 in ngspice?
  KiCad KIBIS targets IBIS 2.1; Micron z11m is IBIS 5.0 (known gap).
  This script uses IBIS-*derived* RON/ODT/C_comp + T-line corners so we can
  quantify fab Z0 risk before layout. Replace with KIBIS/export when available.

Run:
  D:\\sim\\venv\\Scripts\\python.exe hardware\\si\\lpddr4_corner.py
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from materials import (  # noqa: E402
    C_COMP_DRAM_PF,
    C_COMP_PS_PF,
    C_PKG_DRAM_PF,
    L5_DQ,
    ODT_OHM,
    RON_OHM,
    VDDQ,
    Z0_CORNERS_OHM,
)
from ngspice_shared import NgSpice  # noqa: E402
from tline import tl_params, spice_tline  # noqa: E402

OUT_DIR = Path(r"D:\sim\runs\lpddr4_corner")
LENGTHS_INCH = (1.0, 2.0, 3.0, 4.0, 5.0)
# LVSTL-ish write: driver pulls toward 0 with Ron; far-end ODT to VDDQ.
# Launch a falling edge from quiet-high (VDDQ) — worst reflection visibility.
V_HIGH = VDDQ
V_LOW = 0.0
EDGE_S = 50e-12
UI_S = 1.0 / 1.866e9  # ~1866 MHz clock → 3733 MT/s DQ UI ≈ 268 ps; use half-UI pulse ok for edge study


@dataclass
class CornerResult:
    z0_ohm: float
    length_inch: float
    v_min: float
    v_max: float
    overshoot_pct: float
    undershoot_pct: float
    settle_5pct_s: float | None
    td_s: float
    r_cu_ohm: float


def _netlist(z0: float, length_inch: float) -> tuple[str, float, float]:
    p = tl_params(length_inch, z0, L5_DQ)
    c_rx = (C_COMP_DRAM_PF + C_PKG_DRAM_PF) * 1e-12
    c_tx = C_COMP_PS_PF * 1e-12
    # Quiet high via ODT, then driver turns on (pull-down) at t=200ps
    # Model: series Ron from mid to a switched ground via voltage-controlled...
    # Simpler: Thevenin pulse at near end with Rs=Ron into TL; far ODT to VDDQ.
    # For falling write edge: Vin goes V_HIGH → V_LOW.
    net = f"""* LPDDR4 write corner Z0={z0} L={length_inch}in L5
Vddq vddq 0 DC {VDDQ}
* Near-end driver (PS): series Ron + pulse launch
Vdrv drv 0 PULSE({V_HIGH} {V_LOW} 200p {EDGE_S} {EDGE_S} {2 * UI_S} {8 * UI_S})
Rs drv near {RON_OHM}
Ctx near 0 {c_tx}
{spice_tline("dq", "near", "far", p)}
Rodt far vddq {ODT_OHM}
Crx far 0 {c_rx}
.tran 2p {8 * UI_S + 1e-9}
.ic v(near)={V_HIGH} v(far)={V_HIGH}
.end
"""
    return net, p.td_s, p.r_series_ohm


def _settle_time(t: np.ndarray, v: np.ndarray, v_final: float, band: float) -> float | None:
    """First time after the edge when |v-v_final| stays within band for 100 ps."""
    # edge starts ~200ps; look after 200ps+edge
    t0 = 200e-12 + EDGE_S
    mask = t >= t0
    tt, vv = t[mask], v[mask]
    if len(tt) < 2:
        return None
    ok = np.abs(vv - v_final) <= band
    hold = int(100e-12 / max(np.median(np.diff(tt)), 1e-15))
    hold = max(hold, 3)
    run = 0
    for i, flag in enumerate(ok):
        run = run + 1 if flag else 0
        if run >= hold:
            return float(tt[i - hold + 1] - t0)
    return None


def run_one(z0: float, length_inch: float) -> tuple[CornerResult, np.ndarray, np.ndarray]:
    net, td, rcu = _netlist(z0, length_inch)
    ng = NgSpice()
    ng.load_netlist(net)
    ng.command("run")
    t = ng.vector("time")
    v = ng.vector("far")
    # Expected settled low ≈ VDDQ * Ron/(Ron+ODT) when driver holds low? 
    # With pulse returning high later; for falling edge final during pulse low:
    # divider: driver at 0 through Ron, ODT to VDDQ → V = VDDQ * Ron/(Ron+ODT)? 
    # No: driver voltage source is 0 behind Ron, ODT to VDDQ:
    # Vfar = VDDQ * Ron / (Ron + ODT) only if Z0 ignored DC... DC: Ron to 0, ODT to VDDQ
    # V = VDDQ * Ron/(Ron+ODT) is wrong. Voltage at far: from 0--Ron--(line)--node--ODT--VDDQ
    # DC: V = VDDQ * Ron/(Ron+ODT)? Current from VDDQ through ODT and Ron to 0: I=VDDQ/(ODT+Ron), Vnode=I*Ron = VDDQ*Ron/(Ron+ODT). Yes.
    v_lo = VDDQ * RON_OHM / (RON_OHM + ODT_OHM)
    v_hi = VDDQ
    swing = v_hi - v_lo
    vmin, vmax = float(v.min()), float(v.max())
    # undershoot below settled low, overshoot above quiet high
    undershoot = max(0.0, v_lo - vmin) / swing * 100.0 if swing else 0.0
    overshoot = max(0.0, vmax - v_hi) / swing * 100.0 if swing else 0.0
    settle = _settle_time(t, v, v_lo, 0.05 * swing)
    res = CornerResult(
        z0_ohm=z0,
        length_inch=length_inch,
        v_min=vmin,
        v_max=vmax,
        overshoot_pct=overshoot,
        undershoot_pct=undershoot,
        settle_5pct_s=settle,
        td_s=td,
        r_cu_ohm=rcu,
    )
    return res, t, v


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results: list[CornerResult] = []
    fig, axes = plt.subplots(len(Z0_CORNERS_OHM), 1, figsize=(9, 9), sharex=True)
    if len(Z0_CORNERS_OHM) == 1:
        axes = [axes]

    for ax, z0 in zip(axes, Z0_CORNERS_OHM):
        for length in LENGTHS_INCH:
            res, t, v = run_one(z0, length)
            results.append(res)
            ax.plot(t * 1e9, v, label=f"{length:.0f} in")
            print(
                f"Z0={z0:4.1f} Ω  L={length:.0f} in  "
                f"und={res.undershoot_pct:5.1f}%  over={res.overshoot_pct:5.1f}%  "
                f"settle={res.settle_5pct_s * 1e12 if res.settle_5pct_s else float('nan'):.0f} ps  "
                f"TD={res.td_s * 1e12:.0f} ps"
            )
        ax.set_ylabel("V(far) [V]")
        ax.set_title(f"Write falling edge @ Z0={z0} Ω (Ron={RON_OHM}, ODT={ODT_OHM})")
        ax.grid(True, alpha=0.3)
        ax.legend(loc="upper right", fontsize=8)

    axes[-1].set_xlabel("time [ns]")
    fig.suptitle("LPDDR4 pre-layout corner — L5 DQ write (simplified IBIS params)")
    fig.tight_layout()
    png = OUT_DIR / "write_falling_corners.png"
    fig.savefig(png, dpi=140)
    print("wrote", png)

    summary = {
        "note": "Simplified Ron/ODT/C_comp channel; not full IBIS 5.0",
        "vddq": VDDQ,
        "ron_ohm": RON_OHM,
        "odt_ohm": ODT_OHM,
        "layer": L5_DQ.name,
        "results": [asdict(r) for r in results],
    }
    js = OUT_DIR / "summary.json"
    js.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", js)

    # Quick risk flag: undershoot > 15% of swing at 44 or 34 Ω for L>=3 in
    risky = [
        r
        for r in results
        if r.length_inch >= 3.0 and r.z0_ohm != 39.0 and r.undershoot_pct > 15.0
    ]
    if risky:
        print("RISK: large undershoot at fab corners:")
        for r in risky:
            print(f"  Z0={r.z0_ohm} L={r.length_inch} und={r.undershoot_pct:.1f}%")
        return 2
    print("Corner undershoot within 15% swing for L>=3 in — OK for pre-layout risk gate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
