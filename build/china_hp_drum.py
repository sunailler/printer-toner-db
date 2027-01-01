#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""惠普鼓粉分离机型补成像鼓、复合机（A3）补套鼓 / 废粉盒。

背景：源目录把同一台机的粉盒和成像鼓拆成两条，但两条挂的机型写法常常
不一致（例如粉盒写 M104a，鼓只写 M104），结果搜机型只出粉盒、不出鼓；
另有把成像鼓错标成「粉盒」「鼓 四色」的，还有把废粉盒当成粉盒的。

本脚本按惠普官方规格页核对后的口径修正：
  桌面鼓粉分离
    17A(CF217A) / 18A(CF218A) 粉盒 + 19A(CF219A) 成像鼓  → M102/M104/M130/M132
    94A(CF294A) / 30A(CF230A) 粉盒 + 32A(CF232A) 成像鼓  → M118/M148/M149/M203/M227
  A3 黑白复合机
    56A / 1333A / 1334A / 1335A 粉盒 + 57A(CF257A) 成像鼓  → M433/M436/M437/M438/M439、M42523/M42525/M42623
    W1002YC 粉盒 + W9006MC 成像鼓 + W9007MC 废粉盒        → M72625/M72630
  A3 彩色 / 管理型复合机
    W9005MC 粉盒 + W9006MC 成像鼓 + W9007MC 废粉盒         → E72425/E72430/E72525/E72530/E72535
    W9065MC 粉盒 + W9066MC 成像鼓                          → E73130/E73135/E73140
    W9050MC~W9053MC 四色粉盒 + W9054MC(黑) / W9055MC(彩三色) 成像鼓 + W9058MC 废粉盒 → E87640/E87650/E87660
    W9040MC~W9043MC 四色粉盒 + W9044MC 四色成像鼓          → E77822/E77825/E77830
    W9210MC~W9213MC 四色粉盒 + W9215MC 四色成像鼓          → E78323/E78325/E78330
    W9014MC / W9037MC 粉盒 + W9015MC 成像鼓                 → E82540/E82550/E82560

幂等：改名只在旧名存在时做；新增只在同名组不存在时插；机型合并会去重。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
BRAND = "惠普"
SE = chr(0x7852) + chr(0x9F13)  # 旧分类名，避免源码字面量被写坏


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


def rename(groups, old, new):
    g = find(groups, old)
    if g is None:
        return False
    # 同名新组已经存在时，把机型并过去再删旧组
    t = find(groups, new)
    if t is not None:
        t[2] = mjoin(msplit(t[2]) + msplit(g[2]))
        groups.remove(g)
    else:
        g[1] = new
    return True


def union_from(groups, target, sources):
    """把 sources 里各组的机型并进 target 组。"""
    t = find(groups, target)
    if t is None:
        return
    acc = msplit(t[2])
    for s in sources:
        g = find(groups, s)
        if g is not None:
            acc += msplit(g[2])
    t[2] = mjoin(acc)


def add(groups, name, models):
    if find(groups, name) is not None:
        return 0
    groups.append([BRAND, name, mjoin(models)])
    return 1


def drop(groups, name):
    g = find(groups, name)
    if g is not None:
        groups.remove(g)
        return 1
    return 0


def main():
    d = load()
    G = d["groups"]

    # ---- 桌面鼓粉分离：19A / 32A ----
    # 18A 粉盒的机型写法（M104a、M132nw …）就是 19A 鼓该挂的机型
    rename(G, SE+" 黑 CF219A", "成像鼓 黑 19A/CF219A")
    union_from(G, "成像鼓 黑 19A/CF219A", ["粉盒 黑 18A", "粉盒 黑 CF217A"])

    rename(G, SE+" 黑 CF232A/CRG-051", "成像鼓 黑 32A/CF232A")
    drop(G, "粉盒 黑 32A")  # 32A 是成像鼓，不是粉盒
    union_from(G, "成像鼓 黑 32A/CF232A", ["粉盒 黑 30A", "粉盒 黑 CF294A", "粉盒 黑 30X"])
    # 这条里混进了佳能机型，惠普品牌下不该有
    g = find(G, "成像鼓 黑 32A/CF232A")
    if g is not None:
        g[2] = mjoin([m for m in msplit(g[2]) if "LBP162" not in m and "imageCLASS" not in m and "Canon" not in m])

    # ---- A3 复合机：成像鼓 / 废粉盒 ----
    # E72425 / E72430 / E72525 / E72530 / E72535
    e725 = ["E72425dn", "E72425dv", "E72425a", "E72430dn",
            "E72525dn", "E72525z", "E72530dn", "E72530z", "E72535dn", "E72535z"]
    for n in ("E72525dn MFP", "E72530dnMFP", "E72530z MFP", "E72535dn MFP", "E72535z MFP", "E72425Z"):
        e725.append(n)
    add(G, "成像鼓 黑 W9006MC", e725 + ["M72625dn", "M72630dn"])

    # W9007MC 是废粉盒，之前被错标成「鼓 四色」
    rename(G, SE+" 四色 W9007MC", "废粉盒 W9007MC")
    union_from(G, "废粉盒 W9007MC", ["粉盒 黑 W9005MC", "粉盒 黑 W1002YC"])

    # E73130 / E73135 / E73140
    add(G, "成像鼓 黑 W9066MC", ["E73130dn", "E73135dn", "E73140dn", "E73130z", "E73135z", "E73140z"]
        + msplit((find(G, "粉盒 黑 W9065MC") or [BRAND, "", ""])[2]))

    # E87640 / E87650 / E87660：W9054MC(黑) 与 W9055MC(彩三色) 都是成像鼓，W9058MC 是废粉盒
    rename(G, SE+" 黑 W9054MC", "成像鼓 黑 W9054MC")
    rename(G, SE+" 彩三色 W9055MC", "成像鼓 彩三色 W9055MC")
    rename(G, "粉盒 四色 W9058MC", "废粉盒 W9058MC")

    # E77822 / E77825 / E77830：W9044MC 是四色成像鼓
    rename(G, SE+" 四色 W9044MC", "成像鼓 四色 W9044MC")

    # E78323 / E78325 / E78330：W9215MC 是四色成像鼓
    rename(G, SE+" 四色 W9215MC", "成像鼓 四色 W9215MC")

    # E82540 / E82550 / E82560：W9015MC 成像鼓（原来只有粉盒）
    add(G, "成像鼓 黑 W9015MC",
        msplit((find(G, "粉盒 黑 W9014MC") or [BRAND, "", ""])[2])
        + msplit((find(G, "粉盒 黑 W9037MC") or [BRAND, "", ""])[2]))

    # ---- 56A 粉盒与 57A 鼓对齐（中国机型用 1333A/1334A/1335A，写法要并齐） ----
    union_from(G, "成像鼓 黑 57A/CF257A",
               ["粉盒 黑 56A", "粉盒 黑 333A/1333A", "粉盒 黑 1334A", "粉盒 黑 1335A"])

    # ---- 顺手清理窜进来的杂机型 / 拼写 ----
    # 94A 原来两条（CF294 与 CF294A）合并成一条
    if find(G, "粉盒 黑 CF294") is not None:
        union_from(G, "粉盒 黑 CF294", ["粉盒 黑 CF294A"])
        drop(G, "粉盒 黑 CF294A")
        rename(G, "粉盒 黑 CF294", "粉盒 黑 94A/CF294A")

    FIX = {"72430dn": "E72430dn", "77422": "E77422", "77428": "E77428",
           "77822": "E77822", "77825": "E77825", "78323dn": "E78323dn",
           "78330dn": "E78330dn", "78325": "E78325",
           "73140dn": "E73140dn", "E72530dnMFP": "E72530dn MFP", "E72425Z": "E72425z",
           # 同一台复合机在源目录里有多种写法（带不带 MFP、Managed），统一成一种，免得一行变三行
           "E72525dn MFP": "MFP E72525dn", "E72530dn MFP": "MFP E72530dn",
           "E72530z MFP": "MFP E72530z", "E72535dn MFP": "MFP E72535dn",
           "E72535z MFP": "MFP E72535z", "Managed MFP E72525dn": "MFP E72525dn",
           "Managed MFP E73130dn": "MFP E73130dn",
           "M72625dn": "MFP M72625dn", "M72630dn": "MFP M72630dn",
           "E72425dn": "MFP E72425dn", "E72425dv": "MFP E72425dv", "E72425a": "MFP E72425a",
           "E72430dn": "MFP E72430dn", "E72525dn": "MFP E72525dn", "E72525z": "MFP E72525z",
           "E72530dn": "MFP E72530dn", "E72530z": "MFP E72530z",
           "E72535dn": "MFP E72535dn", "E72535z": "MFP E72535z",
           "E73130dn": "MFP E73130dn", "E73135dn": "MFP E73135dn", "E73140dn": "MFP E73140dn",
           "E73130z": "MFP E73130z", "E73135z": "MFP E73135z", "E73140z": "MFP E73140z",
           "E87640": "MFP E87640", "E87650": "MFP E87650", "E87660": "MFP E87660",
           "Managed CLJ MFP E87640": "MFP E87640"}
    for g in G:
        if g[0] != BRAND:
            continue
        models = []
        for m in msplit(g[2]):
            m = m.split("+")[0].strip()          # 「M227sdn+HP LaserJet Pro M203d」这类拼接去掉尾巴
            if "Canon" in m or "i-SENSYS" in m or "imageCLASS" in m:
                continue                          # 惠普条目里混进来的佳能机型
            m = m.replace("Managed CLJ MEP", "Managed CLJ MFP")
            m = FIX.get(m, m)
            models.append(m)
        g[2] = mjoin(models)

    save(d)
    hp_drums = [g[1] for g in G if g[0] == BRAND and (g[1].startswith("成像鼓") or g[1].startswith("废粉盒"))]
    print("hp drum fix: drums=%d groups=%d" % (len(hp_drums), len(G)))
    for n in hp_drums:
        print("  -", n)


if __name__ == "__main__":
    main()
