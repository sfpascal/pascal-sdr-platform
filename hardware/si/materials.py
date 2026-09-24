"""Locked dielectric / stackup constants for Pascal SDR SI (Y1-2116, S1000-2M)."""

from __future__ import annotations

from dataclasses import dataclass

# Shengyi S1000-2M datasheet (SPDR @ 56% RC) + catalog typicals.
# JLC impedance calculator uses fab-back-calculated Er (PP 2116 ≈ 4.25), not raw DS.


@dataclass(frozen=True)
class Dielectric:
    name: str
    dk: float
    df: float
    freq_hz: float
    note: str


S1000_2M_SPDR_1GHZ = Dielectric(
    name="S1000-2M SPDR 56%RC",
    dk=4.49,
    df=0.016,
    freq_hz=1e9,
    note="Shengyi DS (shengyi-usa S1000-2M-DS.pdf)",
)

S1000_2M_CATALOG_1GHZ = Dielectric(
    name="S1000-2M catalog",
    dk=4.6,
    df=0.018,
    freq_hz=1e9,
    note="Shengyi catalog / TI-hosted DS typical @1 GHz",
)

# Prefer for matching JLC netclass geometry (line widths already frozen to this Er family).
JLC_PP2116_ER = Dielectric(
    name="JLC PP2116 back-calc Er",
    dk=4.25,
    df=0.016,
    freq_hz=1e9,
    note="嘉立创公布 PP 2116 Er≈4.25（反推值）；Df 借用 SPDR 0.016",
)

# Default for pre-layout TL delay / loss in this repo.
DEFAULT_DK = JLC_PP2116_ER


@dataclass(frozen=True)
class StriplineLayer:
    name: str
    """Signal layer name."""
    w_mil: float
    """Trace width for 39 Ω target."""
    h_near_mil: float
    """Distance to nearest reference plane."""
    h_far_mil: float
    """Distance to far reference plane."""
    z0_nom_ohm: float
    copper_oz: float = 1.0


# JLCH101611Y1-2116 — see docs/specs/stackup-impedance-10l-2026-09-22.md §6
L5_DQ = StriplineLayer(
    name="L5",
    w_mil=6.3,
    h_near_mil=3.8,  # 0.097 mm PP to L4
    h_far_mil=7.87,  # 0.20 mm core to L6
    z0_nom_ohm=39.08,
)

L8_DQ = StriplineLayer(
    name="L8",
    w_mil=7.0,
    h_near_mil=4.4,  # 0.112 mm PP to L9
    h_far_mil=7.87,  # 0.20 mm core to L7
    z0_nom_ohm=39.18,
)

# Fab corner accepted for <50 Ω nets (JLCPCB): 39 ± 5 Ω
Z0_CORNERS_OHM = (34.0, 39.0, 44.0)

# LPDDR4 electrical defaults for simplified channel (from Micron z11m AT IBIS)
VDDQ = 1.1
RON_OHM = 40.0  # DWC / Micron 40 Ω drive family
ODT_OHM = 40.0
C_COMP_DRAM_PF = 0.79  # DQ_PD40 / DQ_IN_ODT40 typ
C_PKG_DRAM_PF = 0.93  # MT53D512M32D2DS package typ
# Controller pin capacitance ballpark (PS DDR PHY); refined later from zynquplus extract
C_COMP_PS_PF = 1.5
