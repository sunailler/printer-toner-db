#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""兄弟 FAX-2890 / FAX-2990 传真机补耗材（鼓粉分离：粉盒 + 硒鼓）。

兄弟（中国）FAX-2890 页面与 FAX-2890／2990／MFC-7290 快速安装指南写明：
  标准墨粉盒 TN-2215（约 1,200 页）
  高容量墨粉盒 TN-2225（约 2,600 页）
  硒鼓单元 DR-2250（约 12,000 页，随机附带）
同平台机型：HL-2240／HL-2240D／HL-2250DN、DCP-7057／7060D、MFC-7290／7360／7470D／7860DN、
FAX-2890／FAX-2990（同一套耗材）。

原库的「粉盒 TN-2215」只挂了 7 台、没有 FAX-2890／2990，「硒鼓 DR-2250」只有 2 台，
高容量 TN-2225 整条缺失，搜 2890 是空的。

注意：本脚本排在 china_name.py 之后，按型号片段匹配，不依赖「粉盒 」「硒鼓 」前缀。
幂等：机型已在组里就跳过；组不存在才新建。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")
BRAND = "兄弟"

FAMILY = ["HL-2240", "HL-2240D", "HL-2250DN", "DCP-7057", "DCP-7060D",
          "MFC-7290", "MFC-7360", "MFC-7470D", "MFC-7860DN",
          "FAX-2890", "FAX-2990"]

# 型号片段 -> 不存在时新建的组名
TARGETS = [
    ("TN-2215", "粉盒 TN-2215"),      # 标准墨粉盒 1,200 页
    ("DR-2250", "硒鼓 DR-2250"),      # 硒鼓单元 12,000 页
    ("TN-2225", "粉盒 TN-2225"),      # 高容量 2,600 页（原库缺失，新增）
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

    for key, newname in TARGETS:
        hit = [g for g in G if g[0] == BRAND and key in g[1]]
        if not hit:
            G.append([BRAND, newname, ";".join(FAMILY)])
            created += 1
            continue
        for g in hit:
            cur = [m for m in g[2].split(";") if m]
            for m in FAMILY:
                if m not in cur:
                    cur.append(m)
                    added += 1
            g[2] = ";".join(cur)

    save(d)
    print("brother fax2890: created=%d added_models=%d groups=%d"
          % (created, added, len(G)))
    for key, _ in TARGETS:
        for g in G:
            if g[0] == BRAND and key in g[1]:
                print("  %s | %s" % (g[1], g[2]))


if __name__ == "__main__":
    main()
