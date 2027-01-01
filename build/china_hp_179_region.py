#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普 Color Laser 150／178／179 系列的 116A／117A／118A／119A 只留国内一套。

HP 官方支持页（178/179 更换粉盒说明）按购买地区分渠道供货，四套都是四色各一支、
同机同规格，只有编号不同：
  中国大陆               HP 118A  W2080A 黑 / W2081A 青 / W2082A 黄 / W2083A 品红
  亚太及日本（除中国）    HP 119A  W2090A／W2091A／W2092A／W2093A
  欧洲、苏俄、CIS、中东非洲 HP 117A  W2070A／W2071A／W2072A／W2073A
  南北美洲               HP 116A  W2060A／W2061A／W2062A／W2063A

原库把这四套拆成 16 条（4 张四色卡 + 12 条单色行），搜 179fnw／150a 一屏都是粉盒。
国内在售机器认 118A，这里只保留 118A 四色卡，另外三区的 12 条并掉机型后删除。

（不在组名里堆 116A／117A／119A 别名：色卡是按「去掉颜色后名字完全相同」合并的，
 名字尾巴一改就会多出一张重复的色卡，前端没有别名字段。）
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
BRAND = "惠普"

# 118A 保留组 -> 要并掉的三区 W 码组
MERGE = {
    "粉盒 黑 118A": ["粉盒 黑 W2060A", "粉盒 黑 W2070A", "粉盒 黑 W2090A"],
    "粉盒 青 118A": ["粉盒 青 W2061A", "粉盒 青 W2071A", "粉盒 青 W2091A"],
    "粉盒 黄 118A": ["粉盒 黄 W2062A", "粉盒 黄 W2072A", "粉盒 黄 W2092A"],
    "粉盒 品红 118A": ["粉盒 品红 W2063A", "粉盒 品红 W2073A", "粉盒 品红 W2093A"],
}


def load():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(d):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def msplit(s):
    return [x for x in s.split(";") if x]


def mjoin(lst):
    seen, out = set(), []
    for x in lst:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return ";".join(out)


def find(groups, name):
    for g in groups:
        if g[0] == BRAND and g[1] == name:
            return g
    return None


def main():
    d = load()
    G = d["groups"]
    dropped = 0

    for keep, olds in MERGE.items():
        k = find(G, keep)
        if k is None:
            continue
        acc = msplit(k[2])
        for o in olds:
            g = find(G, o)
            if g is None:
                continue
            acc += msplit(g[2])
            G.remove(g)
            dropped += 1
        k[2] = mjoin(acc)

    # 兼容上一版脚本可能已经改名过的条目（「粉盒 黑 118A（同 116A 117A 119A）」）
    for keep in list(MERGE):
        for g in list(G):
            if g[0] == BRAND and g[1].startswith(keep + "（"):
                t = find(G, keep)
                if t is None:
                    g[1] = keep
                else:
                    t[2] = mjoin(msplit(t[2]) + msplit(g[2]))
                    G.remove(g)

    save(d)
    print("hp 179 region keep-china: dropped=%d groups=%d" % (dropped, len(G)))
    for keep in MERGE:
        g = find(G, keep)
        if g is not None:
            print("  %s | %d | %s" % (g[1], len(msplit(g[2])), g[2]))


if __name__ == "__main__":
    main()
