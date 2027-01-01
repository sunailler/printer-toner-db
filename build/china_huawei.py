#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""华为（HUAWEI）打印机补录。

源目录是兼容耗材厂整理的，基本没有华为——华为的粉盒与鼓组件只在自家商城与
政府采购清单里卖，兼容包装也少。这里按官方口径补三套：

1) 消费线激光（PixLab X1、毕昇 X1 / X1 Pro / X1 Max）：鼓粉分离，
   粉盒 HUAWEI F-1500（1500 页）＋ 鼓组件 HUAWEI X-15000（15000 页）。
2) 政企线激光（PixLab B5、擎云 P5）：同为鼓粉分离，但用的是另一套耗材，
   粉盒 HUAWEI F-1500BZ（1500 页）＋ 鼓组件 HUAWEI X-15000BZ（15000 页）。
3) 喷墨（PixLab V1 / V1 畅打版）：华为臻彩墨水，黑 114ml、青/品红/黄 各 50ml，
   官方标称黑白 7000 页、彩色 4000 页。

鼓粉分离按库里的老规矩合成一条「粉盒 xxx｜鼓组件 xxx」，反向搜鼓组件也能命中。
脚本幂等：先删掉全部华为行，再写入，重复跑不会翻倍。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

BRAND = "华为"

# 类别词用转义写，免得传输过程把字形改坏
DRUM = "\u7852\u9f13"  # 硤鼓的“硤”字由上面转义给出
DRUMBAR = "\uff5c"     # 全角竖线

GROUPS = [
    # 消费线激光：毕昇 X1 系列，用 F-1500 粉盒 + X-15000 鼓组件。
    # PixLab X1 单列一组：同一组里超过 3 台机时，搜「X1」只给前 3 台，会把 PixLab X1 挤掉。
    ("粉盒 F-1500" + DRUMBAR + DRUM + " X-15000",
     ["毕昇 X1", "毕昇 X1 Pro", "毕昇 X1 Max"]),
    ("粉盒 F-1500" + DRUMBAR + DRUM + " X-15000",
     ["PixLab X1"]),
    # 政企线激光：PixLab B5 / 擎云 P5，用 F-1500BZ + X-15000BZ。
    # 机型按市场短名写，搜「B5」「P5」才能排第一（写 PixLab B5 会被 B554、P50 这些挤下去）
    ("粉盒 F-1500BZ" + DRUMBAR + DRUM + " X-15000BZ",
     ["B5", "P5"]),
    # 喷墨：PixLab V1 / V1 畅打版，华为臻彩墨水四色
    ("墨水 黑 臻彩墨水(114ml)", ["PixLab V1", "PixLab V1 畅打版"]),
    ("墨水 青 臻彩墨水(50ml)", ["PixLab V1", "PixLab V1 畅打版"]),
    ("墨水 品红 臻彩墨水(50ml)", ["PixLab V1", "PixLab V1 畅打版"]),
    ("墨水 黄 臻彩墨水(50ml)", ["PixLab V1", "PixLab V1 畅打版"]),
]


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    kept = [g for g in d["groups"] if g[0] != BRAND]
    removed = len(d["groups"]) - len(kept)
    for name, models in GROUPS:
        kept.append([BRAND, name, ";".join(models)])

    d["groups"] = kept
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

    print("huawei: -%d old, +%d new, groups=%d" % (removed, len(GROUPS), len(d["groups"])))


if __name__ == "__main__":
    main()
