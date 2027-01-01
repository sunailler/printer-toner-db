#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""理光 DD 2433 系列速印机（DD 2433 / DD 2433C）耗材纠正。

理光中国官网 DD 2433C 页面「耗材」一栏写明：
  版纸：DX 2430MC 型 B4 版纸，50m/卷，>100 版/卷
  油墨：DX 3442C 黑油墨，500ml/瓶

原库把这两条写成了：
  「DX2430 版纸」→ 机型 DD2433;DX2430;DX2432;DX2430C;DX2432C   ← 把耗材编号当成了机型
  「DX2432」     → 同上（DX2432 并非本机型的油墨，本机用 DX 3442C）
本脚本改为：
  版纸 DX2430MC / DX2430C  → DD2433;DD2433C
  油墨 DX3442C             → DD2433;DD2433C
并把 DX2430 / DX2430C / DX2432 / DX2432C 这些耗材编号从所有「理光」组的机型列表里剔除
（注意：理光 DX 开头的型号里也有整机，如 DX4443/DX4445，所以只精确剔除这四个编号）。

幂等：重跑不会重复加机型；已改名的组按关键字回退识别。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
BRAND = "理光"
MODELS = ["DD2433", "DD2433C"]
NOT_MODELS = {"DX2430", "DX2430C", "DX2432", "DX2432C"}
PAPER = ("版纸", "版纸 DX2430MC / DX2430C")
INK = ("油墨", "油墨 DX3442C")


def load():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(d):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def main():
    d = load()
    G = d["groups"]

    # 1) 全库剔除被当成机型的耗材编号
    dropped = 0
    for g in G:
        if g[0] != BRAND:
            continue
        cur = [m for m in str(g[2]).split(";") if m]
        keep = [m for m in cur if m.strip() not in NOT_MODELS]
        dropped += len(cur) - len(keep)
        g[2] = ";".join(keep)

    # 2) 删掉那条错的「DX2432」组，其余并进油墨组
    G[:] = [g for g in G if not (g[0] == BRAND and g[1].strip() == "DX2432")]

    # 3) 版纸组：改名为带官方编号，并补 DD2433C
    paper = [g for g in G if g[0] == BRAND and "版纸" in g[1] and "243" in g[1]]
    if paper:
        g = paper[0]
        g[1] = PAPER[1]
        cur = [m for m in str(g[2]).split(";") if m]
        for m in MODELS:
            if m not in cur:
                cur.append(m)
        g[2] = ";".join(cur)
    else:
        G.append([BRAND, PAPER[1], ";".join(MODELS)])

    # 4) 油墨组：官方是 DX3442C，原库缺这条，新建（若已有同族则并机型）
    ink = [g for g in G if g[0] == BRAND and "油墨" in g[1] and ("3442" in g[1] or "2432" in g[1])]
    if ink:
        g = ink[0]
        g[1] = INK[1]
        cur = [m for m in str(g[2]).split(";") if m]
        for m in MODELS:
            if m not in cur:
                cur.append(m)
        g[2] = ";".join(cur)
    else:
        G.append([BRAND, INK[1], ";".join(MODELS)])

    save(d)
    print("ricoh dd2433: dropped_model_codes=%d groups=%d" % (dropped, len(G)))
    for g in G:
        if g[0] == BRAND and ("2433" in g[2] or "243" in g[1] or "3442" in g[1]):
            print("  %s | %s" % (g[1], g[2]))


if __name__ == "__main__":
    main()
