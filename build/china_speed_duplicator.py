#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""速印机（理想/得宝/基士得耶）与 OKI、惠普 364/920 的逐条核对纠正。

核对来源：
  · 速印机版纸/油墨对照（厂商与经销商通用对照表）：
      理想 RZ/RV 版纸 109M S-4249C + RZ/RV 油墨 S-4252 → RZ-230C/CN、RV-2450/2460/2490
      理想 RZ/RV（A3）版纸 108M S-4363V → RZ-370C/CN、RV-3660C/5690/7690
      理想 RV（A3）HD 版纸 87C S-2632V + RV(HD) 油墨 S-4841V
      理想 ES B4 版纸 88M S-6649 → ES/EV/RV/RZ 的 B4 机型
      理想 ES 黑油墨 S-6651 → ES/EV/RV 系列（除租赁机）
      得宝版纸 DR670/671 → DP2050、DP-31S/F、DP-33S/F、DP-3060
      得宝版纸 DR870/871 → DP-23S/F、DP-24S/F
      得宝版纸 DP580（100m）→ DP3040/3050/3070/3080
      得宝油墨 514 → DP-2050/31S/33S/31E/33E/3080/3085/3100/3300
      得宝油墨 DE84/DE84R（DP-E1200 系）、K84/K84R/K84SP（DP-K 系）—— DUPLO 山东官网耗材表
      基士得耶 CP6201C 平台：版纸 CP6301MC（100m/卷）、黑油墨 CP6301C（500cc）
  · 理想官网：S-2632V 为 RV A3 HD 版纸 87C，适用 MV9791C/RV9791C/MV9790C/RV9690C；
    S-4841V 为 RV(HD) 黑油墨，适用 MV9790C/RV9690（科力普参数页同口径）。
    原库把这两条挂在 CV1850/CV1860/MV7690 上 —— CV 系列是 B4 机，官方耗材为
    油墨 S-7220C + 版纸 S-7040C，用不了 A3 版纸，故机型整体换成本体。
  · 基士得耶 GS3020C/3021C/3030C 与理光 M C2000/M C2001 同平台（理光 GS3026c 页面
    耗材即「墨粉盒 M C2001 型」），原库挂的「DF3110」查不到对应耗材，改为 M C2001。
  · OKI 原厂耗材目录：C301/C321 黑 44973536、青 44973535、品红 44973534、黄 44973533，
    成像鼓 44968301。原库只有一条「粉盒 黑 C301」且机型混进了 60 多个 OKI 机型。
  · 惠普 364 / 920：HP 364 为 Photosmart 喷墨墨盒、HP 920 为 OfficeJet 喷墨墨盒，
    原库把它们做成一条「HP 364/920」且机型直接写成 364、920（耗材编号当机型）；
    另有一条「HP C8728AN/C6657AN/C9352AN」机型写 920，同样无法核对，一并删。

幂等：按旧名/机型片段识别，改名后再次运行不会重复新增。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

# 纯改名：品牌 -> {旧名: 新名}（补上「油墨/版纸」类别，搜编号照样能命中）
RENAME = {
    "理想": {
        "S-4249C": "版纸 S-4249C",
        "S-4363V": "版纸 S-4363V",
        "S-4252": "油墨 S-4252",
        "S-8113C": "油墨 黑 S-8113C",
        "S-8133C": "版纸 S-8133C",
        "S-8134C": "油墨 黑 S-8134C",
        "S-8140C": "版纸 S-8140C",
    },
    "得宝": {"514": "油墨 514", "DE84": "油墨 DE84", "DE84R": "油墨 DE84R",
             "K84": "油墨 K84", "K84R": "油墨 K84R", "K84SP": "油墨 K84SP"},
    "基士得耶": {"CPT11": "油墨 CPT11"},
    "理光": {"HQ-40": "油墨 HQ-40C", "JP-14C": "油墨 JP-14C"},
}

# 整条重写：品牌, 旧名, 新名, 机型列表（完全替换）
REPLACE = [
    ("理想", "S-2632V", "版纸 S-2632V", "MV9790C;MV9791C;RV9690C;RV9791C"),
    ("理想", "S-4841V", "油墨 黑 S-4841V", "MV9790C;RV9690"),
    ("得宝", "DP671", "版纸 DR670", "DP2050;DP31E;DP31S;DP31F;DP33E;DP33S;DP33F;DP3060;DP3100;DP3300"),
    ("得宝", "DP871", "版纸 DR870", "DP23S;DP23F;DP24S;DP24F"),
    ("得宝", "DP580", "版纸 DP580", "DP3040;DP3050;DP3070;DP3080"),
    ("理想", "S-6649", "版纸 S-6649",
     "RZ230C;RZ230;RV2450;RV2460;RV2490;RV2660;RV3460C;RV3490C;EV2550C;EV2560C;"
     "EV2590C;EV3560C;ES2541C;ES2551C;ES2561C;ES2591C;ES3561C;ES3761C;ES3791C"),
    ("理想", "S-6651", "油墨 黑 S-6651",
     "ES2541C;ES2561C;ES2591C;ES3561C;ES3751C;ES3761C;ES3791C;ES5791C;EV2550C;"
     "EV2560C;EV2590C;EV3560C;EV3750C;EV3760C;EV3790C;EV5790C;"
     "RV2450C;RV2460C;RV2490C;RV2660C;RV3650C;RV3660C;RV3690C"),
    ("OKI", "粉盒 黑 C301", "粉盒 黑 44973536", "C301dn;C321dn;C301;C321"),
    ("惠普", "HP 364/920", "墨盒 黑 364",
     "Photosmart 5510;Photosmart 5515;Photosmart 6510;Photosmart 7510;Photosmart B109a;"
     "Photosmart B110a;Photosmart B210a;Photosmart B8550;Deskjet 3070A"),
]

# 删掉的错条目
DELETE = [
    ("基士得耶", "CP6301"),
    ("基士得耶", "DF3110"),
    ("惠普", "HP C8728AN/C6657AN/C9352AN"),
]

# 新建条目（若同名已存在则只补机型）
CREATE = [
    ("基士得耶", "油墨 CP6301C", "CP6201C;CP6202C;CP6203C;CP6301C"),
    ("基士得耶", "版纸 CP6301MC", "CP6201C;CP6202C;CP6203C;CP6301C"),
    ("基士得耶", "墨粉 M C2001", "GS3020C;GS3021C;GS3030C"),
    ("OKI", "粉盒 青 44973535", "C301dn;C321dn;C301;C321"),
    ("OKI", "粉盒 品红 44973534", "C301dn;C321dn;C301;C321"),
    ("OKI", "粉盒 黄 44973533", "C301dn;C321dn;C301;C321"),
    ("OKI", "成像鼓 44968301", "C301dn;C321dn;C301;C321"),
    ("惠普", "墨盒 黑 920", "OfficeJet 6000;OfficeJet 6500;OfficeJet 7000;OfficeJet 7500A"),
]


def load():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(d):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def models_of(g):
    return [m for m in str(g[2]).split(";") if m]


def main():
    d = load()
    G = d["groups"]
    renamed = 0
    replaced = 0
    deleted = 0
    created = 0
    added = 0

    # 1) 纯改名
    for g in G:
        b = g[0]
        if b in RENAME:
            old = str(g[1]).strip()
            if old in RENAME[b]:
                g[1] = RENAME[b][old]
                renamed += 1

    # 2) 删错条目
    for b, name in DELETE:
        before = len(G)
        G[:] = [g for g in G if not (g[0] == b and str(g[1]).strip() == name)]
        deleted += before - len(G)

    # 3) 整条重写
    for b, old, new, ms in REPLACE:
        hit = [g for g in G if g[0] == b and str(g[1]).strip() in (old, new)]
        if hit:
            g = hit[0]
            g[1] = new
            g[2] = ms
            replaced += 1
        else:
            G.append([b, new, ms])
            replaced += 1

    # 4) 新建/补机型
    for b, name, ms in CREATE:
        hit = [g for g in G if g[0] == b and str(g[1]).strip() == name]
        if hit:
            g = hit[0]
            cur = models_of(g)
            for m in ms.split(";"):
                if m and m not in cur:
                    cur.append(m)
                    added += 1
            g[2] = ";".join(cur)
        else:
            G.append([b, name, ms])
            created += 1

    # 5) 同一品牌内重名合并（保险）
    seen = {}
    out = []
    for g in G:
        key = (g[0], str(g[1]).strip())
        if key in seen:
            cur = models_of(seen[key])
            for m in models_of(g):
                if m not in cur:
                    cur.append(m)
            seen[key][2] = ";".join(cur)
            continue
        seen[key] = g
        out.append(g)
    G[:] = out

    save(d)
    print("speed duplicator fix: renamed=%d replaced=%d deleted=%d created=%d models_added=%d groups=%d"
          % (renamed, replaced, deleted, created, added, len(G)))
    for g in G:
        if g[0] in ("理想", "得宝", "基士得耶") or (g[0] == "OKI" and "44973" in g[1]) \
                or (g[0] == "惠普" and str(g[1]).strip() in ("墨盒 黑 364", "墨盒 黑 920")) \
                or (g[0] == "理光" and ("HQ-40" in g[1] or "JP-14" in g[1])):
            print("  %s | %s | %s" % (g[0], g[1], g[2]))


if __name__ == "__main__":
    main()
