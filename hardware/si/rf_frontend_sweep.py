"""Screen the ADRV9009 RF coupling capacitor and TX bias choke.

This is a topology/risk sweep, not a final matching sign-off.  The Murata
Touchstone file is measured at 20 C with a small signal and no DC bias.  The
TCM1-83X+ contribution is scalar typical insertion-loss data, so its phase and
return loss are not represented.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import skrf as rf


REPO = Path(__file__).resolve().parents[2]
TX_MODEL = (
    REPO
    / "hardware/imports/ADRV9009_Design_File_Package/Talise Design package"
    / "s-parameters/TX_Z_Packaged_Model.s1p"
)
DEFAULT_MURATA_DIR = Path(r"D:\sim\models\murata_lqw18an")
DEFAULT_OUT = Path(r"D:\sim\runs\rf_frontend_sweep")
REPORT_MHZ = np.array([75.0, 100.0, 400.0, 1000.0, 3000.0, 6000.0])
CAP_PF = (18.0, 47.0, 100.0, 220.0, 1000.0)
IDEAL_L_NH = (100.0, 160.0, 220.0, 330.0)

# TCM1-83X+ typical insertion loss digitized from the manufacturer's
# performance table.  Linear interpolation in log-frequency is only an
# estimate; it is not a substitute for a complex S-parameter model.
BALUN_MHZ = np.array([10.0, 70.0, 100.0, 1000.0, 6000.0])
BALUN_IL_DB = np.array([1.62, 1.63, 1.62, 1.25, 0.95])


def interp_complex(x: np.ndarray, xp: np.ndarray, fp: np.ndarray) -> np.ndarray:
    """Interpolate a complex response on a logarithmic frequency axis."""
    lx = np.log10(x)
    lxp = np.log10(xp)
    return np.interp(lx, lxp, fp.real) + 1j * np.interp(lx, lxp, fp.imag)


def interp_complex_linear(
    x: np.ndarray, xp: np.ndarray, fp: np.ndarray
) -> np.ndarray:
    """Interpolate complex data linearly, including a possible DC sample."""
    return np.interp(x, xp, fp.real) + 1j * np.interp(x, xp, fp.imag)


def series_impedance(network: rf.Network, frequency_hz: np.ndarray) -> np.ndarray:
    """Return the measured two-terminal series impedance (ABCD B term)."""
    measured = network.a[:, 0, 1]
    return interp_complex(frequency_hz, network.f, measured)


def s21_from_series_shunt(
    frequency_hz: np.ndarray,
    capacitance_f: float,
    differential_shunt_ohm: np.ndarray,
    z0: float = 50.0,
) -> np.ndarray:
    """S21 of a series capacitor followed by a differential shunt impedance."""
    zc = 1.0 / (1j * 2.0 * np.pi * frequency_hz * capacitance_f)
    y = 1.0 / differential_shunt_ohm
    # ABCD(series Zc) @ ABCD(shunt Y)
    a = 1.0 + zc * y
    b = zc
    c = y
    d = np.ones_like(a)
    return 2.0 / (a + b / z0 + c * z0 + d)


def s21_series_capacitor(
    frequency_hz: np.ndarray, capacitance_f: float, z0: float = 50.0
) -> np.ndarray:
    """S21 of only a series capacitor between matched z0 ports."""
    zc = 1.0 / (1j * 2.0 * np.pi * frequency_hz * capacitance_f)
    return 2.0 / (2.0 + zc / z0)


def loss_db(s21: np.ndarray) -> np.ndarray:
    return -20.0 * np.log10(np.maximum(np.abs(s21), 1e-15))


def sampled(values: np.ndarray, frequency_hz: np.ndarray) -> list[float]:
    target = REPORT_MHZ * 1e6
    return np.interp(np.log10(target), np.log10(frequency_hz), values).tolist()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--murata-dir", type=Path, default=DEFAULT_MURATA_DIR)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    frequency_hz = np.geomspace(50e6, 6e9, 1201)
    ng = rf.Network(args.murata_dir / "LQW18AN43NG00.s2p")
    nj = rf.Network(args.murata_dir / "LQW18AN43NJ00.s2p")
    tx = rf.Network(TX_MODEL)

    z_l_ng = series_impedance(ng, frequency_hz)
    z_l_nj = series_impedance(nj, frequency_hz)
    z_diff_ng = 2.0 * z_l_ng
    z_diff_nj = 2.0 * z_l_nj
    balun_loss = np.interp(
        np.log10(frequency_hz), np.log10(BALUN_MHZ * 1e6), BALUN_IL_DB
    )

    cap_losses: dict[str, np.ndarray] = {}
    rx_cap_only_losses: dict[str, np.ndarray] = {}
    for value_pf in CAP_PF:
        s21 = s21_from_series_shunt(
            frequency_hz, value_pf * 1e-12, z_diff_ng
        )
        cap_losses[f"{value_pf:g}pF"] = loss_db(s21)
        rx_cap_only_losses[f"{value_pf:g}pF"] = loss_db(
            s21_series_capacitor(frequency_hz, value_pf * 1e-12)
        )

    ideal_chokes: dict[str, np.ndarray] = {}
    for value_nh in IDEAL_L_NH:
        ideal_z = 2j * np.pi * frequency_hz * value_nh * 1e-9
        ideal_chokes[f"{value_nh:g}nH"] = np.abs(2.0 * ideal_z)

    tx_z = interp_complex_linear(REPORT_MHZ * 1e6, tx.f, tx.z[:, 0, 0])
    report_hz = REPORT_MHZ * 1e6
    z_ng_report = interp_complex(report_hz, frequency_hz, z_l_ng)
    z_nj_report = interp_complex(report_hz, frequency_hz, z_l_nj)
    cap18_x = np.abs(1.0 / (2j * np.pi * report_hz * 18e-12))

    rows = []
    for index, mhz in enumerate(REPORT_MHZ):
        row = {
            "frequency_mhz": float(mhz),
            "tx_packaged_z_ohm": {
                "real": float(tx_z[index].real),
                "imag": float(tx_z[index].imag),
            },
            "choke_ng_series_z_ohm": {
                "real": float(z_ng_report[index].real),
                "imag": float(z_ng_report[index].imag),
                "magnitude": float(abs(z_ng_report[index])),
            },
            "choke_nj_series_z_ohm": {
                "real": float(z_nj_report[index].real),
                "imag": float(z_nj_report[index].imag),
                "magnitude": float(abs(z_nj_report[index])),
            },
            "differential_shunt_ng_magnitude_ohm": float(
                abs(2.0 * z_ng_report[index])
            ),
            "cap_18pf_reactance_ohm": float(cap18_x[index]),
            "balun_typical_scalar_loss_db": float(
                np.interp(np.log10(mhz), np.log10(BALUN_MHZ), BALUN_IL_DB)
            ),
        }
        for label, values in cap_losses.items():
            path_loss = sampled(values, frequency_hz)[index]
            rx_path_loss = sampled(rx_cap_only_losses[label], frequency_hz)[index]
            row[f"tx_path_loss_{label}_db"] = float(path_loss)
            row[f"tx_path_plus_balun_{label}_db"] = float(
                path_loss + row["balun_typical_scalar_loss_db"]
            )
            row[f"rx_cap_only_loss_{label}_db"] = float(rx_path_loss)
        rows.append(row)

    summary = {
        "scope": "F28/F29 topology screening; not final matching sign-off",
        "reference_impedance_ohm": 50.0,
        "assumptions": [
            "Ideal 1:1 balun reflects a 50 ohm single-ended load as 50 ohm differential.",
            "Two equal TX bias chokes to an AC-grounded supply form a 2*Z_L differential shunt.",
            "Murata S-parameters are 20 C small-signal data without DC bias.",
            "TCM1-83X+ loss is scalar typical data; phase and return loss are omitted.",
            "PCB pads, traces, GPPO transition and pi matching parts are omitted.",
        ],
        "report_rows": rows,
        "ideal_choke_boundary_magnitude_ohm": {
            label: sampled(values, frequency_hz)
            for label, values in ideal_chokes.items()
        },
    }
    (args.out / "summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    fig, axes = plt.subplots(2, 1, figsize=(9, 9), constrained_layout=True)
    axes[0].semilogx(frequency_hz / 1e6, np.abs(z_diff_ng), label="43 nH NG, 2×|Z|")
    axes[0].semilogx(frequency_hz / 1e6, np.abs(z_diff_nj), "--", label="43 nH NJ, 2×|Z|")
    for label, values in ideal_chokes.items():
        axes[0].semilogx(frequency_hz / 1e6, values, ":", label=f"ideal {label}, 2×|Z|")
    axes[0].axhline(150.0, color="black", linewidth=1, label="3×50 Ω criterion")
    axes[0].set_yscale("log")
    axes[0].set_ylabel("Differential shunt magnitude (Ω)")
    axes[0].set_title("TX bias-choke screening")
    axes[0].grid(True, which="both", alpha=0.3)
    axes[0].legend(ncol=2, fontsize=8)

    for label, values in cap_losses.items():
        axes[1].semilogx(frequency_hz / 1e6, values, label=label)
    axes[1].set_xlabel("Frequency (MHz)")
    axes[1].set_ylabel("Path loss before balun (dB)")
    axes[1].set_title("Ideal series capacitor + measured 43 nH NG choke")
    axes[1].grid(True, which="both", alpha=0.3)
    axes[1].legend()
    fig.savefig(args.out / "rf_frontend_sweep.png", dpi=180)
    print(args.out / "summary.json")
    print(args.out / "rf_frontend_sweep.png")


if __name__ == "__main__":
    main()
