#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""爱普生六色照片机墨水归一。

L801 / L805 / L810 / L850 / L1800 / EcoTank L800 是**六色**照片机：
T6731 黑、T6732 青、T6733 品红、T6734 黄、T6735 浅青、T6736 浅品红。
原目录把这些墨水拆得乱七八糟：
  - T6731 / T6731BK、T6732 / T6732C …… 同一支墨水出两条，型号后缀只是市场写法；
  - T6735 / T6736 只剩裸代码，没有颜色前缀，看条目根本不知道是浅青/浅品红。
本脚本把它们合并成 6 条带颜色的记录（浅青/浅品红单独标出来，不会被当成四色机）。

另外 EP-805A / 805AR / 805AW / 905A / 806A 系列（70L 墨盒）也是六色，
ICLC70L / ICLM70L 原来光秃秃没颜色，这里补成「浅青 / 浅品红」。
"""
import json
import os
import re

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

BRAND = "爱普生"

# T673x 六色（顺序：黑、青、品红、黄、浅青、浅品红）
SIX_ORDER = [
    ("墨水 黑 T6731", "T6731"),
    ("墨水 青 T6732", "T6732"),
    ("墨水 品红 T6733", "T6733"),
    ("墨水 黄 T6734", "T6734"),
    ("墨水 浅青 T6735", "T6735"),
    ("墨水 浅品红 T6736", "T6736"),
]
T673_RE = re.compile(r"^墨水\s*(?:黑|青|品红|黄|浅青|浅品红)?\s*(T673[1-6])(?:BK|C|M|Y|LC|LM)?$", re.I)

# 70L 墨盒补颜色（六色机：BK/C/M/Y + LC/LM）
RENAME = {
    "墨盒 ICLC70L": "墨盒 浅青 ICLC70L",
    "墨盒 ICLM70L": "墨盒 浅品红 ICLM70L",
}


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    before = len(d["groups"])
    kept, models, old_rows = [], [], []

    for g in d["groups"]:
        brand, name, mstr = g
        if brand == BRAND:
            mm = T673_RE.match(name.strip())
            if mm:
                old_rows.append(name)
                for m in mstr.split(";"):
                    if m and m not in models:
                        models.append(m)
                continue
            if name in RENAME:
                g = [brand, RENAME[name], mstr]
        kept.append(g)

    if not models:
        print("[epson6c] 未找到 T673x 记录，跳过")
        return

    # 机型按固定顺序排，剩下的保持原顺序
    prefer = ["L801", "L805", "L810", "L850", "L1800", "EcoTank L800"]
    ordered = [m for m in prefer if m in models] + [m for m in models if m not in prefer]
    mstr = ";".join(ordered)

    for name, _code in SIX_ORDER:
        kept.append([BRAND, name, mstr])

    kept.sort(key=lambda x: (x[0], x[1]))
    d["groups"] = kept

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

    print("[epson6c] T673x 原 %d 条 -> %d 条（六色）；机型 %s；分组 %d -> %d"
          % (len(old_rows), len(SIX_ORDER), mstr, before, len(kept)))


if __name__ == "__main__":
    main()
