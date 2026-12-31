#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""格之格（G&G）自有打印机补录。

来源：珠海格之格官网设备中心各机型「耗材」页 + 科力普/纳思达云商/政府采购入围清单核对。
- 飞龙 22ppm 系列（M2022/M2022NW/P2022/P2022W）：鼓粉一体，GT220（1600 页）
- 飞龙 22ppm 新版（M2025/M2025NW/P2025/P2025W）：鼓粉一体，GT225（1600 页）
- 天龙 33ppm 系列（GM3300/GM3310/GP3300/GP3305/GM3305）：分离式，GT320A/H/X + 鼓组件 GD320
- 天龙 3315（GM3315DN/DW）：分离式，GT325A/H/X + 鼓组件 GD325
- 42ppm 系列（GP4200/GM4210）：分离式，GT421A/H/X + 鼓组件 GD421X
- 彩色 20ppm 系列（GP2000CDN/CDW、GM2000CDN、GM2010CDW）：四色粉盒 GT200XK/XC/XM/XY

同样遵循库里两条约定：
1) 鼓粉分离机型合成一条「粉盒 xxx｜鼓组件 xxx」，不拆成两条；
2) 四色按颜色各占一条，不用一个代码带过。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

BRAND = "格之格"

# (耗材名, [机型...])
ADD = [
    ("硒鼓 黑 GT220", ["M2022", "M2022NW", "P2022", "P2022W"]),
    ("硒鼓 黑 GT225", ["M2025", "M2025NW", "P2025", "P2025W"]),
    ("粉盒 GT320A/GT320H/GT320X｜鼓组件 GD320",
     ["GM3300DN", "GM3300DW", "GM3305DN", "GM3310DN", "GM3310DW",
      "GP3300DN", "GP3300DW", "GP3305DN", "GP3305DW"]),
    ("粉盒 GT325A/GT325H/GT325X｜鼓组件 GD325", ["GM3315DN", "GM3315DW"]),
    ("粉盒 GT421A/GT421H/GT421X｜鼓组件 GD421X",
     ["GM4210DN", "GM4210DW", "GP4200DN", "GP4200DW"]),
    ("粉盒 黑 GT200XK", ["GM2000CDN", "GM2010CDW", "GP2000CDN", "GP2000CDW"]),
    ("粉盒 青 GT200XC", ["GM2000CDN", "GM2010CDW", "GP2000CDN", "GP2000CDW"]),
    ("粉盒 品红 GT200XM", ["GM2000CDN", "GM2010CDW", "GP2000CDN", "GP2000CDW"]),
    ("粉盒 黄 GT200XY", ["GM2000CDN", "GM2010CDW", "GP2000CDN", "GP2000CDW"]),
]


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    groups = [g for g in d["groups"] if g[0] != BRAND]
    before = len(d["groups"])

    for name, models in ADD:
        groups.append([BRAND, name, ";".join(models)])

    groups.sort(key=lambda x: (x[0], x[1]))
    d["groups"] = groups

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

    print("[gg] 格之格 %d 条耗材 / %d 个机型，分组 %d -> %d"
          % (len(ADD), len(sorted({m for _, ms in ADD for m in ms})), before, len(groups)))


if __name__ == "__main__":
    main()
