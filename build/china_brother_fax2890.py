#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""国行机型补耗材：兄弟 / 联想 / 柯美（柯尼卡美能达）。

文件名沿用 china_brother_fax2890.py 以保持 build.yml 步骤不变；内容已扩为多家。

一、兄弟 FAX-2890 / FAX-2990（鼓粉分离）
  粉盒 TN-2215（1,200 页）、粉盒 TN-2225（2,600 页）、硒鼓 DR-2250（12,000 页）

二、兄弟智印系列 DCP-L2508DW / L2518DW / L2548DW / L2628DW / L2648DW
  粉盒 TN-2520（1,200 页）、粉盒 TN-2520XL（3,000 页）、硒鼓 DR-2520（15,000 页）

三、联想 LT2451 平台（M7400 Pro / M7405D 等）
  粉盒 LT2451（1,500 页）、LT2451H（2,600 页）、鼓架 LD2451（12,000 页）
  联想官网 LD2451 适用机型表：LJ2400 Pro/M7400 Pro/M7450F Pro/LJ2405/LJ2405D/LJ2455D/
  LJ2605D/LJ2655DN/M7405D/M7605D/M7615DNA/M7455DNF/M7655DHF/M7675DXF/M7400W/M7405DW/
  M7605DW/M7625DWA/M7626DNA/M7628DNA/M7685DXF/M7686DXF
  注意：老款 M7400 / M7450F / LJ2400 走 LT2441 + LD2441，不要混进来。

四、联想 LT230SH / LD230S 平台（LJ2310N / LJ2320DN / M7365DNA 等，鼓粉分离）
  粉盒 LT230SH（2,200 页）、硒鼓 LD230S（10,000 页）
  依据：至像（联想打印）官网 Z26-LJ2320DN 商品页「零售硒鼓 LD230S/10000 页、
  零售墨粉 LT230SH/2200 页」；至像官网 LD230S 商品页写明「适用于 LJ23X、M73X 系列」；
  黑龙江省政采 LD230S 商品页列「适用 LJ2310N/LJ2320DN/M7365DNA」。
  M7360DNW 为该平台同系机型（LT230SH 通用款标注 M7360 系列）。

五、柯美（柯尼卡美能达）国行 A3 复合机
  · bizhub 7321i / 227i / 247i：粉盒 TN-119（5,500 页）、TN-119H（11,000 页）；
    鼓组件 DR-114（60,000 页，中央国家机关政府采购中心商品页写明适用 bizhub 7321i、227i）
  · bizhub 227 / 287 / 367：粉盒 TN-323（23,000 页）、鼓组件 DR-312（A7Y00RD，80,000 页）
  · bizhub C7222 / C7226（=C226/C266 平台）：粉盒 TN-224K/C/M/Y（黑 10,000 页、彩 5,000 页）
  · bizhub C7222i / C7228i：粉盒 TN-229K/C/M/Y（黑 10,000 页、彩 6,000 页）
  · bizhub C7330i（30 页/分彩机，=C300i 平台）：粉盒 TN-328K/C/M/Y（28,000 页）、鼓组件 DR-316K/DR-316C
  同时修正原库里 TN-328、DR-316 的机型表（原把 C308/C368/C258 这类 TN-324/DR-313 平台混进来了），
  并清掉几条重复条目。

六、联想至像 CM7310 彩色激光平台（CM7310DNW 与 CM7310DNW Pro 是两代耗材，不能混）
  · CM7310DNW / CM7810DXF：粉盒 LT7310K（1,400 页）、LT7310C/M/Y（1,300 页）；
    高容 LT7310KH（3,000 页）、LT7310CH/MH/YH（2,300 页）；
    鼓架 LD7310K / LD7310CMY（均 18,000 页，四鼓套装 LD7310）
    依据：至像官网 LD7310K（商品码 43003097）「18,000 页，适用 CM7310DNW、CM7810DXF」；
    LD7310 四鼓套装（43003095）「四鼓均 18,000 页，LD7310K*1 + LD7310CMY*3」；
    陕西省政府采购网 LT7310C 商品标题「约 1,300 页，适用 CM7310DNW、CM7810DXF」。
  · CM7310DNW Pro / CM7810DXF Pro / CS2610DNW：粉盒 LT2610K（1,500 页）、
    LT2610CMY（1,200 页）；高容 LT2610KH（3,000 页）、LT2610CMYH（2,300 页）；
    鼓架 LD2610（20,000 页）
    依据：至像官网 LT2610K（43003511）「1,500 页，适用 CM7310DNW Pro/CM7810DXF Pro/CS2610DNW」；
    CM7310DNW Pro 商品页（48002909）「零售硒鼓 LD2610/20,000 页；LT2610K:1,500 页、
    LT2610CMY:1,200 页、LT2610KH:3,000 页、LT2610CMYH:2,300 页」。

七、增量补录通道
  build/extra_models.json 里放 [[品牌, 组名, 机型表], ...]，本脚本最后统一并入；
  组名已存在就跳过（不覆盖），后续补机型只改这个 json，不必动脚本。
  联想 M8950DNF/M8950DN（LT401 平台）等增量条目都走这里。

幂等：机型已在组里就跳过；组不存在才新建；机型表按整份重写。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
EXTRA_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extra_models.json")

FAX_FAMILY = ["HL-2240", "HL-2240D", "HL-2250DN", "DCP-7057", "DCP-7060D",
              "MFC-7290", "MFC-7360", "MFC-7470D", "MFC-7860DN",
              "FAX-2890", "FAX-2990"]

L2500_FAMILY = ["DCP-L2508DW", "DCP-L2518DW", "DCP-L2548DW",
                "DCP-L2628DW", "DCP-L2648DW"]

LENOVO_2451 = ["LJ2400 Pro", "M7400 Pro", "M7450F Pro", "LJ2405", "LJ2405D", "LJ2455D",
               "LJ2605D", "LJ2655DN", "M7405D", "M7605D", "M7615DNA", "M7455DNF",
               "M7655DHF", "M7675DXF", "M7400W", "M7405DW", "M7605DW", "M7625DWA",
               "M7626DNA", "M7628DNA", "M7685DXF", "M7686DXF"]

LENOVO_230 = ["LJ2310N", "LJ2320DN", "M7360DNW", "M7365DNA"]

LENOVO_7310 = ["CM7310DNW", "CM7810DXF"]
LENOVO_2610 = ["CM7310DNW Pro", "CM7810DXF Pro", "CS2610DNW"]

KM_SMALL = ["bizhub 7321i", "bizhub 227i", "bizhub 247i"]
KM_227 = ["bizhub 227", "bizhub 287", "bizhub 367"]
KM_C7222 = ["bizhub C7222", "bizhub C7226"]
KM_C7222I = ["bizhub C7222i", "bizhub C7228i"]
KM_C7330 = ["bizhub C250i", "bizhub C300i", "bizhub C360i", "bizhub C7130i", "bizhub C7330i"]

# 品牌, 型号片段, 组名, 机型表
TARGETS = [
    ("兄弟", "TN-2215", "粉盒 TN-2215", FAX_FAMILY),
    ("兄弟", "DR-2250", "硒鼓 DR-2250", FAX_FAMILY),
    ("兄弟", "TN-2225", "粉盒 TN-2225", FAX_FAMILY),
    ("兄弟", "TN-2520XL", "粉盒 TN-2520XL", L2500_FAMILY),
    ("兄弟", "TN-2520", "粉盒 TN-2520", L2500_FAMILY),
    ("兄弟", "DR-2520", "硒鼓 DR-2520", L2500_FAMILY),
    ("联想", "LT2451", "粉盒 LT2451｜鼓架 LD2451", LENOVO_2451),
    ("联想", "LT230SH", "粉盒 LT230SH", LENOVO_230),
    ("联想", "LD230S", "鼓架 LD230S", LENOVO_230),
    ("联想", "LT7310KH", "粉盒 黑 LT7310KH", LENOVO_7310),
    ("联想", "LT7310CH", "粉盒 青 LT7310CH", LENOVO_7310),
    ("联想", "LT7310MH", "粉盒 品红 LT7310MH", LENOVO_7310),
    ("联想", "LT7310YH", "粉盒 黄 LT7310YH", LENOVO_7310),
    ("联想", "LT7310K", "粉盒 黑 LT7310K", LENOVO_7310),
    ("联想", "LT7310C", "粉盒 青 LT7310C", LENOVO_7310),
    ("联想", "LT7310M", "粉盒 品红 LT7310M", LENOVO_7310),
    ("联想", "LT7310Y", "粉盒 黄 LT7310Y", LENOVO_7310),
    ("联想", "LD7310CMY", "鼓架 彩 LD7310CMY", LENOVO_7310),
    ("联想", "LD7310K", "鼓架 黑 LD7310K", LENOVO_7310),
    ("联想", "LT2610KH", "粉盒 黑 LT2610KH", LENOVO_2610),
    ("联想", "LT2610CMYH", "粉盒 彩 LT2610CMYH", LENOVO_2610),
    ("联想", "LT2610K", "粉盒 黑 LT2610K", LENOVO_2610),
    ("联想", "LT2610CMY", "粉盒 彩 LT2610CMY", LENOVO_2610),
    ("联想", "LD2610", "鼓架 LD2610", LENOVO_2610),
    ("柯尼卡美能达", "TN-119H", "粉盒 黑 TN-119H", KM_SMALL),
    ("柯尼卡美能达", "TN-119", "粉盒 黑 TN-119", KM_SMALL),
    ("柯尼卡美能达", "DR-114", "硒鼓 黑 DR-114", KM_SMALL),
    ("柯尼卡美能达", "TN-224K", "粉盒 黑 TN-224K", KM_C7222),
    ("柯尼卡美能达", "TN-224C", "粉盒 青 TN-224C", KM_C7222),
    ("柯尼卡美能达", "TN-224M", "粉盒 品红 TN-224M", KM_C7222),
    ("柯尼卡美能达", "TN-224Y", "粉盒 黄 TN-224Y", KM_C7222),
    ("柯尼卡美能达", "TN-229K", "粉盒 黑 TN-229K", KM_C7222I),
    ("柯尼卡美能达", "TN-229C", "粉盒 青 TN-229C", KM_C7222I),
    ("柯尼卡美能达", "TN-229M", "粉盒 品红 TN-229M", KM_C7222I),
    ("柯尼卡美能达", "TN-229Y", "粉盒 黄 TN-229Y", KM_C7222I),
]

# 整份重写机型表：品牌, 组名结尾关键字, 新机型表
REWRITE = [
    ("柯尼卡美能达", "TN-328K", ";".join(KM_C7330)),
    ("柯尼卡美能达", "TN-328C", ";".join(KM_C7330)),
    ("柯尼卡美能达", "TN-328M", ";".join(KM_C7330)),
    ("柯尼卡美能达", "TN-328Y", ";".join(KM_C7330)),
    ("柯尼卡美能达", "DR-316K", ";".join(KM_C7330)),
    ("柯尼卡美能达", "DR-316C", ";".join(KM_C7330)),
    ("柯尼卡美能达", "TN323", ";".join(KM_227)),
]

# 需要新建的（不在 TARGETS 里、只做一条）
EXTRA = [
    ("柯尼卡美能达", "硒鼓 黑 DR-312", ";".join(KM_227)),
]

# 重复/错误条目直接删
DELETE = [
    ("柯尼卡美能达", "粉盒 品红 TN-223M/TN-223M"),
    ("柯尼卡美能达", "粉盒 青 TN-223C/TN-223C"),
    ("柯尼卡美能达", "粉盒 黄 TN-223Y/TN-223Y"),
    ("柯尼卡美能达", "粉盒 黑 TN-223K/TN-223K"),
    ("柯尼卡美能达", "粉盒 黑 TN328 BK"),
]


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)
    G = d["groups"]
    created = added = rewritten = deleted = 0

    def exact(key, name):
        # 精确组名优先，否则按型号结尾匹配，避免 TN-119 命中 TN-119H
        return [g for g in G if g[0] == key[0] and str(g[1]).strip() == name] or \
               [g for g in G if g[0] == key[0] and str(g[1]).strip().endswith(" " + key[1])]

    for brand, key, name, family in TARGETS:
        hit = exact((brand, key), name)
        if not hit:
            G.append([brand, name, ";".join(family)])
            created += 1
            continue
        for g in hit:
            cur = [m for m in str(g[2]).split(";") if m]
            for m in family:
                if m not in cur:
                    cur.append(m)
                    added += 1
            g[2] = ";".join(cur)

    for brand, key, models in REWRITE:
        for g in G:
            if g[0] == brand and str(g[1]).strip().endswith(key):
                if g[2] != models:
                    g[2] = models
                    rewritten += 1

    for brand, name, models in EXTRA:
        if not [g for g in G if g[0] == brand and str(g[1]).strip() == name]:
            G.append([brand, name, models])
            created += 1

    for brand, name in DELETE:
        before = len(G)
        G[:] = [g for g in G if not (g[0] == brand and str(g[1]).strip() == name)]
        deleted += before - len(G)

    # 增量补录：build/extra_models.json 每条 [品牌, 组名, 机型表]，组名已存在就跳过
    if os.path.exists(EXTRA_JSON):
        with open(EXTRA_JSON, encoding="utf-8") as f:
            for brand, name, models in json.load(f):
                name = str(name).strip()
                if not [g for g in G if g[0] == brand and str(g[1]).strip() == name]:
                    G.append([brand, name, models])
                    created += 1

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    print("cn vendor fix: created=%d added=%d rewritten=%d deleted=%d groups=%d"
          % (created, added, rewritten, deleted, len(G)))
    for g in G:
        if g[0] == "联想" and ("2451" in g[1] or "230" in g[1]
                                        or "7310" in g[1] or "2610" in g[1]):
            print("  %s | %s" % (g[1], g[2]))
        if g[0] == "兄弟" and ("2520" in g[1] or "2215" in g[1] or "2225" in g[1] or "2250" in g[1]):
            print("  %s | %s" % (g[1], g[2]))
        if g[0] == "柯尼卡美能达" and any(k in g[1] for k in ("TN-119", "DR-114", "DR-312",
                                                             "TN-224", "TN-229", "TN-328",
                                                             "DR-316", "TN323")):
            print("  %s | %s" % (g[1], g[2]))


if __name__ == "__main__":
    main()
