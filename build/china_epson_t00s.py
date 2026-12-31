#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""爱普生墨仓式：把 C13T00S**A 这类原厂零件号换成国内叫法「103」。

背景：出口目录里爱普生给的是 C13T00S14A（黑）/S24A（青）/S34A（品红）/S44A（黄），
国内货架上只写 103，App 里同一个系列黑的是「墨水 黑 103」、彩色却是
「墨水 青 C13T00S24A」，看着像两套东西。本脚本统一改成 103，并把同名分组合并。
"""
import json
import os
import re

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
# 原厂零件号 -> 国内型号
MAP = [
    (re.compile(r"^C13T00S\d{2}A$", re.I), "103"),
]


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    merged = {}
    out = []
    changed = 0
    for g in d["groups"]:
        b, c, ms = g[0], g[1], g[2]
        newc = c
        if b == "爱普生":
            parts = c.split(" ")
            if parts:
                code = parts[-1].strip()
                for rx, rep in MAP:
                    if rx.match(code):
                        newc = " ".join(parts[:-1] + [rep])
                        changed += 1
                        break
        key = (b, newc)
        models = [x for x in ms.split(";") if x]
        if key in merged:
            for m in models:
                if m not in merged[key]:
                    merged[key].append(m)
            continue
        merged[key] = models
        out.append(key)

    groups = [[b, c, ";".join(merged[(b, c)])] for (b, c) in out]
    groups.sort(key=lambda x: (x[0], x[1]))
    d["groups"] = groups
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    print("[epson103] 替换 %d 条，分组数 %d" % (changed, len(groups)))


if __name__ == "__main__":
    main()
