#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""国产打印机品牌补录（第二批）：小米、立思辰、光电通、长城、航天信息、汉光、方正。

源目录（兼容耗材厂）基本只覆盖惠普/佳能/爱普生/兄弟这些外资品牌，
国产整机（尤其走政府采购、信创渠道的）几乎没有，这里按官方商城、
政府采购清单、耗材厂商公开参数逐条补。

数据来源：
- 小米：小米商城 K100-C 鼓组件；米家喷墨打印机四色墨水瓶（无编号，按颜色列）
- 立思辰：GA2630dn（TN4K4/TN4R4 粉盒 + DR4K4/DR4R4 成像鼓）、
  GA3730cdn/GA7330cdn/GB3731cdn（HC5840/1/2/3 四色）、GP1620cdn（TD580HK）
- 光电通（TOEC）：OEP400/4010/4015DN、MP4020/4024/4025DN、MF4030DN；
  OEP3010/3012/3015DN、MP3020/3025DN；OEP3110/3112/3115CDN、MP3100/3104/3105CDN、
  MF3130CDN；OEP3300/3310CDN；OEP102D；MC4050DN
- 长城（GreatWall）：GMX A3 复合机系列、G301 鼓架、F11A/FC22 粉盒、
  GXP-MBU11 一体式鼓组件、GBD-CBT10A 墨粉盒
- 航天信息（Aisino 爱信诺）：税控针式机 80A-3 / 80A-8 / 80A-2 / 80A-7 / 106A-1 色带
- 汉光（中船汉光）：BMF6260/6300/6400/6450（MT620 系列）、
  BMFC5280/5300/5450/5550、HGFC5456/5556（HG-TN5280 四色）
- 方正（Founder）：FT3230S / FT3240S / FT3125 / FT6225C 四色 + FP6225 四色套鼓 /
  FT6230 四色

脚本幂等：先删掉这些品牌的全部旧行，再写入，重复跑不会翻倍。
鼓组件类别词用 chr() 拼，免得传输过程把字形改坏。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

DRUM = chr(0x7852) + chr(0x9F13)   # 鼓组件
BAR = chr(0xFF5C)                  # 全角竖线
BRANDS = ["小米", "立思辰", "光电通", "长城", "航天信息", "汉光", "方正"]

GROUPS = [
    # ---------------- 小米 ----------------
    ("小米", DRUM + " 黑 K100-C", ["K100", "小米激光打印一体机 K100"]),
    # 米家喷墨：四色墨水瓶，官方没有型号，只有颜色
    ("小米", "墨水 黑 米家墨水", ["小米米家喷墨打印机", "米家喷墨打印一体机", "小米米家连供喷墨打印一体机"]),
    ("小米", "墨水 青 米家墨水", ["小米米家喷墨打印机", "米家喷墨打印一体机", "小米米家连供喷墨打印一体机"]),
    ("小米", "墨水 品红 米家墨水", ["小米米家喷墨打印机", "米家喷墨打印一体机", "小米米家连供喷墨打印一体机"]),
    ("小米", "墨水 黄 米家墨水", ["小米米家喷墨打印机", "米家喷墨打印一体机", "小米米家连供喷墨打印一体机"]),

    # ---------------- 立思辰 ----------------
    # GA2630dn 是黑红双色机：粉盒 TN4K4/TN4R4，成像鼓 DR4K4/DR4R4
    ("立思辰", "粉盒 黑 TN4K4" + BAR + DRUM + " 黑 DR4K4", ["GA2630dn"]),
    ("立思辰", "粉盒 红 TN4R4" + BAR + DRUM + " 红 DR4R4", ["GA2630dn"]),
    # GA3730cdn / GA7330cdn / GB3731cdn：HC5840/1/2/3 四色
    ("立思辰", "粉盒 黑 HC5840", ["GA3730cdn", "GA7330cdn", "GB3731cdn"]),
    ("立思辰", "粉盒 青 HC5841", ["GA3730cdn", "GA7330cdn", "GB3731cdn"]),
    ("立思辰", "粉盒 黄 HC5842", ["GA3730cdn", "GA7330cdn", "GB3731cdn"]),
    ("立思辰", "粉盒 品红 HC5843", ["GA3730cdn", "GA7330cdn", "GB3731cdn"]),
    ("立思辰", DRUM + " 黑 TD580HK", ["GP1620cdn"]),

    # ---------------- 光电通 TOEC ----------------
    # A4 黑白信创机 OEP400 系列：标准粉盒 T-40003KTB、高容量 T-40012KTB、鼓组件 T-40030KP
    ("光电通", "粉盒 黑 T-40003KTB", ["OEP400DN", "OEP4010DN", "OEP4015DN", "MP4020DN", "MP4024DN", "MP4025DN", "MF4030DN"]),
    ("光电通", "粉盒 黑 T-40012KTB", ["OEP400DN", "OEP4010DN", "OEP4015DN", "MP4020DN", "MP4024DN", "MP4025DN", "MF4030DN"]),
    ("光电通", DRUM + " 黑 T-40030KP", ["OEP400DN", "OEP4010DN", "OEP4015DN", "MP4020DN", "MP4024DN", "MP4025DN", "MF4030DN"]),
    # OEP3010/3012/3015DN、MP3020/3025DN
    ("光电通", "粉盒 黑 T-3002K6TB", ["OEP3010DN", "OEP3012DN", "OEP3015DN", "MP3020DN", "MP3025DN"]),
    # 彩色 OEP3110/3112/3115CDN、MP3100/3104/3105CDN、MF3130CDN（6500 页）
    ("光电通", "粉盒 黑 T-C31K6K5T", ["OEP3110CDN", "OEP3112CDN", "OEP3115CDN", "MP3100CDN", "MP3104CDN", "MP3105CDN", "MF3130CDN"]),
    ("光电通", "粉盒 青 T-C31C6K5T", ["OEP3110CDN", "OEP3112CDN", "OEP3115CDN", "MP3100CDN", "MP3104CDN", "MP3105CDN", "MF3130CDN"]),
    ("光电通", "粉盒 品红 T-C31M6K5T", ["OEP3110CDN", "OEP3112CDN", "OEP3115CDN", "MP3100CDN", "MP3104CDN", "MP3105CDN", "MF3130CDN"]),
    ("光电通", "粉盒 黄 T-C31Y6K5T", ["OEP3110CDN", "OEP3112CDN", "OEP3115CDN", "MP3100CDN", "MP3104CDN", "MP3105CDN", "MF3130CDN"]),
    # 彩色 A3 OEP3300/3310CDN：鼓粉分离，鼓架 TCN33C1802
    ("光电通", "粉盒 黑 TCN33C1833" + BAR + "鼓架 TCN33C1802", ["OEP3300CDN", "OEP3310CDN"]),
    ("光电通", "粉盒 青 TCN33C1831C" + BAR + "鼓架 TCN33C1802", ["OEP3300CDN", "OEP3310CDN"]),
    ("光电通", "粉盒 品红 TCN33C1830M" + BAR + "鼓架 TCN33C1802", ["OEP3300CDN", "OEP3310CDN"]),
    ("光电通", "粉盒 黄 TCN33C1832Y" + BAR + "鼓架 TCN33C1802", ["OEP3300CDN", "OEP3310CDN"]),
    # 红黑双色机 OEP102D
    ("光电通", DRUM + " 黑 PT-8008TB", ["OEP102D"]),
    ("光电通", DRUM + " 红 PT-8008TR", ["OEP102D"]),
    # MC4050DN 感光鼓
    ("光电通", DRUM + " 黑 D-405B-A", ["MC4050DN"]),

    # ---------------- 长城 GreatWall ----------------
    ("长城", "粉盒 黑 GMX-40BT-A", ["GMX-40B1A"]),
    ("长城", DRUM + " 黑 GMX-40BR-A", ["GMX-40B1A"]),
    ("长城", "粉盒 黑 GMX-23BU-A", ["GMX-23B1A", "GMX-24B1A"]),
    ("长城", DRUM + " 黑 GMX-23BR-A", ["GMX-23B1A", "GMX-24B1A"]),
    ("长城", DRUM + " 黑 GMX-75BR-A", ["GMX-75B1A"]),
    ("长城", "粉盒 四色 GMX-30CT-BA", ["GMX-30C1A", "GBD-C401", "C601"]),
    # A260PN/C260PN/A265PN/C265PN：鼓架 G301（约 12500 页）
    ("长城", "鼓架 黑 G301", ["A260PN", "C260PN", "A265PN", "C265PN"]),
    # A3 黑白/彩色复合机 M80xx / M60xx / M70xx / M90xx 系列
    ("长城", "粉盒 黑 F11A", ["M8028DN", "M8036DN", "M6028DN", "M6036DN", "M7028DN", "M7036DN", "M9028DN", "M9036DN"]),
    ("长城", "粉盒 黑 FC22", ["CM8030DN", "CM8036DN", "CM6030DN", "CM7030DN", "CM9030DN", "CM6036DN", "CM7036DN", "CM9036DN"]),
    # 一体式鼓组件（鼓粉一体）
    ("长城", DRUM + " 黑 GXP-MBU11", ["GXP-MC5-E"]),
    # 信创小机 GBD-KC10/KC11
    ("长城", "粉盒 黑 GBD-CBT10A", ["GBD-KC10", "GBD-KC11"]),

    # ---------------- 航天信息 Aisino（爱信诺） ----------------
    ("航天信息", "色带 80A-3", ["SK-820", "SK-820II", "SK-830", "TY-820", "TY-820II", "TY-1800", "TX-182", "UE-150",
                                "IP-6100K", "IP-6180K", "IP-6280K"]),
    ("航天信息", "色带 80A-8", ["SK-860", "SK-860II", "SK-880", "TY-6150", "TY-20E", "TX-186", "UE-160"]),
    ("航天信息", "色带 106A-1", ["SK-600", "SK-600II", "TY-600", "XY-600"]),
    ("航天信息", "色带 80A-2", ["SK-810", "SK-810II", "TY-810"]),
    ("航天信息", "色带 80A-7", ["TY-805", "UE-130", "AX-320"]),

    # ---------------- 汉光（中船汉光） ----------------
    ("汉光", "粉盒 黑 MT620", ["BMF6260", "BMF6300", "BMF6400", "BMF6450"]),
    ("汉光", "粉盒 黑 MT620A", ["BMF6260", "BMF6300", "BMF6400", "BMF6450"]),
    ("汉光", "粉盒 黑 MT620K", ["BMF6260", "BMF6300", "BMF6400", "BMF6450"]),
    ("汉光", "粉盒 黑 HG-TN5280K", ["BMFC5280", "BMFC5300", "BMFC5450", "BMFC5550", "HGFC5456", "HGFC5556"]),
    ("汉光", "粉盒 青 HG-TN5280C", ["BMFC5280", "BMFC5300", "BMFC5450", "BMFC5550", "HGFC5456", "HGFC5556"]),
    ("汉光", "粉盒 品红 HG-TN5280M", ["BMFC5280", "BMFC5300", "BMFC5450", "BMFC5550", "HGFC5456", "HGFC5556"]),
    ("汉光", "粉盒 黄 HG-TN5280Y", ["BMFC5280", "BMFC5300", "BMFC5450", "BMFC5550", "HGFC5456", "HGFC5556"]),

    # ---------------- 方正 Founder ----------------
    ("方正", "粉盒 黑 FT3230S", ["FR3225S", "FR3230S", "FR3225SP", "FR3230SP", "A3230S"]),
    ("方正", "粉盒 黑 FT3240S", ["FR3240", "FR3240S"]),
    ("方正", "粉盒 黑 FT3125", ["FR-3125", "FR-3125S"]),
    # FR6225C 彩机：四色碳粉 + 四色套鼓
    ("方正", "粉盒 黑 FT6225CK" + BAR + DRUM + " 黑 FP6225K", ["FR6225C"]),
    ("方正", "粉盒 青 FT6225CC" + BAR + DRUM + " 青 FP6225C", ["FR6225C"]),
    ("方正", "粉盒 品红 FT6225CM" + BAR + DRUM + " 品红 FP6225M", ["FR6225C"]),
    ("方正", "粉盒 黄 FT6225CY" + BAR + DRUM + " 黄 FP6225Y", ["FR6225C"]),
    # FR6230C/A6230C/FR6245C/FR6260C
    ("方正", "粉盒 黑 FT6230CK", ["FR6230C", "A6230C", "FR6245C", "FR6260C"]),
    ("方正", "粉盒 青 FT6230CC", ["FR6230C", "A6230C", "FR6245C", "FR6260C"]),
    ("方正", "粉盒 品红 FT6230CM", ["FR6230C", "A6230C", "FR6245C", "FR6260C"]),
    ("方正", "粉盒 黄 FT6230CY", ["FR6230C", "A6230C", "FR6245C", "FR6260C"]),
]


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    kept = [g for g in d["groups"] if g[0] not in BRANDS]
    removed = len(d["groups"]) - len(kept)
    for brand, name, models in GROUPS:
        kept.append([brand, name, ";".join(models)])

    d["groups"] = kept
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

    print("domestic_cn: -%d old, +%d new, groups=%d" % (removed, len(GROUPS), len(d["groups"])))


if __name__ == "__main__":
    main()
