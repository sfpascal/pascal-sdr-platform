"""锁料表 .pcba-workflow/sourcing-lock.csv 维护（网表 + 嘉立创元件接口 + 3D 外框核对）。

  refresh  按网表刷新位号 / 数量；有 JLCPCB/LCSC 编号的行刷新库存、阶梯价、库分类、费用
  add      网表里未入表的贴装件（DNP / 测试点 / 安装孔 / Tag-Connect 除外）新增行：
           阻容按值 / 耐压 / 介质 / 尺寸选嘉立创基础库（没有再扩展库），其余按 value 当料号查
  check3d  PCB 上每个封装的 3D 模型 XY 外框对比库封装 F.Fab 外框，结果写入 model_3d_status
  normalize 修正锁料表生命周期状态，并写入已确认的完整连接器料号
  reconcile 不联网，按现有网表同值/同封装行增删位号并刷新数量

用法（KiCad 自带 python，需联网）：
  "D:\\Program Files\\KiCad\\10.0\\bin\\python.exe" hardware/kicad/tools/sourcing_lock.py refresh|add|check3d|normalize|reconcile [--dry-run]
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import math
import os
import re
import sys
import time
import urllib.request
from collections import defaultdict

import floorplan_pcb as fpl
from pcb_3d import SUBST

REPO = os.path.abspath(os.path.join(fpl.KDIR, "..", ".."))
LOCK = os.path.join(REPO, ".pcba-workflow", "sourcing-lock.csv")
CACHE = os.path.join(fpl.BUILD, "jlc_cache.json")
API = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
ASSEMBLY_QTY = 10
EXTENDED_FEE = 3.0  # 嘉立创扩展库每种料换料费（USD）；基础库 / 优选扩展库 0
KICAD_3D = os.environ.get("KICAD10_3DMODEL_DIR", r"D:\Program Files\KiCad\10.0\share\kicad\3dmodels")
NOW = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()

# --------------------------------------------------------------------------- 网表

def board_parts():
    """贴装件 {ref: (value, footprint, sheet)}；DNP / 不进 BOM / 测试点 / 安装孔 / Tag-Connect 不算"""
    path = fpl.export_netlist()
    txt = open(path, encoding="utf-8").read()
    comps, _ = fpl.parse_net(path)
    skip = set()
    for b in re.split(r"\n\s*\(comp\s", txt.split("(libparts", 1)[0])[1:]:
        ref = re.search(r'\(ref "([^"]*)"\)', b).group(1)
        if re.search(r'\(property\s*\(name "(dnp|exclude_from_bom|exclude_from_board)"\)', b):
            skip.add(ref)
    out = {}
    for c in comps:
        if (c["ref"] in skip or "DNP" in c["val"].upper() or re.match(r"(TP|MH|FID|RT)\d", c["ref"])
                or "Tag-Connect" in c["fp"] or c["fp"].startswith(("TestPoint:", "MountingHole:", "Fiducial:"))):
            continue
        out[c["ref"]] = (c["val"], c["fp"], c["sheet"])
    return out


def ref_key(r):
    m = re.match(r"([A-Z#_]+)(\d*)", r)
    return m.group(1), int(m.group(2) or 0)


def norm(s):
    return re.sub(r"[^A-Z0-9]", "", s.upper())

# --------------------------------------------------------------------------- 嘉立创接口

_cache = None


def jlc(keyword, base=False, size=100):
    global _cache
    if _cache is None:
        try:
            _cache = json.load(open(CACHE, encoding="utf-8")) if os.path.isfile(CACHE) else {}
        except (OSError, json.JSONDecodeError):
            # 联网刷新被中断时缓存可能只写了一半；缓存不是锁料证据，可安全重建。
            _cache = {}
    key = f"{keyword}|{base}|{size}"
    hit = _cache.get(key)
    if hit and time.time() - hit["t"] < 6 * 3600:
        return hit["list"]
    body = {"keyword": keyword, "currentPage": 1, "pageSize": size}
    if base:
        body["componentLibraryType"] = "base"
    req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={
        "Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2)
    lst = ((data.get("data") or {}).get("componentPageInfo") or {}).get("list") or []
    _cache[key] = {"t": time.time(), "list": lst}
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(_cache, open(CACHE, "w", encoding="utf-8"))
    time.sleep(0.3)
    return lst


def attrs(item):
    return {a.get("attribute_name_en", ""): a.get("attribute_value_name", "") for a in item.get("attributes") or []}


def real(item):
    return item.get("componentBrandEn") != "JLCPCB Assembly" and item.get("componentCode", "").startswith("C")


def by_code(code):
    for it in jlc(code, size=10):
        if it.get("componentCode") == code:
            return it
    return None


def by_mpn(mpn):
    want = norm(mpn)
    cands = [it for it in jlc(mpn, size=30) if real(it) and norm(it.get("componentModelEn", "")) == want]
    cands.sort(key=lambda it: (it.get("isBuyComponent") == "1", it.get("stockCount") or 0), reverse=True)
    return cands[0] if cands else None


def price_at(item, qty):
    tiers = item.get("componentPrices") or item.get("buyComponentPrices") or []
    best = None
    for t in sorted(tiers, key=lambda t: t["startNumber"]):
        if t["startNumber"] <= qty:
            best = t["productPrice"]
    if best is None and tiers:
        best = min(tiers, key=lambda t: t["startNumber"])["productPrice"]
    return best


def fill_supplier(row, it):
    """把一条接口结果写进锁料表行（库存、价、库分类、费用、生命周期）"""
    req = int(row["required_quantity"])
    moq = max(1, int(it.get("minPurchaseNum") or 1))
    order = max(req, moq, int(row.get("order_quantity") or 0) if row.get("assembly_class") == "consigned" else 0)
    lib = it.get("componentLibraryType")
    pref = bool(it.get("preferredComponentFlag"))
    up = price_at(it, order)
    row.update({
        "supplier_part_number": f"JLCPCB/LCSC {it['componentCode']}",
        "stock_checked_at": NOW, "stock_quantity": str(int(it.get("stockCount") or 0)), "moq": str(moq),
        "order_quantity": str(order), "unit_price": f"{up:.4f}".rstrip("0").rstrip(".") if up is not None else "",
        "currency": "USD", "assembly_class": "basic" if lib == "base" else ("extended-preferred" if pref else "extended"),
        "lifecycle": "active" if it.get("isBuyComponent") == "1" else
                     ("eol" if "no longer manufactured" in (it.get("noBuyReason") or "") else row.get("lifecycle") or "unknown"),
    })
    if not row.get("datasheet_url", "").startswith("http") and it.get("dataManualUrl"):
        row["datasheet_url"] = it["dataManualUrl"]
    if not row.get("evidence_url") and it.get("lcscGoodsUrl"):
        row["evidence_url"] = it["lcscGoodsUrl"]
    costs(row)


def costs(row):
    try:
        order, up = int(row["order_quantity"]), float(row["unit_price"])
    except ValueError:
        return
    consigned = row.get("assembly_class") == "consigned"
    lp = order * up
    ext = 0.0 if consigned or row.get("assembly_class") in ("basic", "extended-preferred") else EXTENDED_FEE
    row["line_parts_cost"] = f"{lp:.4f}".rstrip("0").rstrip(".") or "0"
    row["setup_fee"] = row.get("setup_fee") if row.get("setup_fee") not in (None, "") else "0"
    row["extended_fee"] = f"{ext:g}"
    row["line_total_cost"] = f"{lp + float(row['setup_fee']) + ext:.4f}".rstrip("0").rstrip(".") or "0"

# --------------------------------------------------------------------------- 阻容选料

PKG = re.compile(r"_(0201|0402|0603|0805|1206|1210|2010|2512)_")
SI = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "m": 1e-3, "": 1.0, "k": 1e3, "K": 1e3, "M": 1e6}


def parse_cap(v):
    m = re.match(r"\s*([\d.]+)\s*([pnuµ])F", v)
    if not m:
        return None
    volt = re.search(r"/\s*([\d.]+)\s*V", v)
    diel = re.search(r"\b(C0G|NP0|X7R|X5R|X6S|X7S|X8R)\b", v.upper())
    return float(m.group(1)) * SI[m.group(2)], float(volt.group(1)) if volt else None, diel.group(1) if diel else None


def parse_res(v):
    m = re.match(r"\s*([\d.]+)\s*([kKM]|R|Ω)?\s*(?:Ω)?\s*(?:([\d.]+)\s*%)?\s*$", v)
    if not m:
        return None
    mult = {"k": 1e3, "K": 1e3, "M": 1e6}.get(m.group(2) or "", 1.0)
    return float(m.group(1)) * mult, float(m.group(3)) if m.group(3) else 1.0


def si_value(s, unit):
    m = re.match(r"\s*([\d.]+)\s*([pnuµmkKM]?)\s*" + unit, s.replace("Ω", "Ω"))
    return float(m.group(1)) * SI[m.group(2)] if m else None


def fmt_cap(f):
    for u, k in (("uF", 1e-6), ("nF", 1e-9), ("pF", 1e-12)):
        if f >= k:
            return f"{f / k:g}{u}"
    return f"{f / 1e-12:g}pF"


def fmt_res(r):
    if r == 0:
        return "0Ω"
    for u, k in (("MΩ", 1e6), ("kΩ", 1e3), ("Ω", 1.0), ("mΩ", 1e-3)):
        if r >= k:
            return f"{r / k:g}{u}"
    return f"{r:g}Ω"


def ok_diel(d, f, want):
    d = d.upper().replace("NP0", "C0G")
    if want:
        return d == want.upper().replace("NP0", "C0G") or (want.upper() in ("X5R", "X7R") and d in ("X7R", "X7S", "X6S", "X8R") and want.upper() == "X5R")
    if f < 1e-9:
        return d == "C0G"
    if f < 100e-9:
        return d in ("C0G", "X7R", "X7S", "X8R")
    return d in ("X5R", "X6S", "X7R", "X7S", "X8R")  # passive-cap-policy §1.1：去耦 X7R / X5R


# docs/specs/passive-cap-policy-2026-10-07.md §2 / §4.2 已点名的料号（值, 尺寸）→ MPN
POLICY = {
    ("10uF/50V", "1210"): "GRM32ER71H106KA12L",
    ("22uF/25V", "1210"): "GRM32ER71E226KE15L",
    ("100uF/6.3V", "1210"): "GRM32ER60J107ME20L",
    ("330uF/2.5V", "1210"): "GRM32EC80E337ME05L",
    ("100uF/6.3V", "0805"): "CL21A107MQYNNWE",
    ("47uF/6.3V", "0603"): "GRM188R60J476ME15D",
    ("47uF/10V", "0805"): "GRM21BR61A476ME15L",
    ("10uF/6.3V", "0402"): "GRM155C80J106ME11D",
    ("10uF/10V", "0402"): "CL05A106MP8NUB8",
}
# 钽电容型号按 passive-cap-policy §3；嘉立创现货够用就贴，不够走库存（current_bom.xlsx C1-0053）
TANTALUM = {"220uF/2.5V": "2R5TPE220MLB", "68uF/4V": "4TPB68M", "220uF/6.3V": "T520B227M006ATE025",
            "22uF/25V": "25TQC22MYFD"}
# 原理图值与嘉立创型号写法不同：值 → (C 号, 依据)
ALIAS = {
    "SK6805-1515": ("C2890035", "OPSCO SK6805-EC15 = SK6805 1.5x1.5 mm package"),
}
# 客供件：MPN → (厂家, 持有数量, 出处)
INVENTORY = {
    "6TPE220MI": ("Panasonic", 20, "current_bom.xlsx C1-0053"),
    "4TPB68M": ("Panasonic", 10, "current_bom.xlsx C1-0053"),
    "10TPB220ML": ("Panasonic", 10, "current_bom.xlsx C1-0053"),
    "25TQC22MYFD": ("Panasonic", 10, "current_bom.xlsx C1-0053"),
}


def pick_cap(value, pkg):
    pol = POLICY.get((value.split()[0], pkg))
    if pol:
        it = by_mpn(pol)
        return (it, "passive-cap-policy named part") if it else (None, f"policy part {pol} not on JLC")
    p = parse_cap(value)
    if not p:
        return None, "无法解析容值"
    f, v, d = p
    vmin = v or (50.0 if f < 1e-9 else 25.0)
    kw = f"{fmt_cap(f)} {pkg}"
    for base in (True, False):
        cands = []
        for it in jlc(kw, base=base):
            a = attrs(it)
            if not real(it) or it.get("componentSpecificationEn") != pkg or "Capacitor" not in (it.get("secondSortName") or ""):
                continue
            cf, cv = si_value(a.get("Capacitance", ""), "F"), si_value(a.get("Voltage Rating", ""), "V")
            if cf is None or cv is None or not math.isclose(cf, f, rel_tol=1e-3) or cv < vmin:
                continue
            if not ok_diel(a.get("Temperature Coefficient", ""), f, d) or it.get("isBuyComponent") != "1":
                continue
            cands.append(it)
        if cands:
            cands.sort(key=lambda it: (it.get("stockCount") or 0), reverse=True)
            return cands[0], f"≥ {vmin:g} V, {'C0G' if f < 1e-9 else (d or 'X7R/X5R')}"
    return None, f"嘉立创无 {kw} ≥ {vmin:g} V"


def pick_res(value, pkg):
    p = parse_res(value)
    if not p:
        return None, "无法解析阻值"
    r, tol = p
    kw = f"{fmt_res(r)} {pkg}"
    for base in (True, False):
        cands = []
        for it in jlc(kw, base=base):
            a = attrs(it)
            if not real(it) or it.get("componentSpecificationEn") != pkg or "Resistor" not in (it.get("secondSortName") or ""):
                continue
            rv = si_value(a.get("Resistance", ""), "Ω")
            if rv is None or not math.isclose(rv, r, rel_tol=1e-3, abs_tol=1e-6):
                continue
            t = re.search(r"([\d.]+)%", a.get("Tolerance", ""))
            if r > 0 and (not t or float(t.group(1)) > tol):
                continue
            if it.get("isBuyComponent") != "1":
                continue
            cands.append(it)
        if cands:
            cands.sort(key=lambda it: (it.get("stockCount") or 0), reverse=True)
            return cands[0], f"±{tol:g} %" if r else "jumper"
    return None, f"嘉立创无 {kw} ±{tol:g} %"

# --------------------------------------------------------------------------- 锁料表读写

def load():
    src = open(LOCK, encoding="utf-8-sig", newline="").read()
    rd = csv.DictReader(io.StringIO(src))
    return rd.fieldnames, list(rd)


def save(cols, rows):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=cols, lineterminator="\r\n")
    w.writeheader()
    w.writerows(rows)
    open(LOCK, "w", encoding="utf-8-sig", newline="").write(out.getvalue())


def note(row, text):
    day = NOW[:10]
    if text not in row["notes"]:
        row["notes"] = (row["notes"] + f"; {day} {text}").lstrip("; ")


def cmd_normalize(dry):
    """应用无需联网查询的锁料一致性规则。"""
    cols, rows = load()
    changed = []
    for row in rows:
        lifecycle = (row.get("lifecycle") or "").lower()
        if lifecycle not in ("", "active") and row.get("status") == "PASS":
            row["status"] = "USER_REVIEW"
            note(row, f"{lifecycle.upper()} 生命周期例外不得标 PASS；客供只豁免本批采购")
            changed.append(f"{row['reference']}: lifecycle")
        if row.get("reference") == "J1202":
            row["requested_mpn"] = "50207-00471-001"
            row["mpn"] = "50207-00471-001"
            row["supplier_part_number"] = "ACES-50207-00471-001"
            row["datasheet_url"] = "https://www.acesconn.com/series/50207/3477"
            row["evidence_url"] = "https://www.acesconn.com/series/50207/3477"
            row["status"] = "USER_REVIEW"
            row["notes"] = row["notes"].replace(
                "Orderable suffix not locked.",
                "Orderable suffix locked to 50207-00471-001."
            )
            note(row, "完整订货号已锁；量产前归档官方 2D 并复核固定焊盘")
            changed.append("J1202: exact MPN")
    print("normalize:", ", ".join(changed) if changed else "无变化")
    if not dry:
        save(cols, rows)


def cmd_reconcile(dry):
    """不访问供应商接口，只按已锁行的同值/同封装签名同步位号。"""
    cols, rows = load()
    parts = board_parts()
    owner = {}
    retained = {}
    sig_rows = defaultdict(list)
    for i, row in enumerate(rows):
        refs = [r.strip() for r in row["reference"].split(",") if r.strip()]
        keep = [r for r in refs if r in parts]
        retained[i] = keep
        for ref in keep:
            sig_rows[(parts[ref][0], parts[ref][1])].append(i)
            owner[ref] = i
    unresolved = []
    for ref in sorted(set(parts) - set(owner), key=ref_key):
        cand = sorted(set(sig_rows.get((parts[ref][0], parts[ref][1]), [])))
        if len(cand) != 1:
            unresolved.append(ref)
            continue
        retained[cand[0]].append(ref)
        owner[ref] = cand[0]
    changed = 0
    for i, row in enumerate(rows):
        refs = sorted(set(retained[i]), key=ref_key)
        old = row["reference"]
        new = ",".join(refs)
        if new and new != old:
            row["reference"] = new
            set_qty(row, len(refs))
            note(row, f"offline reconcile refs {old} -> {new}")
            changed += 1
    print(f"reconcile: 更新 {changed} 行；未解析 {len(unresolved)}：{' '.join(unresolved)}")
    if not dry:
        save(cols, rows)


def match_refs(row, parts):
    """按 mpn / value 找本行对应的位号（电感 value 写的是感值，沿用原位号）"""
    m = norm(row["mpn"])
    old = [r.strip() for r in row["reference"].split(",") if r.strip()]
    if old and all(r in parts for r in old) and (old[0].startswith("L") or row.get("_keep")):
        return old
    hit = [r for r, (v, _fp, _s) in parts.items()
           if (nv := norm(v)) and (nv == m or (len(nv) >= 8 and (m.startswith(nv) or nv.startswith(m))))]
    if not hit:
        hit = [r for r, (v, _fp, _s) in parts.items() if len(norm(v)) >= 9 and norm(v)[:9] == m[:9]]
    if not hit and old and all(r in parts for r in old):
        # 阻容按值选料，value ≠ MPN：沿用 add 写入的位号
        return old
    return sorted(hit, key=ref_key)


def set_qty(row, n):
    row["quantity_per_board"] = str(n)
    row["assembly_quantity"] = str(ASSEMBLY_QTY)
    row["required_quantity"] = str(n * ASSEMBLY_QTY)
    if int(row.get("order_quantity") or 0) < n * ASSEMBLY_QTY:
        row["order_quantity"] = str(n * ASSEMBLY_QTY)

# --------------------------------------------------------------------------- 命令

def cmd_refresh(dry):
    cols, rows = load()
    parts = board_parts()
    claimed = {}
    for row in rows:
        refs = match_refs(row, parts)
        if not refs:
            print(f"!! 网表里找不到 {row['mpn']}（{row['reference']}）")
            continue
        new = ",".join(refs)
        if new != row["reference"]:
            note(row, f"ref {row['reference']} -> {new}")
            print(f"位号 {row['mpn']}: {row['reference']} -> {new}")
            row["reference"] = new
        for r in refs:
            if r in claimed:
                print(f"!! {r} 同时属于 {claimed[r]} 与 {row['mpn']}")
            claimed[r] = row["mpn"]
        if str(len(refs)) != row["quantity_per_board"] or row["assembly_quantity"] != str(ASSEMBLY_QTY):
            note(row, f"qty {row['quantity_per_board']} -> {len(refs)}")
            set_qty(row, len(refs))
        fps = sorted({parts[r][1] for r in refs})
        if len(fps) == 1 and row["footprint"] != fps[0]:
            note(row, f"footprint {row['footprint']} -> {fps[0]}")
            row["footprint"] = fps[0]
        code = re.search(r"\bC\d{3,}\b", row["supplier_part_number"])
        if code and row.get("assembly_class") != "consigned":
            it = by_code(code.group(0))
            if it:
                fill_supplier(row, it)
            else:
                print(f"!! 接口查不到 {code.group(0)}（{row['mpn']}）")
        costs(row)
        print(f"{row['mpn'][:24]:24} stock {row['stock_quantity']:>9} order {row['order_quantity']:>5} "
              f"{row['assembly_class']:18} {row['line_total_cost']}")
    missing = sorted(set(parts) - set(claimed), key=ref_key)
    print(f"未入表贴装件 {len(missing)}")
    if not dry:
        save(cols, rows)


def cmd_add(dry):
    cols, rows = load()
    parts = board_parts()
    claimed = {r.strip() for row in rows for r in row["reference"].split(",")}
    groups = defaultdict(list)
    fail = []
    for ref, (v, fp, sheet) in parts.items():
        if ref in claimed:
            continue
        pkg = PKG.search(fp)
        if fp.startswith("Capacitor_Tantalum_SMD:") and v in TANTALUM:
            groups["inv:" + TANTALUM[v]].append((ref, v, fp, sheet, None, "passive-cap-policy §3 inventory tantalum"))
            continue
        if fp.startswith("Capacitor_SMD:") and pkg:
            it, why = pick_cap(v, pkg.group(1))
        elif fp.startswith("Resistor_SMD:") and pkg:
            it, why = pick_res(v, pkg.group(1))
        elif v in ALIAS:
            it, why = by_code(ALIAS[v][0]), ALIAS[v][1]
        else:
            mpn = v.split()[-1] if re.match(r"[\d.]+[pnu]H\s", v) else v
            it, why = by_mpn(mpn), "value = MPN"
        if not it:
            fail.append((ref, v, fp, why))
            continue
        groups[it["componentCode"]].append((ref, v, fp, sheet, it, why))
    new = []
    have = {c.group(0): row for row in rows if (c := re.search(r"\bC\d{3,}\b", row["supplier_part_number"]))}
    for code, members in groups.items():
        members.sort(key=lambda m: ref_key(m[0]))
        if code in have:
            row = have[code]
            refs = sorted([r.strip() for r in row["reference"].split(",")] + [m[0] for m in members], key=ref_key)
            note(row, f"add {', '.join(m[0] for m in members)}")
            row["reference"] = ",".join(refs)
            set_qty(row, len(refs))
            costs(row)
            print(f"= {row['mpn'][:26]:26} +{len(members)} -> x{len(refs)}")
            continue
        it, why = members[0][4], members[0][5]
        refs = [m[0] for m in members]
        fps = sorted({m[2] for m in members})
        vals = sorted({m[1] for m in members})
        sheets = sorted({m[3] for m in members})
        passive = fps[0].startswith(("Capacitor_SMD:", "Capacitor_Tantalum_SMD:", "Resistor_SMD:"))
        if it is None:
            mpn = code[4:]
            jit = by_mpn(mpn)
            if jit and int(jit.get("stockCount") or 0) >= len(refs) * ASSEMBLY_QTY:
                it, why = jit, why.replace("inventory", "JLC stock; inventory as fallback")
        if it is None:
            mfr, held, src = INVENTORY[mpn]
            row = dict.fromkeys(cols, "")
            row.update({
                "reference": ",".join(refs), "function": f"{' / '.join(vals)} polymer tantalum ({', '.join(sheets)})",
                "manufacturer": mfr, "requested_mpn": mpn, "mpn": mpn,
                "supplier_part_number": f"customer stock ({src})", "package": fps[0].split(":")[1],
                "package_verified": "yes", "footprint": fps[0], "pinout_verified": "yes", "cad_status": "verified",
                "model_3d_status": "unverified", "lifecycle": "active", "stock_checked_at": NOW,
                "stock_quantity": str(held), "moq": "1", "unit_price": "0", "currency": "USD",
                "assembly_class": "consigned", "setup_fee": "0", "substitution_approved": "no",
                "design_critical": "no", "approval_required": "no", "status": "PASS",
                "datasheet_url": f"https://industrial.panasonic.com/ww/products/pt/poscap/models/{mpn}",
                "evidence_url": "docs/specs/passive-cap-policy-2026-10-07.md#3",
                "notes": f"{NOW[:10]} {why}; held {held} pcs per {src}; polarity: + = pin 1 (Kemet footprint)",
            })
            set_qty(row, len(refs))
            costs(row)
            new.append(row)
            print(f"+ {mpn:26} consigned          x{len(refs):<3} held {held}")
            continue
        row = dict.fromkeys(cols, "")
        row.update({
            "reference": ",".join(refs),
            "function": (f"{' / '.join(vals)} {it.get('componentSpecificationEn')} "
                         f"({'decoupling / filter / timing' if fps[0].startswith('Capacitor') else 'bias / divider / pull / series'}); "
                         f"pages {', '.join(s.split('_')[0] for s in sheets)}") if passive else
                        f"{vals[0]} ({', '.join(sheets)})",
            "manufacturer": it.get("componentBrandEn", ""), "requested_mpn": it.get("componentModelEn", ""),
            "mpn": it.get("componentModelEn", ""),
            "package": f"{it.get('componentSpecificationEn')}" + (" (EIA)" if passive else ""),
            "package_verified": "yes" if passive else "no", "footprint": fps[0] if len(fps) == 1 else " / ".join(fps),
            "pinout_verified": "yes" if passive else "no", "cad_status": "verified" if passive else "unverified",
            "model_3d_status": "unverified", "approved_alternates": "", "substitution_approved": "no",
            "substitution_approval_evidence": "", "design_critical": "no" if passive else "yes",
            "approval_required": "no" if passive else "yes", "status": "PASS" if passive else "USER_REVIEW",
            "datasheet_url": it.get("dataManualUrl") or "", "evidence_url": it.get("lcscGoodsUrl") or
            f"https://jlcpcb.com/partdetail/{it.get('urlSuffix', '')}",
            "notes": (f"{NOW[:10]} auto-selected by sourcing_lock.py add from schematic value(s) {' / '.join(vals)}: "
                      f"{' '.join(f'{k}={v}' for k, v in attrs(it).items())}; rule {why}; "
                      f"{'JLC basic library' if it.get('componentLibraryType') == 'base' else 'JLC extended library'}"),
        })
        set_qty(row, len(refs))
        fill_supplier(row, it)
        new.append(row)
        print(f"+ {row['mpn'][:26]:26} {row['assembly_class']:18} x{len(refs):<3} {row['supplier_part_number']:22} "
              f"{' / '.join(vals)[:40]}")
    for f in sorted(fail, key=lambda x: ref_key(x[0])):
        print(f"?? {f[0]} {f[1]} {f[2]} — {f[3]}")
    print(f"新增 {len(new)} 行；未能自动选料 {len(fail)} 个")
    if not dry:
        save(cols, rows + new)


def step_bbox(path, _cache={}):
    if path in _cache:
        return _cache[path]
    try:
        txt = open(path, encoding="latin-1").read()
    except OSError:
        _cache[path] = None
        return None
    cp = {m.group(1): tuple(float(c) for c in m.groups()[1:]) for m in re.finditer(
        r"#(\d+)\s*=\s*CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.Ee+]+)\s*,\s*([-\d.Ee+]+)\s*,\s*([-\d.Ee+]+)", txt)}
    # 只取几何顶点：坐标系原点（AXIS2_PLACEMENT）会把外框拉大
    pts = [cp[i] for i in re.findall(r"VERTEX_POINT\s*\(\s*'[^']*'\s*,\s*#(\d+)", txt) if i in cp]
    _cache[path] = pts or list(cp.values()) or None
    return _cache[path]


def rot(p, rx, ry, rz):
    x, y, z = p
    for ang, ax in ((rx, "x"), (ry, "y"), (rz, "z")):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        if ax == "x":
            y, z = y * c - z * s, y * s + z * c
        elif ax == "y":
            x, z = x * c + z * s, -x * s + z * c
        else:
            x, y = x * c - y * s, x * s + y * c
    return x, y, z


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    return inter / (area(a) + area(b) - inter) if inter else 0.0


def cmd_check3d(dry):
    import pcbnew
    b = pcbnew.LoadBoard(fpl.PCB)
    lib_dirs = {"pascal": os.path.join(fpl.KDIR, "lib", "pascal.pretty")}
    kfp = os.environ.get("KICAD10_FOOTPRINT_DIR", r"D:\Program Files\KiCad\10.0\share\kicad\footprints")
    res = {}
    on_pcb = {}
    for f in b.GetFootprints():
        on_pcb.setdefault(f.GetFPIDAsString(), f)
    # PCB 未从原理图更新时，锁料表里的新封装也要查（直接用库封装）
    _cols, _rows = load()
    wanted = list(on_pcb) + sorted({x.strip() for r in _rows for x in r["footprint"].split(" / ")} - set(on_pcb))
    for fpid in wanted:
        if fpid in res or ":" not in fpid or re.search(r"(TestPoint|MountingHole|Fiducial):|Tag-Connect|TestPoint_Pad", fpid):
            continue
        lib, name = fpid.split(":", 1)
        d = lib_dirs.get(lib, os.path.join(kfp, lib + ".pretty"))
        try:
            lf = pcbnew.FootprintLoad(d, name)
        except Exception:
            lf = None
        if lf is None:
            res[fpid] = ("unverified", "library footprint not found")
            continue
        fab = None
        for it in lf.GraphicalItems():
            if it.GetLayer() == pcbnew.F_Fab and it.GetClass() != "PCB_TEXT":
                bb = it.GetBoundingBox()
                r = [pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())]
                fab = r if fab is None else [min(fab[0], r[0]), min(fab[1], r[1]), max(fab[2], r[2]), max(fab[3], r[3])]
        if fab is None:
            bb = lf.GetCourtyard(pcbnew.F_CrtYd).BBox() if hasattr(lf, "GetCourtyard") else None
            fab = [pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())] if bb else None
        models = list((on_pcb.get(fpid) or lf).Models())
        if not models:
            res[fpid] = ("missing", "no model")
            continue
        m = models[0]
        p = m.m_Filename.replace("${KICAD10_3DMODEL_DIR}", KICAD_3D).replace("${KICAD9_3DMODEL_DIR}", KICAD_3D)
        p = p.replace("${KIPRJMOD}", fpl.PRJ)
        if not os.path.exists(p) and fpid in SUBST:
            p = os.path.join(KICAD_3D, SUBST[fpid])
        pts = step_bbox(p)
        if not pts:
            res[fpid] = ("missing", f"model file unreadable {m.m_Filename}")
            continue
        # KiCad 3D 变换：先 X 后 Y 后 Z，角度取负；偏移在 Y 向上的模型坐标系里
        q = [rot(pt, -m.m_Rotation.x, -m.m_Rotation.y, -m.m_Rotation.z) for pt in pts]
        xs = [a[0] + m.m_Offset.x for a in q]
        ys = [-(a[1] + m.m_Offset.y) for a in q]
        mb = [min(xs), min(ys), max(xs), max(ys)]
        score = iou(mb, fab) if fab else 0.0
        h = max(a[2] + m.m_Offset.z for a in q)
        txt = (f"model {os.path.basename(p)} XY {mb[2] - mb[0]:.2f}x{mb[3] - mb[1]:.2f} H {h:.2f} vs F.Fab "
               f"{fab[2] - fab[0]:.2f}x{fab[3] - fab[1]:.2f}, IoU {score:.2f}" if fab else "no F.Fab")
        ok = score >= 0.6
        if not ok and fab:
            # 带引脚的模型外框大于 F.Fab 本体：本体在模型内、模型在 courtyard 内也算对
            cy = None
            for it in lf.GraphicalItems():
                if it.GetLayer() == pcbnew.F_CrtYd:
                    bb = it.GetBoundingBox()
                    r = [pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())]
                    cy = r if cy is None else [min(cy[0], r[0]), min(cy[1], r[1]), max(cy[2], r[2]), max(cy[3], r[3])]
            cy = cy or fab
            t = 0.15
            ok = (all(mb[i] <= fab[i] + t for i in (0, 1)) and all(mb[i] >= fab[i] - t for i in (2, 3)) and
                  all(mb[i] >= cy[i] - t for i in (0, 1)) and all(mb[i] <= cy[i] + t for i in (2, 3)))
            if ok:
                txt += " (leads outside body, within courtyard)"
            elif iou(mb, cy) >= 0.75:
                # F.Fab 画了插入模块 / 卡的外形，比本体大
                ok = True
                txt += f" (F.Fab includes mated module; IoU vs courtyard {iou(mb, cy):.2f})"
            else:
                txt += f"; model box {[round(v, 2) for v in mb]} courtyard {[round(v, 2) for v in cy]}"
        res[fpid] = ("verified" if ok else "unverified", txt)
    for fpid, (st, txt) in sorted(res.items()):
        if st != "verified":
            print(f"{st:10} {fpid}: {txt}")
    print(f"封装 {len(res)} 种：verified {sum(1 for s, _ in res.values() if s == 'verified')}")
    cols, rows = load()
    for row in rows:
        fps = [x.strip() for x in row["footprint"].split(" / ")]
        st = [res.get(fp) for fp in fps]
        if all(s and s[0] == "verified" for s in st):
            row["model_3d_status"] = "verified"
            note(row, "3D check: " + "; ".join(s[1] for s in st))
        elif any(s for s in st):
            row["model_3d_status"] = "unverified" if all(s for s in st) and all(s[0] != "missing" for s in st) else "missing"
            note(row, "3D check: " + "; ".join(s[1] for s in st if s))
    if not dry:
        save(cols, rows)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    dry = "--dry-run" in sys.argv
    {"refresh": cmd_refresh, "add": cmd_add, "check3d": cmd_check3d,
     "normalize": cmd_normalize, "reconcile": cmd_reconcile}.get(cmd, lambda _d: print(__doc__))(dry)
