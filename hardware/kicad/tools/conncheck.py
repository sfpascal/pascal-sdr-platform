"""Intent-vs-netlist check: every pin the page generators wire to a net must land in exactly that net.

Records (ref, pin, net) from pagekit while generating, exports the KiCad netlist, then reports
shorts (one KiCad net carrying several intended nets) and opens (one intended net split).
Usage: python conncheck.py [tmpdir]
"""
import collections
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_frame  # noqa: E402
import kisch  # noqa: E402
import pagekit  # noqa: E402
from frame_data import BUSES  # noqa: E402

PROJ = os.path.join(HERE, "..", "pascal-sdr-min")
TMP = sys.argv[1] if len(sys.argv) > 1 else r"D:\pascal-build\conncheck"
CLI = os.environ.get("KICAD_CLI", r"D:\Program Files\KiCad\10.0\bin\kicad-cli.exe")

intent = []  # (page, ref, pin, net)
_last = {"sym": None}

_sym_init = pagekit.Sym.__init__


def sym_init(self, *a, **k):
    _sym_init(self, *a, **k)
    self.ref = None
    _last["sym"] = self


pagekit.Sym.__init__ = sym_init

_symbol = kisch.Sheet.symbol


def symbol(self, lib_id, x, y, ref, *a, **k):
    s = _last["sym"]
    if s is not None and s.ref is None and not ref.startswith("#"):
        s.ref = ref
    return _symbol(self, lib_id, x, y, ref, *a, **k)


kisch.Sheet.symbol = symbol

_conn = pagekit.Page.conn


def conn(self, sym, pin, net, n=1, ldir=None):
    if net is not None and getattr(sym, "ref", None):
        intent.append((self.s.key, sym.ref, str(pin), net))
    return _conn(self, sym, pin, net, n, ldir)


pagekit.Page.conn = conn

_tie = pagekit.Page.tie


def tie(self, sym, pins, net, n=1):
    for p in pins:
        if getattr(sym, "ref", None):
            intent.append((self.s.key, sym.ref, str(p), net))
    return _tie(self, sym, pins, net, n)


pagekit.Page.tie = tie


def norm(page, net):
    if net == "GND" or net in pagekit.RAILS:
        return net
    head = net.split(".")[0]
    if head in BUSES:
        return net
    return f"{page}:{net}"


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    for fn in ("pascal-sdr-min.kicad_pro", "sym-lib-table", "fp-lib-table"):
        shutil.copy(os.path.join(PROJ, fn), TMP)
    gen_frame.update_project(TMP, gen_frame.build_root(TMP, False, True))
    xmlp = os.path.join(TMP, "n.xml")
    subprocess.run([CLI, "sch", "export", "netlist", "--format", "kicadxml", "-o", xmlp,
                    os.path.join(TMP, "pascal-sdr-min.kicad_sch")], capture_output=True, check=True)
    actual = {}
    for n in ET.parse(xmlp).getroot().iter("net"):
        for x in n.iter("node"):
            actual[(x.get("ref"), x.get("pin"))] = n.get("name")

    want = {}
    conflict = []
    for page, ref, pin, net in intent:
        k = (ref, pin)
        v = norm(page, net)
        if k in want and want[k] != v:
            conflict.append((ref, pin, want[k], v))
        want[k] = v
    by_actual = collections.defaultdict(set)
    by_intent = collections.defaultdict(set)
    missing = []
    for k, v in want.items():
        a = actual.get(k)
        if a is None:
            missing.append((k, v))
            continue
        by_actual[a].add(v)
        by_intent[v].add(a)

    shorts = {a: v for a, v in by_actual.items() if len(v) > 1}
    opens = {v: a for v, a in by_intent.items() if len(a) > 1}
    print(f"intent pins {len(want)}, missing {len(missing)}, pin conflicts {len(conflict)}, "
          f"shorts {len(shorts)}, opens {len(opens)}")
    for c in conflict:
        print("CONFLICT", c)
    for a, v in sorted(shorts.items(), key=lambda t: -len(t[1])):
        print("SHORT", a, "<-", sorted(v)[:12], "..." if len(v) > 12 else "")
    for v, a in sorted(opens.items()):
        print("OPEN", v, "->", sorted(a))
    for k, v in missing[:30]:
        print("MISSING", k, v)
    pins_per = collections.Counter(want.values())
    for v, n in sorted(pins_per.items()):
        if n == 1:
            ref, pin = next(k for k, x in want.items() if x == v)
            print("SINGLE", v, ref, pin)
    refs = collections.defaultdict(set)
    for page, ref, _pin, _net in intent:
        refs[ref].add(page)
    for ref, pages in sorted(refs.items()):
        if len(pages) > 1:
            print("REF-MULTIPAGE", ref, sorted(pages))


if __name__ == "__main__":
    main()
