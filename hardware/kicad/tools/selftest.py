import collections
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from frame_data import BUSES, USES  # noqa: E402

PROJ = os.path.join(HERE, "..", "pascal-sdr-min")
TMP = sys.argv[1] if len(sys.argv) > 1 else r"D:\pascal-build\frame_selftest"
CLI = os.environ.get("KICAD_CLI", r"D:\Program Files\KiCad\10.0\bin\kicad-cli.exe")

shutil.rmtree(TMP, ignore_errors=True)
os.makedirs(TMP)
for fn in ("pascal-sdr-min.kicad_pro", "sym-lib-table", "fp-lib-table"):
    shutil.copy(os.path.join(PROJ, fn), TMP)
subprocess.run([sys.executable, os.path.join(HERE, "gen_frame.py"), "--out", TMP, "--force", "--selftest"], check=True)
xmlp = os.path.join(TMP, "n.xml")
r = subprocess.run([CLI, "sch", "export", "netlist", "--format", "kicadxml", "-o", xmlp,
                    os.path.join(TMP, "pascal-sdr-min.kicad_sch")], capture_output=True)
print("netlist rc", r.returncode)
root = ET.parse(xmlp).getroot()
testnet = {}
for c in root.iter("comp"):
    for p in c.iter("property"):
        if p.get("name") == "TEST_NET":
            testnet[c.get("ref")] = p.get("value")
expected = collections.defaultdict(set)
for ref, tn in testnet.items():
    expected[tn].add(ref)
bad = 0
seen = set()
for n in root.iter("net"):
    refs = {x.get("ref") for x in n.iter("node") if x.get("pin") == "1" and x.get("ref") in testnet}
    if not refs:
        continue
    tns = {testnet[r] for r in refs}
    if len(tns) != 1:
        print("SHORT", n.get("name"), sorted(tns))
        bad += 1
        continue
    tn = tns.pop()
    if tn in seen:
        print("SPLIT", tn, n.get("name"), sorted(refs))
        bad += 1
    seen.add(tn)
    if refs != expected[tn]:
        print("PARTIAL", tn, n.get("name"), sorted(refs), "expected", sorted(expected[tn]))
        bad += 1
# members expected on >= 2 pages must be connected across pages
multi = [tn for tn, refs in expected.items() if len(refs) >= 2]
single = [tn for tn, refs in expected.items() if len(refs) == 1]
print(f"test nets {len(expected)}, multi-page {len(multi)}, single-page members {len(single)}, problems {bad}")
print("single-page members (used on only one page):", sorted(single))
sys.exit(1 if bad else 0)
