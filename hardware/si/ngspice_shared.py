"""Minimal ctypes wrapper around the ngspice shared library bundled with KiCad."""

from __future__ import annotations

import ctypes
import os
from ctypes import CFUNCTYPE, POINTER, Structure, c_bool, c_char_p, c_double, c_int, c_short, c_void_p
from pathlib import Path

import numpy as np

DEFAULT_DLL = Path(os.environ.get("NGSPICE_DLL", r"D:\Program Files\KiCad\10.0\bin\ngspice.dll"))


class _Complex(Structure):
    _fields_ = [("real", c_double), ("imag", c_double)]


class _VectorInfo(Structure):
    _fields_ = [
        ("v_name", c_char_p),
        ("v_type", c_int),
        ("v_flags", c_short),
        ("v_realdata", POINTER(c_double)),
        ("v_compdata", POINTER(_Complex)),
        ("v_length", c_int),
    ]


_SendChar = CFUNCTYPE(c_int, c_char_p, c_int, c_void_p)
_SendStat = CFUNCTYPE(c_int, c_char_p, c_int, c_void_p)
_ControlledExit = CFUNCTYPE(c_int, c_int, c_bool, c_bool, c_int, c_void_p)
_SendData = CFUNCTYPE(c_int, c_void_p, c_int, c_int, c_void_p)
_SendInitData = CFUNCTYPE(c_int, c_void_p, c_int, c_void_p)
_BGThreadRunning = CFUNCTYPE(c_int, c_bool, c_int, c_void_p)


class NgSpice:
    def __init__(self, dll_path: Path = DEFAULT_DLL) -> None:
        os.add_dll_directory(str(dll_path.parent))
        self._lib = ctypes.CDLL(str(dll_path))
        self.log: list[str] = []

        def _send_char(text, _id, _user):
            self.log.append(text.decode(errors="replace"))
            return 0

        def _noop_stat(_text, _id, _user):
            return 0

        def _exit(_status, _unload, _quit, _id, _user):
            return 0

        # Keep references so the callbacks are not garbage-collected.
        self._callbacks = (
            _SendChar(_send_char),
            _SendStat(_noop_stat),
            _ControlledExit(_exit),
            _SendData(0),
            _SendInitData(0),
            _BGThreadRunning(0),
        )
        self._lib.ngSpice_Init(*self._callbacks, None)
        self._lib.ngGet_Vec_Info.restype = POINTER(_VectorInfo)
        self._lib.ngSpice_CurPlot.restype = c_char_p

    def command(self, cmd: str) -> None:
        if self._lib.ngSpice_Command(cmd.encode()) != 0:
            raise RuntimeError(f"ngspice command failed: {cmd}\n" + "".join(self.log[-20:]))

    def load_netlist(self, netlist: str) -> None:
        lines = [ln.encode() for ln in netlist.strip().splitlines()]
        arr = (c_char_p * (len(lines) + 1))(*lines, None)
        if self._lib.ngSpice_Circ(arr) != 0:
            raise RuntimeError("ngspice rejected netlist\n" + "".join(self.log[-20:]))

    def vector(self, name: str) -> np.ndarray:
        info = self._lib.ngGet_Vec_Info(name.encode())
        if not info:
            raise KeyError(name)
        v = info.contents
        n = v.v_length
        if v.v_realdata:
            return np.ctypeslib.as_array(v.v_realdata, shape=(n,)).copy()
        comp = np.ctypeslib.as_array(v.v_compdata, shape=(n,)).copy()
        return comp["real"] + 1j * comp["imag"]

    def version_banner(self) -> str:
        self.log.clear()
        self.command("version")
        return "".join(self.log).strip()
