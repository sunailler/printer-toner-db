#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普 118A 恢复成四色独立条目。

背景：china_more.py 里的「惠普 OEM 号并入国内叫法」规则把
W2080A~W2083A 一起改名成了单条「粉盒 黑 118A」，于是彩色机型
（Color Laser 150a / 150nw / 178nw / 179fnw）在 App 里搜出来只剩黑色。
按中国惠普官方商城口径，118A 实际是四条：
    W2080A 黑 / W2081A 青 / W2082A 黄 / W2083A 品红
本脚本在其它脚本之后运行，把这一组拆回四色，并顺手清掉可能残留的
W2081A / W2082A / W2083A 单独条目（避免重复）。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
BRAND = "惠普"
COLORS = [("黑", "W2080A"), ("青", "W2081A"), ("黄", "W2082A"), ("品红", "W2083A")]


def parse(s):
    return [x.strip() for x in (s or "").split(";") if x.strip()]


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)
    groups = d["groups"]

    base = None
    extra = {}
    kept = []
    for g in groups:
        b, c, ms = g[0], g[1], g[2]
        cn = c.replace(" ", "")
        if b == BRAND and cn in ("粉盒黑118A", "粉盒118A", "118A"):
            base = parse(ms)
            continue
        if b == BRAND and any(code in c for _, code in COLORS[1:]) and "墨盒" not in c:
            # 残留的 W2081A/W2082A/W2083A 单条：机型并入主清单
            extra.setdefault(c, [])
            extra[c].extend(parse(ms))
            continue
        kept.append(g)

    if base is None:
        # 没有基准条目就跳过（数据源变化时不要乱加）
        print("[118A] 未找到「粉盒 黑 118A」基准条目，跳过")
        groups[:] = kept
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
        return

    # 收罗 W2081A/W2082A/W2083A 条目里出现过的机型，补进基准清单
    for c, ms in extra.items():
        for m in ms:
            if m not in base:
                base.append(m)

    for name, code in COLORS:
        kept.append([BRAND, "粉盒 %s 118A" % name, ";".join(base)])

    # 保持原有排序（品牌 → 耗材名），让 diff 稳定
    kept.sort(key=lambda g: (g[0], g[1]))
    groups[:] = kept

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    print("[118A] 已拆为四色，共 %d 个机型：%s" % (len(base), ",".join(base)))


if __name__ == "__main__":
    main()
