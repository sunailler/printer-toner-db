#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普 M404 / M428 / M304 系列粉盒按区域合并成两条。

同一台 M404dn（M404n/dw、MFP M428dw/fdn/fdw、M304）在不同区域配的是
不同粉盒，HP 官方规格页写得很清楚：
  北美／拉美 58A/58X  CF258A/CF258X
  欧洲／中东／非洲 59A/59X  CF259A/CF259X
  亚太（官方注明不含中国大陆与印度）76A/76X  CF276A/CF276X

原目录把这三套拆成 6 条，还各留了一份没写国内叫法的重复行（CF258A、
CF258X、276A 等），结果搜 M404dn 同时冒出一堆互不相同的型号，看不出
到底该买哪支。这里合并成两条：一条标准容量、一条大容量，名字里把三个
区域版本都列出来，搜任一编码（58A/59A/76A/CF258A/CF259A/CF276A）都能命中。

幂等：合并行已存在就不再重复插入。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

BRAND = "惠普"
MODELS = "M304;M404n;M404dn;M404dw;MFP M428dw;MFP M428fdn;MFP M428fdw"

STD_NAME = "粉盒 黑 58A/59A/76A(CF258A/CF259A/CF276A)"
HIGH_NAME = "粉盒 黑 58X/59X/76X(CF258X/CF259X/CF276X)"

# 原目录里这一系列的所有写法（含重复行），一律清掉后重写
OLD = {
    "粉盒 黑 276A", "粉盒 黑 CF258A", "粉盒 黑 CF258A(58A)",
    "粉盒 黑 CF258X", "粉盒 黑 CF258X(58X)",
    "粉盒 黑 CF259A", "粉盒 黑 CF259A(59A)",
    "粉盒 黑 CF259X", "粉盒 黑 CF259X(59X)",
    "粉盒 黑 CF276A", "粉盒 黑 CF276A(76A)",
    "粉盒 黑 CF276X", "粉盒 黑 CF276X(76X)",
}


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    groups = d["groups"]
    have = {(g[0], g[1]) for g in groups}
    kept, dropped = [], 0
    for g in groups:
        brand, name, mstr = g[0], g[1], g[2]
        if brand == BRAND and name in OLD and "M404dn" in mstr:
            dropped += 1
            continue
        kept.append(g)

    added = 0
    for name, models in ((STD_NAME, MODELS), (HIGH_NAME, MODELS)):
        if (BRAND, name) in have:
            continue
        kept.append([BRAND, name, models])
        added += 1

    d["groups"] = kept
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)

    print("M404 region merge: -%d old, +%d new, groups=%d" % (dropped, added, len(kept)))


if __name__ == "__main__":
    main()
