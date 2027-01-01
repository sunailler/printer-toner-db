#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""松下 KX-FP7009CN / KX-FP7006CN 普通纸传真机补色带（印字薄膜）。

这两台是国内卖得最多的松下热转印 A4 普通纸传真机，用的是 70 米印字薄膜：
  原装 KX-FA300E（70m，中国市场常见）、兼容口径 KX-FA93／KX-FA57E（同为 70m 薄膜）。
原库的 KX-FA300E、KX-FA57 两条都只挂到 FP706CN／FP709CN，没有 7009／7006，
搜「7009」是空的。这里把两台机挂到这两条上（与 706／709 的挂法保持一致）。

幂等：机型已存在就跳过。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
BRAND = "松下"
RIBBONS = ["碳带 KX-FA300E", "碳带 KX-FA57"]
MODELS = ["KX-FP7009CN", "KX-FP7006CN"]


def load():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(d):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def main():
    d = load()
    G = d["groups"]
    added = 0
    for name in RIBBONS:
        g = None
        for x in G:
            if x[0] == BRAND and x[1] == name:
                g = x
                break
        if g is None:
            continue
        cur = [m for m in g[2].split(";") if m]
        for m in MODELS:
            if m not in cur:
                cur.append(m)
                added += 1
        g[2] = ";".join(cur)

    save(d)
    print("panasonic 7009: added=%d groups=%d" % (added, len(G)))
    for name in RIBBONS:
        for x in G:
            if x[0] == BRAND and x[1] == name:
                print("  %s | %s" % (x[1], x[2]))


if __name__ == "__main__":
    main()
