#!/usr/bin/env python3
"""把 Pascal 覆盖层拷进 firmware/no-OS/projects/adrv9009（no-OS 是上游子模块，不直接提交改动）。

用法:
    python firmware/no-OS-pascal/apply_overlay.py            # 覆盖
    python firmware/no-OS-pascal/apply_overlay.py --check    # 只列差异
    python firmware/no-OS-pascal/apply_overlay.py --revert   # 还原子模块
"""
import argparse
import filecmp
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOOS = HERE.parent / "no-OS"
PROJ = NOOS / "projects" / "adrv9009"

FILES = [
    "CMakeLists.txt",
    "pascal.conf",
    "src/app/app_clocking.c",
    "src/app/app_clocking.h",
    "src/app/app_transceiver.c",
    "src/app/pascal_ad9545.c",
    "src/app/pascal_ad9545.h",
    "src/devices/adi_hal/parameters.h",
]
# 上游没有、由覆盖层新增的文件；--revert 时删除
ADDED = ["pascal.conf", "src/app/pascal_ad9545.c", "src/app/pascal_ad9545.h"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--revert", action="store_true")
    a = ap.parse_args()

    if not PROJ.is_dir():
        print(f"找不到 {PROJ}，先 git submodule update --init firmware/no-OS")
        return 1

    if a.revert:
        subprocess.run(["git", "-C", str(NOOS), "checkout", "--", "projects/adrv9009"], check=True)
        for f in ADDED:
            (PROJ / f).unlink(missing_ok=True)
        print("已还原 projects/adrv9009")
        return 0

    for f in FILES:
        src, dst = HERE / f, PROJ / f
        same = dst.exists() and filecmp.cmp(src, dst, shallow=False)
        if a.check:
            print(("=" if same else "≠"), f)
            continue
        if not same:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print("覆盖", f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
