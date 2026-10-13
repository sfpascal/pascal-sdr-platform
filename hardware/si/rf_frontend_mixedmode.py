"""Mixed-mode screening model for the ADRV9009 TX passive RF path.

Topology:

    differential source
        -> two TCCH-80+ shunt bias chokes
        -> TCM1-83X+ balanced ports
        -> 100 pF series DC block
        -> 50 ohm single-ended load

This closes the component-level complex-S-parameter screening gap.  It does
not include PCB/GPPO electromagnetic models and is not a production sign-off.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import skrf as rf


REPO = Path(__file__).resolve().parents[2]
DEFAULT_TCCH_DIR = Path(r"D:\sim\models\tcch80\s2p")
DEFAULT_TCM = Path(
    r"D:\sim\models\tcm1_83x\unzipped\TCM1-83X+_Unit1.s3p"
)
DEFAULT_CAP = Path(
    r"D:\sim\models\murata_mlcc\target"
    r"\Temperature_compensating\1005_0402\GRM1555C1H101JA01.s2p"
)
DEFAULT_TX = (
    REPO
    / "hardware/imports/ADRV9009_Design_File_Package/Talise Design package"
    / "s-parameters/TX_Z_Packaged_Model.s1p"
)
DEFAULT_OUT = Path(r"D:\sim\runs\rf_frontend_mixedmode")
REPORT_MHZ = np.array([75.0, 100.0, 400.0, 1000.0, 3000.0, 5000.0, 6000.0])


def interp_complex(
    frequency_hz: np.ndarray, source_hz: np.ndarray, values: np.ndarray
) -> np.ndarray:
    """Log-frequency interpolation of a one-dimensional complex response."""
    positive = source_hz > 0.0
    source_hz = source_hz[positive]
    values = values[positive]
    x = np.log10(frequency_hz)
    xp = np.log10(source_hz)
    return np.interp(x, xp, values.real) + 1j * np.interp(x, xp, values.imag)


def interp_matrix(
    frequency_hz: np.ndarray, source_hz: np.ndarray, values: np.ndarray
) -> np.ndarray:
    """Log-frequency interpolation of an N-port matrix response."""
    result = np.empty((frequency_hz.size, values.shape[1], values.shape[2]), complex)
    for row in range(values.shape[1]):
        for column in range(values.shape[2]):
            result[:, row, column] = interp_complex(
                frequency_hz, source_hz, values[:, row, column]
            )
    return result


def tcch_shunt_impedance(
    network: rf.Network, frequency_hz: np.ndarray
) -> np.ndarray:
    """Extract the choke shunt impedance from the measured bias-tee two-port."""
    shunt_admittance = network.a[:, 1, 0]
    impedance = 1.0 / shunt_admittance
    return interp_complex(frequency_hz, network.f, impedance)


def capacitor_series_impedance(
    network: rf.Network, frequency_hz: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Return series Z; use a declared low-frequency extrapolation below S2P range."""
    measured = network.a[:, 0, 1]
    result = interp_complex(
        np.maximum(frequency_hz, network.f[0]), network.f, measured
    )
    extrapolated = frequency_hz < network.f[0]
    if np.any(extrapolated):
        z_at_floor = measured[0]
        capacitance = -1.0 / (
            2.0 * np.pi * network.f[0] * z_at_floor.imag
        )
        result[extrapolated] = z_at_floor.real + 1.0 / (
            1j * 2.0 * np.pi * frequency_hz[extrapolated] * capacitance
        )
    return result, extrapolated


def solve_path(
    balun_y: np.ndarray,
    choke_p: complex,
    choke_n: complex,
    cap_z: complex,
    source_z: complex,
    load_ohm: float = 50.0,
) -> dict[str, complex | float]:
    """Solve one frequency using nodal admittance at [single-ended, P, N]."""
    passive_y = balun_y.copy()
    passive_y[1, 1] += 1.0 / choke_p
    passive_y[2, 2] += 1.0 / choke_n

    load_branch_z = cap_z + load_ohm
    passive_y[0, 0] += 1.0 / load_branch_z

    # Differential input impedance of the loaded passive network.
    differential_current = np.array([0.0, 1.0, -1.0], complex)
    passive_voltage = np.linalg.solve(passive_y, differential_current)
    input_z = passive_voltage[1] - passive_voltage[2]
    gamma = (input_z - 50.0) / (input_z + 50.0)

    # Norton equivalent of a differential Thevenin source with Vs = 1 Vrms.
    source_y = 1.0 / source_z
    driven_y = passive_y.copy()
    driven_y[1, 1] += source_y
    driven_y[2, 2] += source_y
    driven_y[1, 2] -= source_y
    driven_y[2, 1] -= source_y
    driven_i = np.array([0.0, source_y, -source_y], complex)
    voltage = np.linalg.solve(driven_y, driven_i)

    load_voltage = voltage[0] * load_ohm / load_branch_z
    delivered_power = abs(load_voltage) ** 2 / load_ohm
    available_power = 1.0 / (4.0 * source_z.real)
    gain = delivered_power / available_power
    input_vdiff = voltage[1] - voltage[2]
    input_vcm = 0.5 * (voltage[1] + voltage[2])

    return {
        "gain": float(gain),
        "loss_db": float(-10.0 * np.log10(max(gain, 1e-30))),
        "input_z": input_z,
        "input_return_loss_db": float(
            -20.0 * np.log10(max(abs(gamma), 1e-30))
        ),
        "input_common_mode_db": float(
            20.0
            * np.log10(max(abs(input_vcm / input_vdiff), 1e-30))
        ),
    }


def complex_json(value: complex) -> dict[str, float]:
    return {"real": float(value.real), "imag": float(value.imag)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tcch-dir", type=Path, default=DEFAULT_TCCH_DIR)
    parser.add_argument("--tcm", type=Path, default=DEFAULT_TCM)
    parser.add_argument("--cap", type=Path, default=DEFAULT_CAP)
    parser.add_argument("--tx", type=Path, default=DEFAULT_TX)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    frequency_hz = np.geomspace(75e6, 6e9, 1401)
    tcch = {
        "U1": rf.Network(
            args.tcch_dir / "TCCH-80+_AP190595_S_PARAM_U1_100mA.s2p"
        ),
        "U2": rf.Network(
            args.tcch_dir / "TCCH-80+_AP190595_S_PARAM_U2_100mA.s2p"
        ),
    }
    choke_z = {
        name: tcch_shunt_impedance(network, frequency_hz)
        for name, network in tcch.items()
    }

    balun = rf.Network(args.tcm)
    balun_y = interp_matrix(frequency_hz, balun.f, balun.y)
    capacitor = rf.Network(args.cap)
    cap_z, cap_extrapolated = capacitor_series_impedance(
        capacitor, frequency_hz
    )
    tx = rf.Network(args.tx)
    tx_z = interp_complex(frequency_hz, tx.f, tx.z[:, 0, 0])

    pairings = {
        "U1-U1": ("U1", "U1"),
        "U2-U2": ("U2", "U2"),
        "U1-U2": ("U1", "U2"),
    }
    results: dict[str, dict[str, np.ndarray]] = {}
    for pairing, (p_name, n_name) in pairings.items():
        results[pairing] = {}
        for source_name, source_z in {
            "50ohm": np.full(frequency_hz.size, 50.0 + 0j),
            "adrv9009_packaged": tx_z,
        }.items():
            solved = [
                solve_path(
                    balun_y[index],
                    choke_z[p_name][index],
                    choke_z[n_name][index],
                    cap_z[index],
                    source_z[index],
                )
                for index in range(frequency_hz.size)
            ]
            results[pairing][source_name] = {
                "loss_db": np.array([item["loss_db"] for item in solved]),
                "input_return_loss_db": np.array(
                    [item["input_return_loss_db"] for item in solved]
                ),
                "input_common_mode_db": np.array(
                    [item["input_common_mode_db"] for item in solved]
                ),
            }

    report_rows = []
    for report_mhz in REPORT_MHZ:
        index = int(np.argmin(abs(frequency_hz - report_mhz * 1e6)))
        row: dict[str, object] = {
            "frequency_mhz": float(report_mhz),
            "actual_frequency_mhz": float(frequency_hz[index] / 1e6),
            "capacitor_series_z_ohm": complex_json(cap_z[index]),
            "capacitor_low_frequency_extrapolation": bool(
                cap_extrapolated[index]
            ),
            "tx_packaged_z_ohm": complex_json(tx_z[index]),
            "tcch_u1_shunt_z_ohm": complex_json(choke_z["U1"][index]),
            "tcch_u2_shunt_z_ohm": complex_json(choke_z["U2"][index]),
        }
        for pairing in pairings:
            for source_name in ("50ohm", "adrv9009_packaged"):
                values = results[pairing][source_name]
                prefix = f"{pairing}_{source_name}"
                row[f"{prefix}_loss_db"] = float(values["loss_db"][index])
                row[f"{prefix}_input_return_loss_db"] = float(
                    values["input_return_loss_db"][index]
                )
                row[f"{prefix}_input_common_mode_db"] = float(
                    values["input_common_mode_db"][index]
                )
        report_rows.append(row)

    component_losses = np.stack(
        [results[pairing]["50ohm"]["loss_db"] for pairing in pairings]
    )
    component_return_losses = np.stack(
        [
            results[pairing]["50ohm"]["input_return_loss_db"]
            for pairing in pairings
        ]
    )
    summary = {
        "scope": "component-level mixed-mode screening; PCB/GPPO EM omitted",
        "frequency_hz": {
            "minimum": float(frequency_hz[0]),
            "maximum": float(frequency_hz[-1]),
            "points": int(frequency_hz.size),
        },
        "models": {
            "tcch": [
                str(
                    args.tcch_dir
                    / f"TCCH-80+_AP190595_S_PARAM_{unit}_100mA.s2p"
                )
                for unit in ("U1", "U2")
            ],
            "tcm": str(args.tcm),
            "capacitor": str(args.cap),
            "adrv9009_tx": str(args.tx),
        },
        "component_model_envelope": {
            "maximum_transducer_loss_db": float(np.max(component_losses)),
            "minimum_input_return_loss_db": float(
                np.min(component_return_losses)
            ),
            "maximum_pairing_loss_spread_db": float(
                np.max(np.ptp(component_losses, axis=0))
            ),
        },
        "assumptions": [
            "TCCH ABCD C term is interpreted as the bias-tee shunt admittance.",
            "Two TCCH devices are connected from the balanced nodes to an AC-grounded supply.",
            "TCM S3P port 1 is single-ended and ports 2/3 are the balanced pair.",
            "The load is 50 ohm single-ended after the series capacitor.",
            "The Murata capacitor model starts at 100 MHz; 75-100 MHz uses ESR plus effective-C extrapolation from its first point.",
            "PCB pads, traces, pi footprints and GPPO launch are omitted.",
        ],
        "report_rows": report_rows,
    }
    (args.out / "summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    fig, axes = plt.subplots(2, 1, figsize=(9, 8), constrained_layout=True)
    for pairing in pairings:
        axes[0].semilogx(
            frequency_hz / 1e6,
            results[pairing]["50ohm"]["loss_db"],
            label=pairing,
        )
        axes[1].semilogx(
            frequency_hz / 1e6,
            results[pairing]["50ohm"]["input_return_loss_db"],
            label=pairing,
        )
    axes[0].set_ylabel("Transducer loss (dB)")
    axes[0].set_title("TCCH + TCM1-83X+ + 100 pF, 50 Ω differential source")
    axes[0].grid(True, which="both", alpha=0.3)
    axes[0].legend()
    axes[1].set_xlabel("Frequency (MHz)")
    axes[1].set_ylabel("Differential input return loss (dB)")
    axes[1].set_title("Loaded passive-network input match")
    axes[1].grid(True, which="both", alpha=0.3)
    axes[1].legend()
    fig.savefig(args.out / "rf_frontend_mixedmode.png", dpi=180)

    print(args.out / "summary.json")
    print(args.out / "rf_frontend_mixedmode.png")


if __name__ == "__main__":
    main()
