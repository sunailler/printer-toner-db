#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普 12A 与佳能 303（CRG-303）归一。

两者是同一支一体式硒鼓的两个品牌编号：佳能原厂生产，惠普版印 Q2612A/12A，
佳能版印 Cartridge 303；容量同为 2000 页（5%），鼓粉一体、可直接互换。
- 惠普侧原来同时存在「粉盒 黑 12A」和「粉盒 黑 Q2612A/CRG303/CRG703」两条，
  同一支鼓出两条记录，合并成一条并保留三个可搜编号；
- 佳能侧「粉盒 CRG-303」下面混进了 Laserjet 1010/1020/M1005 这些**惠普机型**，
  属于源目录串行，清掉，只留佳能自己的 LBP2900/LBP2900+/LBP3000/L11121E/LaserShot 3000。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

BRAND_HP, BRAND_CN = "惠普", "佳能"
HP_MERGE_NAMES = ("粉盒 黑 12A", "粉盒 黑 Q2612A/CRG303/CRG703")
HP_NAME = "粉盒 黑 12A/Q2612A/CRG303"
CN_NAME_OLD, CN_NAME_NEW = "粉盒 CRG-303", "粉盒 黑 CRG-303"
CN_MODELS = ["LBP2900", "LBP2900+", "LBP3000", "L11121E", "LaserShot 3000"]
TYPO = {"Image lass MF4150": "ImageClass MF4150"}


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    before = len(d["groups"])
    out, hp_models, n_hp, n_cn = [], [], 0, 0

    for g in d["groups"]:
        brand, name, mstr = g
        if brand == BRAND_HP and name in HP_MERGE_NAMES:
            n_hp += 1
            for m in mstr.split(";"):
                m = TYPO.get(m, m)
                if m and m not in hp_models:
                    hp_models.append(m)
            continue
        if brand == BRAND_CN and name == CN_NAME_OLD:
            n_cn += 1
            g = [brand, CN_NAME_NEW, ";".join(CN_MODELS)]
        out.append(g)

    if n_hp:
        out.append([BRAND_HP, HP_NAME, ";".join(hp_models)])

    out.sort(key=lambda x: (x[0], x[1]))
    d["groups"] = out

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

    print("[canon303] 惠普 12A 合并 %d 条 -> 1 条（%d 机型）；佳能 CRG-303 清理 %d 条 -> %d 机型；分组 %d -> %d"
          % (n_hp, len(hp_models), n_cn, len(CN_MODELS), before, len(out)))


if __name__ == "__main__":
    main()
