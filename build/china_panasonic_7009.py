#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""松下 KX-FP7009CN / KX-FP7006CN 普通纸传真机补色带（印字薄膜）。

这两台是国内卖得最多的松下热转印 A4 普通纸传真机，用的是 70 米印字薄膜：
  原装 KX-FA300E（70m，中国市场常见）、兼容口径 KX-FA93／KX-FA57E（同为 70m 薄膜）。
原库的 KX-FA300E、KX-FA57 两条都只挂到 FP706CN／FP709CN，没有 7009／7006，
搜「7009」是空的。

注意：这个脚本必须排在 china_name.py（统一分类名）之后，按型号片段匹配，
不依赖「碳带 」前缀，避免管道里名字还没统一时匹配不到。
幂等：机型已存在就跳过。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
BRAND = "松下"
KEYS = ["KX-FA300E", "KX-FA57"]          # 70m 印字薄膜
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
    for key in KEYS:
        for g in G:
            if g[0] != BRAND or key not in g[1]:
                continue
            cur = [m for m in g[2].split(";") if m]
            for m in MODELS:
                if m not in cur:
                    cur.append(m)
                    added += 1
            g[2] = ";".join(cur)

    save(d)
    print("panasonic 7009: added=%d groups=%d" % (added, len(G)))
    for key in KEYS:
        for g in G:
            if g[0] == BRAND and key in g[1]:
                print("  %s | %s" % (g[1], g[2]))


if __name__ == "__main__":
    main()
