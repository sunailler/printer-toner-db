#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""奔图 P2506 / M6506 系列只留一支 PD-206。

源目录把这台机挂了三支互相不兼容的粉盒（C216B、PD-206、PE-216），
搜 6506 会同时冒出「216」和「206」，等于告诉用户两种都能装。
官方与各渠道口径一致：P2506 / M6506 / M6556 / M6606 系列（含 W、N、NW 尾缀
及 P2510 系列）鼓粉一体硤鼓只有 PD-206（1600 页）。

处理：
1. 删掉 C216B、PE-216 两条（机型全落在这几个系列里，没有别的机型要用）；
2. PD-206 的机型补齐官方适用范围（P2510 / P2510W 等漏项）；
3. 鼓粉分离的 PC-211EV 里被误挂的 P2506W、M6506NW 摘掉，避免同一台机又出现第二条。
"""
import json
import os
import re

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

BRAND = "奔图"
JUNK = {"粉盒 黑 C216B", "粉盒 黑 PE-216", "粉盒 黑 pe-216", "粉盒 黑 c216b"}

PD206 = "粉盒 黑 PD-206"
PD206_MODELS = [
    "P2506", "P2506W", "P2506NW", "P2510", "P2510W",
    "M6506", "M6506N", "M6506NW", "M6506W",
    "M6556", "M6556N", "M6556NW",
    "M6606", "M6606N", "M6606NW",
]
DROP_FROM_PC211 = {"P2506W", "M6506NW"}


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    out, dropped, fixed = [], 0, 0
    for g in d["groups"]:
        brand, name, mstr = g
        if brand == BRAND:
            if name.strip() in JUNK:
                dropped += 1
                continue
            models = [x for x in re.split(r"[;；,，\s]+", mstr) if x]
            if name.strip() == PD206:
                seen, merged = set(), []
                for x in PD206_MODELS + models:
                    if x not in seen:
                        seen.add(x)
                        merged.append(x)
                if merged != models:
                    fixed += 1
                g = [brand, name, ";".join(merged)]
            elif "PC-211EV" in name:
                kept = [x for x in models if x not in DROP_FROM_PC211]
                if kept != models:
                    fixed += 1
                g = [brand, name, ";".join(kept)]
        out.append(g)

    d["groups"] = out
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

    print("pantum: %d groups (%d dropped, %d remodelled)"
          % (len(d["groups"]), dropped, fixed))


if __name__ == "__main__":
    main()
