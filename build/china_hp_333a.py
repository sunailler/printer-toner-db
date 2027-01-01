#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普 333A / 333X 粉盒补回原厂 1333A / 1333X 写法。

原目录里这两支粉盒叫 W1333A / W1333X，前面 china_hp_57a.py 把国内叫法
改成 333A / 333X，但把 W 码整条丢掉了。结果用户按老习惯搜「1333A」搜不到，
还会被爱普生 C13T03V34A 这类编码的模糊命中顶上来。

这里改成「粉盒 黑 333A/1333A」「粉盒 黑 333X/1333X」：两种写法都能搜到，
整词命中过滤也会把无关的模糊结果压下去（搜 1333A 只出惠普这一支）。

幂等：已经带 1333A / 1333X 的直接跳过，重复跑不会叠加。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

BRAND = "惠普"
ALIAS = [("333A", "1333A"), ("333X", "1333X")]


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    changed = 0
    for g in d["groups"]:
        brand, name = g[0], g[1]
        if brand != BRAND:
            continue
        for short, old in ALIAS:
            # 已经是「333A/1333A」这种写法的跳过
            if old in name:
                continue
            if name.endswith(" " + short):
                g[1] = name + "/" + old
                changed += 1
                break

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)

    print("333A/333X alias: %d renamed, groups=%d" % (changed, len(d["groups"])))


if __name__ == "__main__":
    main()
