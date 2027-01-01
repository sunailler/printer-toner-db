#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""理光 DD/DX 数码印刷机（速印机）耗材全系逐台核对。

核对来源：理光中国官网各机型产品页「耗材及选购件」栏（DD 2433C / 2434C / 2435C /
3344C / 3345C / 5441C / 5451C / 5442C / 5452C）+ 日本理光 DD 5650/5550/5451/5441、
DD 5450/5440 消耗品对照表；DX3440/DX3444、DD4450 系的版纸编号取自理光代理与政府采购
商品页（JP-14MC、HQ-40LC）。

官网页写明的对照：
  DD2433C  版纸 DX2430MC 型 B4（50m/卷）、黑油墨 DX3442C（500ml）、
           彩色油墨 2 型（官方列在耗材栏，但彩印要另买 20 型彩色印筒，机器本身是黑白机）
  DD2434C  B4版纸2434型（96m/卷）、黑油墨2434型、红油墨2434型（600ml）
  DD2435C  B4版纸2435型、黑油墨2435型
  DD3344C  版纸 DX3443MC（100m/卷）、黑油墨 DX3443C（500cc）、
           彩色油墨 2 型（同上，需选配彩色印筒）
  DD3345C  B4版纸3345型（96m/卷）、黑油墨3345型、红油墨3345型
  5441/5451/5550/5650（含 Hc）：501 型——B4版纸501型→5441，A3版纸501型→5451/5550/5650；
           油墨501型→5441/5451/5550/5650
  5440/5450：500 型——B4版纸500型→5440，A3版纸500型→5450/5451/5550；
           黑油墨500型→5440/5450/5441/5451/5550（5650 只能用 501 型）
  5442/5452（含 Hc）：502 型——B4版纸502型→5442，A3版纸502型→5452，
           黑/红油墨502型→5442/5442Hc/5452/5452Hc
  DD4440 系（B4）：油墨 HQ-40C、版纸 HQ-35MC（110m）
  DD4450 系 / DX4542-4545 / JP4510P（A3）：油墨 HQ-40C、版纸 HQ-40LC（110m）
  DX3440/DX3444：油墨 JP-14C、版纸 JP-14MC（100m）

同时纠正原库的机型范围错误：
  ·「A3版纸501型」原来同时挂 DD5441C —— 5441 是 B4 机，应为 B4版纸501型
  ·「DD B4版纸500 / DD黑油墨500」原来一股脑挂 5440/5450/5550/5650 —— 5650 不吃 500 型
  ·「DX2432」「DX2430 版纸」是 china_extra 早期把耗材编号当机型造出来的条目，整条删掉
（注意：理光 DX 开头的型号里也有整机，如 DX4443/DX4445，所以只精确剔除
 DX2430 / DX2430C / DX2432 / DX2432C 这四个编号）。

幂等：全部按「品牌 + 精确组名」整份覆盖机型串，重跑结果不变。
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")

BRAND = "理光"
KST = "基士得耶"

# 被当成机型的耗材编号（只精确剔除这四个，DX4443 这类整机不能动）
NOT_MODELS = {"DX2430", "DX2430C", "DX2432", "DX2432C"}

# 纯改名：旧名 -> 新名
RENAME = {"黑油墨501型": "油墨 501型"}

# 错条目直接删（随后由 UPSERT 建正确条目）
DELETE = [
    (BRAND, "彩色油墨 2型"),
    (BRAND, "A3版纸501型"),
    (BRAND, "DD B4版纸500"),
    (BRAND, "DD黑油墨500"),
    (BRAND, "DX2432"),
    (BRAND, "DX2430 版纸"),
]

_HQ40 = ("DD4440;DD4440C;DD4440PC;DD4450C;DD4450P;DD4450PC;DX4443;DX4443CP;DX4445;"
         "DX4446;DX4446C;DX4446CP;DX4542C;DX4542CP;DX4543CP;DX4544C;DX4544CP;DX4545CP;JP4510P")
_HQ35 = ("DD4440;DD4440C;DD4440PC;DX4443;DX4443CP;DX4445;DX4446;DX4446C;DX4446CP")
_HQ40LC = ("DD4450C;DD4450P;DD4450PC;DX4542C;DX4542CP;DX4543CP;DX4544C;DX4544CP;"
           "DX4545CP;JP4510P")
_5442 = "DD5442C;DD5442Hc;DD5452C;DD5452Hc"

# 品牌, 组名, 机型串（组已存在则整份覆盖）
UPSERT = [
    (BRAND, "油墨 DX3442C", "DD2433;DD2433C"),
    (BRAND, "版纸 DX2430MC / DX2430C", "DD2433;DD2433C"),
    (BRAND, "彩色油墨 2型（选配 20 型彩色印筒）", "DD2433C;DD3344C"),

    (BRAND, "版纸 2434型", "DD2434C"),
    (BRAND, "油墨 2434型", "DD2434C"),
    (BRAND, "红油墨 2434型", "DD2434C"),
    (BRAND, "版纸 2435型", "DD2435C"),
    (BRAND, "油墨 2435型", "DD2435C"),
    (BRAND, "版纸 DX3443MC", "DD3344C"),
    (BRAND, "油墨 DX3443C", "DD3344C"),
    (BRAND, "版纸 3345型", "DD3345C"),
    (BRAND, "油墨 3345型", "DD3345C"),
    (BRAND, "红油墨 3345型", "DD3345C"),

    (BRAND, "版纸 JP-14MC", "DX3440;DX3444"),
    (BRAND, "油墨 JP-14C", "DX3440;DX3444"),
    (BRAND, "版纸 HQ-35MC", _HQ35),
    (BRAND, "油墨 HQ-40C", _HQ40),
    (BRAND, "版纸 HQ-40LC（A3）", _HQ40LC),

    (BRAND, "版纸 500型（B4）", "DD5440C;DD5440"),
    (BRAND, "版纸 500型（A3）", "DD5450C;DD5450;DD5451C;DD5550"),
    (BRAND, "油墨 500型", "DD5440C;DD5440;DD5450C;DD5450;DD5441C;DD5451C;DD5550"),
    (BRAND, "版纸 501型（B4）", "DD5441C;DD5441Hc"),
    (BRAND, "版纸 501型（A3）", "DD5451C;DD5451Hc;DD5550;DD5650"),
    (BRAND, "油墨 501型", "DD5441C;DD5441Hc;DD5451C;DD5451Hc;DD5550;DD5650"),
    (BRAND, "版纸 502型（B4）", "DD5442C;DD5442Hc"),
    (BRAND, "版纸 502型（A3）", "DD5452C;DD5452Hc"),
    (BRAND, "油墨 502型", _5442),
    (BRAND, "红油墨 502型", _5442),

    (KST, "版纸 G11", "CP6450;CP6451;CP6452;CP6453;CP6454;CP6455;CP6254P"),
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
    dropped = renamed = deleted = created = rewritten = 0

    # 1) 剔除被当成机型的耗材编号
    for g in G:
        if g[0] != BRAND:
            continue
        cur = [m for m in str(g[2]).split(";") if m]
        keep = [m for m in cur if m.strip() not in NOT_MODELS]
        dropped += len(cur) - len(keep)
        g[2] = ";".join(keep)

    # 2) 改名
    for g in G:
        old = str(g[1]).strip()
        if g[0] == BRAND and old in RENAME:
            g[1] = RENAME[old]
            renamed += 1

    # 3) 删错条目
    for b, name in DELETE:
        before = len(G)
        G[:] = [g for g in G if not (g[0] == b and str(g[1]).strip() == name)]
        deleted += before - len(G)

    # 4) 整份覆盖 / 新建
    for b, name, ms in UPSERT:
        hit = [g for g in G if g[0] == b and str(g[1]).strip() == name]
        if hit:
            g = hit[0]
            if g[2] != ms:
                g[2] = ms
                rewritten += 1
        else:
            G.append([b, name, ms])
            created += 1

    # 5) 同品牌重名合并（保险）
    seen, out = {}, []
    for g in G:
        key = (g[0], str(g[1]).strip())
        if key in seen:
            cur = [m for m in str(seen[key][2]).split(";") if m]
            for m in str(g[2]).split(";"):
                if m and m not in cur:
                    cur.append(m)
            seen[key][2] = ";".join(cur)
            continue
        seen[key] = g
        out.append(g)
    G[:] = out

    save(d)
    print("ricoh dd audit: dropped=%d renamed=%d deleted=%d created=%d rewritten=%d groups=%d"
          % (dropped, renamed, deleted, created, rewritten, len(G)))
    for g in G:
        if g[0] == BRAND and ("版纸" in g[1] or "油墨" in g[1]):
            print("  %s | %s" % (g[1], g[2]))
        if g[0] == KST and "G11" in g[1]:
            print("  %s | %s | %s" % (g[0], g[1], g[2]))


if __name__ == "__main__":
    main()
