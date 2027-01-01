#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普 Color Laser 150／178／179 系列补 132A 成像鼓（W1132A）。

官方口径（中国惠普商城 132A 页面 + 150／179 系列规格书）：
  HP 132A 原装激光成像鼓 W1132A，一个鼓通用于整机四色；
  黑约 16,000 页、三色各约 8,000 页；
  适用 HP Laser 150 系列（150a／150w／150nw）、HP Color Laser MFP 178 系列、179 系列。

这几台机的粉盒是 118A 四色（W2080A 黑 / W2081A 青 / W2082A 黄 / W2083A 品红），
原库里只有四色粉盒、没有鼓，搜 150a 只出粉盒，用户要额外再找鼓的型号。

幂等：已有同义条目就改名并并机型，没有才新增。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
BRAND = "惠普"
NEW = "成像鼓 132A/W1132A"

# 官方写「150 系列 / MFP 178 系列 / 179 系列」，这里按库里粉盒的机型写法补全
BASE = ["Color Laser 150a", "Color Laser 150w", "Color Laser 150nw",
        "Color Laser MFP 178nw", "Color Laser MFP 178fnw",
        "Color Laser MFP 179fnw"]


def load():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(d):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def msplit(s):
    return [x for x in s.split(";") if x]


def mjoin(lst):
    seen, out = set(), []
    for x in lst:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return ";".join(out)


def find(groups, name):
    for g in groups:
        if g[0] == BRAND and g[1] == name:
            return g
    return None


def rename(groups, old, new):
    g = find(groups, old)
    if g is None:
        return False
    t = find(groups, new)
    if t is not None:
        t[2] = mjoin(msplit(t[2]) + msplit(g[2]))
        groups.remove(g)
    else:
        g[1] = new
    return True


def main():
    d = load()
    G = d["groups"]

    # 源目录里这支鼓如果以别的分类/写法存在，统一到「成像鼓 132A/W1132A」
    for old in ("成像鼓 黑 W1132A", "成像鼓 黑 132A", "鼓 黑 W1132A",
                "粉盒 黑 W1132A(132A)", "硒鼓 黑 W1132A", "硒鼓 黑 132A"):
        rename(G, old, NEW)

    if find(G, NEW) is None:
        G.append([BRAND, NEW, ""])

    # 178 系列在库里写的是短名 178nw，补成全名（搜 178nw 仍是子串命中）
    for g in G:
        if g[0] != BRAND:
            continue
        ms = msplit(g[2])
        if "178nw" in ms:
            g[2] = mjoin(["Color Laser MFP 178nw" if x == "178nw" else x for x in ms])

    # 机型 = 118A 四色粉盒挂的机型（官方系列口径）＋ 显式补的系列型号
    CARTS = ("粉盒 黑 118A", "粉盒 青 118A", "粉盒 黄 118A", "粉盒 品红 118A")
    acc = BASE[:]
    for c in CARTS:
        g = find(G, c)
        if g is not None:
            acc += msplit(g[2])
    # 178fnw 原库只挂在别处，四色粉盒里没有；补进去，搜它才能同时看到粉盒和鼓
    for c in CARTS:
        g = find(G, c)
        if g is not None and "Color Laser MFP 178fnw" not in msplit(g[2]):
            g[2] = mjoin(msplit(g[2]) + ["Color Laser MFP 178fnw"])
    find(G, NEW)[2] = mjoin(acc)

    save(d)
    g = find(G, NEW)
    print("hp 132a drum: models=%d groups=%d" % (len(msplit(g[2])), len(G)))
    print("  " + ";".join(msplit(g[2])))


if __name__ == "__main__":
    main()
