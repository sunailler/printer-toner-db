#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普 57A 成像鼓（CF257A）归一 + 333A/333X 叫法修正。

1) 「57A」「CF257A Drum Unit」这类零散行合并成一条「成像鼓 黑 57A/CF257A」，
   把散落各行的机型并到一起（HP 中国官方口径：M436/437/439/42523/42525 系列 + M433a）。
2) 把出口目录里的 1333A / 1333X 改成国内货架叫法 333A / 333X，并合并同名行。
"""
import json
import os
import re

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

DRUM_NAME = "成像鼓 黑 57A/CF257A"

RENAMES = [
    (re.compile(r"(^|\s)(W?1333A)(\s|$)", re.I), "333A"),
    (re.compile(r"(^|\s)(W?1333X)(\s|$)", re.I), "333X"),
]
RE_DRUM = re.compile(r"57A|CF257A", re.I)

def norm_hp(m):
    m = m.strip()
    m = re.sub(r"^(HP\s+)?LaserJet\s+(Pro\s+|MFP\s+)?", "", m, flags=re.I)
    m = re.sub(r"^LaserJet\s+", "", m, flags=re.I)
    if m.startswith("MFP ") and re.match(r"M438", m[4:]):
        m = "M" + m[4:]
    return m.strip()

def main():
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    groups = data["groups"]

    # 1) 57A 成像鼓全部并成一条
    merged = {}
    keep = []
    for g in groups:
        if g["brand"] == "惠普" and RE_DRUM.search(g["consumable"]):
            key = (g["brand"], DRUM_NAME)
            merged.setdefault(key, []).extend(g["models"])
        else:
            keep.append(g)
    for (b, c), models in merged.items():
        seen, uniq = set(), []
        for m in models:
            m = norm_hp(m)
            if m and m not in seen:
                seen.add(m)
                uniq.append(m)
        uniq.sort()
        keep.append({"brand": b, "consumable": c, "models": uniq})
    groups = keep

    # 2) 333A / 333X 叫法修正
    out = []
    for g in groups:
        c = g["consumable"]
        for pat, rep in RENAMES:
            c = pat.sub(lambda m: m.group(1) + rep + m.group(3), c)
        out.append({"brand": g["brand"], "consumable": c, "models": g["models"]})

    # 3) 同名行合并
    agg = {}
    order = []
    for g in out:
        key = (g["brand"], g["consumable"])
        if key not in agg:
            agg[key] = []
            order.append(key)
        for m in g["models"]:
            if m not in agg[key]:
                agg[key].append(m)
    data["groups"] = [{"brand": b, "consumable": c, "models": agg[(b, c)]} for b, c in order]

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print("57a ok ->", DRUM_NAME)

if __name__ == "__main__":
    main()
