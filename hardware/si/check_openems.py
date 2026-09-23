"""Smoke-test openEMS: engine, Python bindings and port post-processing.

Run with:  D:\\sim\\ems.cmd hardware\\si\\check_openems.py
A lone 50-ohm lumped port with nothing connected sees an open circuit, so |S11| must be ~0 dB.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS

sim_path = Path(os.environ.get("SIM_RUNS", r"D:\sim\runs")) / "smoke_openems"
sim_path.mkdir(parents=True, exist_ok=True)

fdtd = openEMS(NrTS=6000, EndCriteria=1e-4)
fdtd.SetGaussExcite(1e9, 1e9)
fdtd.SetBoundaryCond(["MUR"] * 6)

csx = ContinuousStructure()
fdtd.SetCSX(csx)
mesh = csx.GetGrid()
mesh.SetDeltaUnit(1e-3)
for axis in "xyz":
    mesh.AddLine(axis, np.linspace(-20, 20, 41))

port = fdtd.AddLumpedPort(1, 50, [-1, 0, -2], [1, 0, 2], "z", excite=1.0)
fdtd.Run(str(sim_path), verbose=0, cleanup=True)

freq = np.linspace(0.1e9, 2e9, 20)
port.CalcPort(str(sim_path), freq)
s11_db = 20 * np.log10(np.abs(port.uf_ref / port.uf_inc))
assert np.all(np.abs(s11_db) < 1.0), s11_db
print(f"openEMS OK: open lumped port |S11| = {s11_db.min():.2f}..{s11_db.max():.2f} dB (expect ~0 dB)")
sys.exit(0)
