"""Transmission-line helpers for pre-layout LPDDR4 corner studies."""

from __future__ import annotations

import math
from dataclasses import dataclass

from materials import DEFAULT_DK, Dielectric, StriplineLayer

C0 = 2.99792458e8  # m/s
MIL_TO_M = 25.4e-6
INCH_TO_M = 0.0254


@dataclass(frozen=True)
class TLParams:
    z0_ohm: float
    td_s: float
    length_m: float
    er_eff: float
    r_series_ohm: float
    """Lumped series copper resistance for the whole segment (first-order loss)."""


def prop_delay_s_per_m(er_eff: float) -> float:
    return math.sqrt(er_eff) / C0


def tl_params(
    length_inch: float,
    z0_ohm: float,
    layer: StriplineLayer,
    diel: Dielectric = DEFAULT_DK,
    *,
    include_copper_r: bool = True,
) -> TLParams:
    """Build TL electrical params. Z0 is an *imposed* corner (34/39/44), not re-derived from W."""
    er = diel.dk
    length_m = length_inch * INCH_TO_M
    td = prop_delay_s_per_m(er) * length_m
    r_series = 0.0
    if include_copper_r:
        # 1 oz copper ≈ 1.37 mil thick; DC resistance per meter ≈ ρ /(W·t)
        t_m = 1.37 * MIL_TO_M * layer.copper_oz
        w_m = layer.w_mil * MIL_TO_M
        rho = 1.72e-8  # Ω·m, Cu
        r_per_m = rho / (w_m * t_m)
        # crude RF uplift (~2× at ~1 GHz for these geometries)
        r_series = 2.0 * r_per_m * length_m
    return TLParams(z0_ohm=z0_ohm, td_s=td, length_m=length_m, er_eff=er, r_series_ohm=r_series)


def spice_tline(name: str, n_in: str, n_out: str, p: TLParams) -> str:
    """Lossless T-element + optional series R at the near end (first-order loss)."""
    lines = []
    node = n_in
    if p.r_series_ohm > 0:
        mid = f"n_{name}_rs"
        lines.append(f"R{name}_cu {n_in} {mid} {p.r_series_ohm:.4g}")
        node = mid
    lines.append(f"T{name} {node} 0 {n_out} 0 Z0={p.z0_ohm:.4g} TD={p.td_s:.6g}")
    return "\n".join(lines)
