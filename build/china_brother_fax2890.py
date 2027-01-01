#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""兄弟 China 机型补耗材：FAX-2890/2990 传真机 + 智印系列 DCP-L25xx/L26xx（TN-2520 平台）。

一、FAX-2890 / FAX-2990（鼓粉分离）
兄弟（中国）FAX-2890 页面与 FAX-2890／2990／MFC-7290 快速安装指南写明：
  标准墨粉盒 TN-2215（约 1,200 页）
  高容量墨粉盒 TN-2225（约 2,600 页）
  硒鼓单元 DR-2250（约 12,000 页，随机附带）
同平台机型：HL-2240／HL-2240D／HL-2250DN、DCP-7057／7060D、MFC-7290／7360／7470D／7860DN、
FAX-2890／FAX-2990（同一套耗材）。

二、智印系列 DCP-L2508DW / L2518DW / L2548DW / L2628DW / L2648DW
来源：兄弟(中国)耗材信息文档 CHN-FP2388-11（一份文档覆盖上述五台，鼓粉分离）；
官网 DCP-L2628DW、DCP-L2648DW 产品页（随机墨粉 3,000 页、硒鼓 15,000 页）；
政府采购框架协议合同主要技术参数：耗材型号 TN-2520 / TN-2520XL / DR-2520。
  粉盒 TN-2520     标准容量，约 1,200 页
  粉盒 TN-2520XL   大容量，约 3,000 页
  硒鼓 DR-2520     鼓架（不含粉），约 15,000 页

注意：本脚本排在 china_name.py 之后，按型号片段匹配，不依赖「粉盒 」「硒鼓 」前缀。
幂等：机型已在组里就跳过；组不存在才新建。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
BRAND = "兄弟"

FAX_FAMILY = ["HL-2240", "HL-2240D", "HL-2250DN", "DCP-7057", "DCP-7060D",
              "MFC-7290", "MFC-7360", "MFC-7470D", "MFC-7860DN",
              "FAX-2890", "FAX-2990"]

L2500_FAMILY = ["DCP-L2508DW", "DCP-L2518DW", "DCP-L2548DW",
                "DCP-L2628DW", "DCP-L2648DW"]

# 型号片段 -> (不存在时新建的组名, 机型表)
TARGETS = [
    ("TN-2215", "粉盒 TN-2215", FAX_FAMILY),        # 标准墨粉盒 1,200 页
    ("DR-2250", "硒鼓 DR-2250", FAX_FAMILY),        # 硒鼓单元 12,000 页
    ("TN-2225", "粉盒 TN-2225", FAX_FAMILY),        # 高容量 2,600 页（原库缺失，新增）
    ("TN-2520XL", "粉盒 TN-2520XL", L2500_FAMILY),  # 智印系列大容量 3,000 页
    ("TN-2520", "粉盒 TN-2520", L2500_FAMILY),      # 智印系列标准容量 1,200 页
    ("DR-2520", "硒鼓 DR-2520", L2500_FAMILY),      # 智印系列鼓架 15,000 页
]


def load():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(d):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def main():
    d = load()
    G = d["groups"]
    added = 0
    created = 0

    def match(key, newname):
        # 精确到型号结尾，避免 TN-2520 把 TN-2520XL 也匹配进来
        return [g for g in G if g[0] == BRAND
                and (str(g[1]).strip() == newname or str(g[1]).strip().endswith(" " + key))]

    for key, newname, family in TARGETS:
        hit = match(key, newname)
        if not hit:
            G.append([BRAND, newname, ";".join(family)])
            created += 1
            continue
        for g in hit:
            cur = [m for m in g[2].split(";") if m]
            for m in family:
                if m not in cur:
                    cur.append(m)
                    added += 1
            g[2] = ";".join(cur)

    save(d)
    print("brother fix: created=%d added_models=%d groups=%d"
          % (created, added, len(G)))
    seen = set()
    for key, newname, _f in TARGETS:
        for g in match(key, newname):
            if g[1] in seen:
                continue
            seen.add(g[1])
            print("  %s | %s" % (g[1], g[2]))


if __name__ == "__main__":
    main()
