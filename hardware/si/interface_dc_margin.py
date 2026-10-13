"""Static IBIS screening for display LVCMOS18 and ADRV9009 SYNC LVDS.

The script evaluates DC I/V tables only.  It does not replace an interconnect
transient/eye simulation and deliberately reports that limitation.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np


DEFAULT_AMD_IBIS = Path(
    r"D:\AMDDesignTools\2025.2\Vivado\data\parts\xilinx"
    r"\zynquplus\public\ibis\zynquplus.ibs"
)
DEFAULT_OUT = Path(r"D:\sim\runs\interface_dc_margin")
SUFFIX = {
    "T": 1e12,
    "G": 1e9,
    "MEG": 1e6,
    "K": 1e3,
    "M": 1e-3,
    "U": 1e-6,
    "N": 1e-9,
    "P": 1e-12,
    "F": 1e-15,
}


def ibis_number(token: str) -> float:
    token = token.strip()
    match = re.fullmatch(
        r"([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?)"
        r"([A-Za-z]+)?",
        token,
    )
    if not match:
        raise ValueError(f"unsupported IBIS number: {token}")
    suffix = (match.group(2) or "").upper()
    if suffix.startswith("MEG"):
        scale = SUFFIX["MEG"]
    elif suffix and suffix[0] in SUFFIX and suffix not in {"V", "A", "OHM"}:
        # IBIS commonly appends the physical unit, for example mA or pF.
        scale = SUFFIX[suffix[0]]
    else:
        scale = 1.0
    return float(match.group(1)) * scale


def model_section(text: str, model_name: str) -> str:
    start_match = re.search(
        rf"^\[Model\]\s+{re.escape(model_name)}\s*$", text, re.MULTILINE
    )
    if not start_match:
        raise ValueError(f"model not found: {model_name}")
    next_match = re.search(r"^\[Model\]\s+", text[start_match.end() :], re.MULTILINE)
    end = len(text) if not next_match else start_match.end() + next_match.start()
    return text[start_match.start() : end]


def typ_min_max(section: str, keyword: str) -> np.ndarray:
    match = re.search(
        rf"^\[{re.escape(keyword)}\]\s+(\S+)\s+(\S+)\s+(\S+)",
        section,
        re.MULTILINE | re.IGNORECASE,
    )
    if not match:
        raise ValueError(f"[{keyword}] not found")
    return np.array([ibis_number(value) for value in match.groups()])


def iv_table(section: str, keyword: str) -> tuple[np.ndarray, np.ndarray]:
    match = re.search(
        rf"^\[{re.escape(keyword)}\]\s*$", section, re.MULTILINE | re.IGNORECASE
    )
    if not match:
        raise ValueError(f"[{keyword}] not found")
    rows: list[list[float]] = []
    for line in section[match.end() :].splitlines():
        stripped = line.strip()
        if stripped.startswith("["):
            break
        if not stripped or stripped.startswith("|"):
            continue
        fields = stripped.split()
        if len(fields) < 4 or any(value.upper() == "NA" for value in fields[:4]):
            continue
        try:
            rows.append([ibis_number(value) for value in fields[:4]])
        except ValueError:
            continue
    data = np.asarray(rows)
    if data.shape[0] < 2:
        raise ValueError(f"[{keyword}] has no usable typ/min/max rows")
    return data[:, 0], data[:, 1:4]


def x_at_current(x: np.ndarray, current: np.ndarray, target: float) -> float:
    order = np.argsort(current)
    sorted_i = current[order]
    sorted_x = x[order]
    unique_i, unique_index = np.unique(sorted_i, return_index=True)
    return float(np.interp(target, unique_i, sorted_x[unique_index]))


def cmos_margin(section: str) -> dict[str, object]:
    voltage = typ_min_max(section, "Voltage Range")
    pu_x, pu_i = iv_table(section, "Pullup")
    pd_x, pd_i = iv_table(section, "Pulldown")
    loads = (1e-6, 10e-6, 100e-6, 1e-3)
    corners = []
    for index, label in enumerate(("typ", "min", "max")):
        values = []
        for load in loads:
            voh = min(
                voltage[index],
                voltage[index] + x_at_current(pu_x, pu_i[:, index], load),
            )
            vol = max(0.0, x_at_current(pd_x, pd_i[:, index], load))
            values.append(
                {
                    "load_a": load,
                    "voh_v": voh,
                    "vol_v": vol,
                    "rm67162_vih_v": 0.8 * voltage[index],
                    "rm67162_vil_v": 0.2 * voltage[index],
                    "high_margin_v": voh - 0.8 * voltage[index],
                    "low_margin_v": 0.2 * voltage[index] - vol,
                }
            )
        corners.append(
            {"corner": label, "vcco_v": float(voltage[index]), "loads": values}
        )
    return {
        "model": "HP_LVCMOS18_S_12",
        "assumption": "XDC omits DRIVE, so the UltraScale+ LVCMOS18 default 12 mA model is screened.",
        "corners": corners,
        "te_input_margin_same_rail_min_v": {
            "panel_voh_min_at_1ma": float(0.8 * voltage[1]),
            "fpga_vih": 1.17,
            "high_margin": float(0.8 * voltage[1] - 1.17),
            "panel_vol_max_at_1ma": float(0.2 * voltage[1]),
            "fpga_vil": 0.63,
            "low_margin": float(0.63 - 0.2 * voltage[1]),
        },
    }


def lvds_datasheet_bounds() -> dict[str, object]:
    # DS925 Rev. 1.30, LVDS DC Specifications, RT=100 ohm and
    # LVDS_PRE_EMPHASIS=FALSE.
    vocm = np.array([1.000, 1.250, 1.425])
    vod = np.array([0.247, 0.350, 0.454])
    typical_low = vocm[1] - vod[1] / 2.0
    typical_high = vocm[1] + vod[1] / 2.0
    independent_low = vocm[0] - vod[2] / 2.0
    independent_high = vocm[2] + vod[2] / 2.0
    return {
        "model": "HP_LVDS",
        "termination_ohm": 100.0,
        "termination_source": "ADRV9009 internal differential termination (Data Sheet Rev. B Table 2)",
        "amd_ds925": {
            "vocm_min_typ_max_v": vocm.tolist(),
            "vodiff_min_typ_max_v": vod.tolist(),
            "lvds_pre_emphasis": False,
        },
        "typical": {
            "pin_low_v": float(typical_low),
            "pin_high_v": float(typical_high),
            "low_margin_to_adrv9009_0p825_v": float(typical_low - 0.825),
            "high_margin_to_adrv9009_1p675_v": float(1.675 - typical_high),
        },
        "independent_datasheet_extremes": {
            "pin_low_v": float(independent_low),
            "pin_high_v": float(independent_high),
            "low_margin_to_adrv9009_0p825_v": float(independent_low - 0.825),
            "high_margin_to_adrv9009_1p675_v": float(1.675 - independent_high),
            "differential_min_margin_to_0p1_v": float(vod[0] - 0.1),
            "status": "OPEN because independent low-pin bound is below the ADRV9009 limit",
        },
        "method_limit": (
            "DS925 independent extrema are not necessarily correlated. The AMD "
            "HP_LVDS IBIS model uses ISSO differential tables; a scalar "
            "pullup/pulldown solve is invalid. Full ISSO-capable transient "
            "simulation or bench measurement is still required."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--amd-ibis", type=Path, default=DEFAULT_AMD_IBIS)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    text = args.amd_ibis.read_text(encoding="utf-8", errors="ignore")
    result = {
        "scope": "F05/F06 static DC screening; not an eye-diagram sign-off",
        "f05_display": cmos_margin(model_section(text, "HP_LVCMOS18_S_12")),
        "f06_sync": lvds_datasheet_bounds(),
    }
    args.out.mkdir(parents=True, exist_ok=True)
    destination = args.out / "summary.json"
    destination.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(destination)


if __name__ == "__main__":
    main()
