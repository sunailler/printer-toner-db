# -*- coding: utf-8 -*-
"""
第二轮中文市场补充（在 china_extra 之后跑）：
1) 惠普 88A 适用机型补全，惠普 OEM 零件号并入国内叫法（CC388A→88A 等）
2) 惠普机型名去 LaserJet 前缀，同型号重复合并；名称里的换行清理
3) 理光 M2810／M C 系列／IM C 系列粉盒、佳能 GI-890、联想 LT201／LD201
4) 速印机：理想 RZ／RV、理光 DD2434C／DD3345C、佳文 Cavon（油墨＋版纸）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from china_extra import merge_drum_toner  # noqa: E402

MORE = [
    # ---- 惠普 88A（CC388A）：按电商详情页适用机型补全（京东 88A 硒鼓 商品参数）----
    ('惠普', '88A', ['M1136', 'M126a', 'M126nw', 'M128fn', 'M128fp', 'M128fw',
                    'M1213nf', 'M1216nfh', 'M1218nfs', 'M1219nf', 'M1139',
                    'M202n', 'M202dw', 'M226dn', 'M226dw',
                    'P1007', 'P1008', 'P1106', 'P1108']),

    # ---- 理光 M 系列 A3 黑白复合机（来源：理光中国 M 2810N 产品页「耗材：碳粉 M 2810／M 2810H」）----
    ('理光', '粉盒 M2810', ['M2310N', 'M2510', 'M2810', 'M2810N', 'M 2810', 'M 2810N']),
    ('理光', '粉盒 M2810H', ['M2310N', 'M2510', 'M2810', 'M2810N', 'M 2810', 'M 2810N']),

    # ---- 佳能加墨式（来源：佳能中国 G3800 规格页、佳能官方商城 GI-890 适用机型）----
    ('佳能', 'GI-890', ['G1800', 'G1810', 'G2800', 'G2810', 'G3800', 'G3810',
                        'G3812', 'G4800', 'G4810']),

    # ---- 联想睿省系列（来源：联想商城 LT201／LD201 适用机型，鼓粉分离）----
    ('联想', 'LT201', ['S1801', 'LJ2205', 'LJ2206W', 'M1851', 'M7206', 'M7206W',
                       'M7216NWA', 'M7255F', 'M7256WHF', 'F2081']),
    ('联想', 'LD201', ['S1801', 'LJ2205', 'LJ2206W', 'M1851', 'M7206', 'M7206W',
                       'M7216NWA', 'M7255F', 'M7256WHF', 'F2081']),

    # ---- 理想 RZ／RV：油墨与版纸（来源：速印机耗材型号对照表、上海政采版纸／油墨合同）----
    ('理想', 'S-4249C', ['RZ230C', 'RZ230CN', 'RV2450', 'RV2460', 'RV2490']),
    ('理想', 'S-4252', ['RZ230C', 'RZ230CN', 'RV2450', 'RV2460', 'RV2490']),
    ('理想', 'S-4363V', ['RZ370C', 'RZ370CN', 'RV3660C', 'RV5690', 'RV7690']),
    ('理想', 'S-2632V', ['MV7690', 'CV1860', 'CV1850']),
    ('理想', 'S-4841V', ['MV7690', 'CV1860', 'CV1850']),
    ('理想', 'S-8133C', ['SV5231C', 'SV5233C', 'SV5234C', 'SV5250C', 'SV5330C',
                        'SV5351C', 'SV5353C', 'SV5354C', 'SV9350C',
                        'SF5234C', 'SF5354C', 'SF9390C', 'SV9690C']),

    # ---- 理光 A3 彩色复合机 M C 系列（来源：理光中国 M C2501 产品页耗材清单 M C2001／H／L）----
    ('理光', '墨粉 M C2001', ['M C2000', 'MC2000', 'M C2000ew', 'MC2000EW', 'M C2001', 'MC2001',
                             'M C2500', 'MC2500', 'M C2501', 'MC2501']),
    ('理光', '墨粉 M C2001H', ['M C2000', 'MC2000', 'M C2000ew', 'MC2000EW', 'M C2001', 'MC2001',
                              'M C2500', 'MC2500', 'M C2501', 'MC2501']),
    ('理光', '墨粉 M C2001L', ['M C2000', 'MC2000', 'M C2000ew', 'MC2000EW', 'M C2500', 'MC2500',
                              'M C2501', 'MC2501']),
    # ---- 理光 IM C 系列彩色复合机（来源：理光中国耗材防伪页 IMC6000 系列、兼容厂商对照表）----
    ('理光', '墨粉 IM C6000', ['IM C6000', 'IMC6000', 'IM C5500', 'IMC5500']),
    ('理光', '墨粉 IM C8000', ['IM C8000', 'IMC8000', 'IM C6500', 'IMC6500']),

    # ---- 理光数码印刷机（速印机）油墨与版纸（来源：理光中国 DD 2434C 规格页、DD3345C 参数）----
    ('理光', '油墨 2434型', ['DD2434C']),
    ('理光', '版纸 2434型', ['DD2434C']),
    ('理光', '油墨 3345型', ['DD3345C']),
    ('理光', '版纸 3345型', ['DD3345C']),

    # ---- 佳文 Cavon：油墨＋版纸（来源：油墨版纸网 C-423／C-323 适用机型）----
    ('佳文', 'C-423', ['VC676C', 'VC686C', 'VC770C', 'VC772C', 'VC776C',
                      'VC765T', 'VC795T']),
    ('佳文', 'C-41GB', ['VC676C', 'VC686C', 'VC770C', 'VC772C', 'VC776C',
                       'VC765T', 'VC795T']),
    ('佳文', 'C-423S', ['VC676CS', 'VC686CS', 'VC772CS', 'VC776CS',
                       'VC765TS', 'VC795TS']),
    ('佳文', 'C-41GBS', ['VC676CS', 'VC686CS', 'VC772CS', 'VC776CS',
                        'VC765TS', 'VC795TS']),
    ('佳文', 'C-323', ['CN326', 'CN336', 'CN526', 'CN536', 'CN625', 'CN636']),
    ('佳文', 'C-32GB', ['CN326', 'CN336', 'CN526', 'CN536', 'CN625', 'CN636']),
]

HP_OEM_ALIAS = {
    'CC388A': '88A',
    'Q2612A': '12A',
    'CF218A': '18A',
    'CF230A': '30A',
    'CF232A': '32A',
    'W1110A': '110A',
    'W1132A': '132A',
    'W2080A': '118A',
    'W2081A': '118A',
    'W2082A': '118A',
    'W2083A': '118A',
}

HP_PREFIXES = ('HP LaserJet Pro ', 'HP LaserJet ', 'LaserJet Pro ', 'LaserJet ', 'HP ')


def norm_model(brand, m):
    """惠普机型去掉 LaserJet 前缀，型号更干净，也便于按数字模糊搜。"""
    if brand == '惠普':
        for p in HP_PREFIXES:
            if m.upper().startswith(p.upper()):
                return m[len(p):].strip()
    return m


def dedup_ci(models):
    best = {}
    for m in models:
        k = m.upper().replace(' ', '')
        if k not in best or len(m) < len(best[k]):
            best[k] = m
    return set(best.values())


def main():
    d = json.load(open('data.json', encoding='utf-8'))
    data = {}
    for b, c, ms in d['groups']:
        data.setdefault((b, c), set()).update(x for x in ms.split(';') if x)

    # 清理名称里的换行/多余空白
    cleaned = {}
    for (b, c), ms in data.items():
        cn = ' '.join(str(c).split())
        cleaned.setdefault((b, cn), set()).update(ms)
    data = cleaned

    for b, c, ms in MORE:
        data.setdefault((b, c), set()).update(ms)

    # 惠普硒鼓：OEM 零件号并到国内通用叫法，避免同一耗材出现两条
    for oem, cn in HP_OEM_ALIAS.items():
        src = data.pop(('惠普', oem), None)
        if src:
            data.setdefault(('惠普', cn), set()).update(src)

    merge_drum_toner(data)

    # 机型名归一：去 LaserJet 前缀 + 大小写/空格重复合并
    normalized = {}
    for (b, c), ms in data.items():
        normalized[(b, c)] = dedup_ci([norm_model(b, m) for m in ms])
    data = normalized

    groups = []
    for (b, c), ms in data.items():
        groups.append([b, c, ';'.join(sorted(ms, key=lambda x: (len(x), x)))])
    groups.sort(key=lambda g: (g[0], g[1]))

    pairs = sum(len(g[2].split(';')) for g in groups)
    models = len({m for g in groups for m in g[2].split(';')})

    d['groups'] = groups
    json.dump(d, open('data.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))

    lines = ['\ufeff品牌,机型,耗材型号']
    for b, c, ms in groups:
        for m in ms.split(';'):
            lines.append('%s,%s,%s' % (b, m, c))
    open('printer-toner.csv', 'w', encoding='utf-8').write('\n'.join(lines))

    meta = json.load(open('meta.json', encoding='utf-8'))
    meta['version'] = d.get('version', meta.get('version'))
    meta['groups'] = len(groups)
    meta['pairs'] = pairs
    meta['models'] = models
    json.dump(meta, open('meta.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))

    print('china_more: total %d groups %d pairs %d models, version %s'
          % (len(groups), pairs, models, meta.get('version')))


if __name__ == '__main__':
    main()
