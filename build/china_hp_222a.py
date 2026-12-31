#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普 218A / 219A / 222A 彩色粉盒改用国内叫法。

这批彩色粉盒原目录只写原厂 W 码（W2180A…W2223X），国内货架上印的是
「218A / 219A / 222A」，用户拿 W 码搜不到、看不懂。这里统一改成
「粉盒 黑 W2220A(222A)」这种写法：W 码与国内码都能搜到。

顺带删掉源目录里那条占位行「218/219/222」（只写系列号、没有具体型号，
搜索 3388 时会冒出一条 "218/219/222 厂商零件号"，没有采购价值）。
"""
import json
import os
import re

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

BRAND = "惠普"
JUNK = "218/219/222"


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    before = len(d["groups"])
    out, renamed, dropped = [], 0, 0

    for g in d["groups"]:
        brand, name, mstr = g
        if brand == BRAND:
            if name.strip() == JUNK:
                dropped += 1
                continue
            m = re.match(r"^(粉盒|墨盒)\s*(黑|青|黄|品红)\s+W(21[89]|222)([0-3])([AX])$", name.strip())
            if m:
                kind, color, series, num, size = m.groups()
                name = "%s %s W%s%s%s(%s%s)" % (kind, color, series, num, size, series, size)
                renamed += 1
                g = [brand, name, mstr]
        out.append(g)

    out.sort(key=lambda x: (x[0], x[1]))
    d["groups"] = out

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

    print("[hp222a] 改名 %d 条（218A/219A/222A 补国内叫法）；删除占位行 %d 条；分组 %d -> %d"
          % (renamed, dropped, before, len(out)))


if __name__ == "__main__":
    main()
