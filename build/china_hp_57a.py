#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普 57A 成像鼓（CF257A）归一 + 333A/333X 叫法修正。

1) 「57A」「CF257A Drum Unit」这类零散行合并成一条「成像鼓 黑 57A」，
   把散落各行的机型并到一起（HP 中国官方口径：M436/437/439/42523/42525 系列 + M433a）。
2) 把出口目录里的 1333A / 1333X 改成国内货架叫法 333A / 333X，并合并同名行。
"""
import json
import os
import re

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

DRUM_NAME = "成像鼓 黑 57A/CF257A"
DRUM_PAT = re.compile(r"(^|\s)(57A|CF257A)", re.I)
RENAME = [
    (re.compile(r"(^|\s)(W?1333A)(\s|$)", re.I), "333A"),
    (re.compile(r"(^|\s)(W?1333X)(\s|$)", re.I), "333X"),
]


def _key(name):
    parts = name.split(" ")
    return (parts[0] if parts else "", parts[-1] if parts else "")


def norm_hp(m):
    """「MFP 438n」这种出口目录写法归一成「M438n」。"""
    mm = re.match(r"^MFP (\d{3}\w*)$", m)
    return "M" + mm.group(1) if mm else m


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    before = len(d["groups"])
    merged = {}
    order = []
    drum_hit = 0
    ren_hit = 0

    for g in d["groups"]:
        b, c, ms = g[0], g[1], g[2]
        models = [x for x in ms.split(";") if x]

        if b == "惠普" and DRUM_PAT.search(c):
            key = (b, DRUM_NAME)
            drum_hit += 1
        else:
            name = c
            if b == "惠普":
                for rx, rep in RENAME:
                    if rx.search(name):
                        name = rx.sub(lambda m: (m.group(1) or "") + rep + (m.group(3) or ""), name)
                        ren_hit += 1
                        break
            key = (b, name)

        if b == "惠普" and DRUM_PAT.search(c):
            models = [norm_hp(m) for m in models]

        if key in merged:
            for m in models:
                if m not in merged[key]:
                    merged[key].append(m)
        else:
            merged[key] = models
            order.append(key)

    groups = [[b, c, ";".join(merged[(b, c)])] for (b, c) in order]
    groups.sort(key=lambda x: (x[0], x[1]))
    d["groups"] = groups

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

    print("[hp57a] 57A 行合并 %d 条，333 改名 %d 处，分组 %d -> %d"
          % (drum_hit, ren_hit, before, len(groups)))


if __name__ == "__main__":
    main()
