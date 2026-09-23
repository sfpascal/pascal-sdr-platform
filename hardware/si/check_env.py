"""Smoke-test every component of the local SI toolchain.

Run with:  D:\\sim\\venv\\Scripts\\python.exe hardware\\si\\check_env.py
"""

from __future__ import annotations

import ctypes
import re
import sys
import traceback
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

MODELS = Path(r"D:\sim\models")
ZYNQ_IBS = Path(r"D:\AMDDesignTools\2025.2\Vivado\data\parts\xilinx\zynquplus\public\ibis\zynquplus.ibs")
ADI_TX = MODELS / "adrv9009_ami" / "tx_serializer"
ADI_RX = MODELS / "adrv9009_ami" / "rx_deserializer"

results: list[tuple[str, bool, str]] = []


def check(name):
    def deco(fn):
        try:
            detail = fn()
            results.append((name, True, detail or ""))
        except Exception as exc:  # noqa: BLE001
            results.append((name, False, f"{exc.__class__.__name__}: {exc}\n{traceback.format_exc(limit=2)}"))
        return fn
    return deco


@check("ngspice (KiCad shared lib): RC transient")
def _ngspice():
    from ngspice_shared import NgSpice

    ng = NgSpice()
    banner = ng.version_banner().splitlines()
    ng.load_netlist(
        """
        rc smoke test
        V1 in 0 PULSE(0 1 0 1p 1p 10n 20n)
        R1 in out 1k
        C1 out 0 1p
        .tran 1p 5n
        .end
        """
    )
    ng.command("run")
    t = ng.vector("time")
    v = ng.vector("out")
    tau_expected = 1e3 * 1e-12
    idx = np.searchsorted(v, 1 - np.exp(-1))
    tau_sim = t[idx]
    err = abs(tau_sim - tau_expected) / tau_expected
    assert err < 0.05, f"tau {tau_sim:.3e} vs {tau_expected:.3e}"
    m = re.search(r"ngspice-\d+(\.\d+)?", " ".join(banner))
    return f"{m.group(0) if m else '?'} | tau={tau_sim*1e12:.3f} ps (expect 1.000 ps)"


@check("scikit-rf: ADRV9009 serializer package s16p")
def _skrf():
    import skrf as rf

    f = next((ADI_TX / "package").glob("*.s16p"))
    ntw = rf.Network(str(f))
    return f"{ntw.nports} ports, {len(ntw.f)} pts, {ntw.f[0]/1e9:.3f}-{ntw.f[-1]/1e9:.1f} GHz"


@check("ADRV9009 AMI DLLs: load + export AMI_Init/AMI_GetWave/AMI_Close")
def _ami_dll():
    out = []
    for dll in [ADI_TX / "ibis" / "tgen3v1_tx_64.dll", ADI_RX / "ibis" / "AnalogDevices_rgen0v1_64.dll"]:
        lib = ctypes.CDLL(str(dll))
        syms = [s for s in ("AMI_Init", "AMI_GetWave", "AMI_Close") if hasattr(lib, s)]
        assert "AMI_Init" in syms and "AMI_Close" in syms, f"{dll.name}: {syms}"
        out.append(f"{dll.name}: {'/'.join(syms)}")
    return "; ".join(out)


@check("pyibis-ami: parse ADRV9009 .ami parameter trees")
def _ami_parse():
    from pyibisami.ami.parser import AMIParamConfigurator

    out = []
    for ami in [ADI_TX / "ibis" / "tgen3v1_tx.ami", ADI_RX / "ibis" / "rgen0v1_rx.ami"]:
        cfg = AMIParamConfigurator(ami.read_text(errors="replace"))
        names = sorted(cfg.ami_param_defs.get("Model_Specific", {}).keys())
        out.append(f"{ami.name}: {len(names)} model-specific params")
    return "; ".join(out)


@check("pyibis-ami: IBIS-AMI init + impulse response (ADRV9009 TX)")
def _ami_run():
    from pyibisami.ami.model import AMIModel, AMIModelInitializer
    from pyibisami.ami.parser import AMIParamConfigurator

    ami = ADI_TX / "ibis" / "tgen3v1_tx.ami"
    cfg = AMIParamConfigurator(ami.read_text(errors="replace"))
    params = cfg.input_ami_params
    ui = 1 / 9.8304e9
    ts = ui / 32
    n = 1024
    imp = np.zeros(n)
    imp[0] = 1 / ts
    init = AMIModelInitializer(params, info_params=cfg.info_ami_params)
    init.sample_interval = ts
    init.bit_time = ui
    init.channel_response = imp
    model = AMIModel(str(ADI_TX / "ibis" / "tgen3v1_tx_64.dll"))
    model.initialize(init)
    h = np.array(model.initOut) * ts
    msg = (model.msg or b"").decode(errors="replace").strip().splitlines()
    return f"impulse len {len(h)}, sum={h.sum():.3f}, peak={h.max():.3f}; msg: {msg[0] if msg else '-'}"


@check("Zynq US+ IBIS: PS LPDDR4 buffer models present")
def _zynq_ibs():
    wanted = ["DWC_D5MPL4_40", "DWC_D5MPL4_80ODT40", "DWC_D5MQL4_40", "DWC_D5MQL4_80ODT40", "DWC_D5MCL4_40"]
    found = set()
    with ZYNQ_IBS.open(errors="replace") as fh:
        for line in fh:
            m = re.match(r"\[Model\]\s+(\S+)", line)
            if m and m.group(1) in wanted:
                found.add(m.group(1))
    missing = sorted(set(wanted) - found)
    assert not missing, f"missing {missing}"
    return f"{len(found)}/{len(wanted)} LPDDR4 models found in {ZYNQ_IBS.name}"


@check("PyBERT GUI package importable")
def _pybert():
    import importlib.metadata as md

    import pybert  # noqa: F401

    return f"PipBERT {md.version('PipBERT')}"


if __name__ == "__main__":
    width = max(len(n) for n, *_ in results)
    ok = True
    for name, passed, detail in results:
        ok &= passed
        print(f"[{'PASS' if passed else 'FAIL'}] {name.ljust(width)}  {detail.splitlines()[0] if detail else ''}")
        if not passed:
            print("       " + detail.replace("\n", "\n       "))
    sys.exit(0 if ok else 1)
