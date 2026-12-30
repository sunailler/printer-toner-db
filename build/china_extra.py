# -*- coding: utf-8 -*-
"""
中文市场补充层：在 build_db.py 生成的基础数据之上做实三件事
1) 把厂商纯数字零件号换成国内好认、好买的中文型号（如 理光 842128 -> MP 2014C）
2) 补一批国内常见但出口目录里没有的机型（如 惠普 Color Laser 150a）
3) 补速印机（数码一体印刷机）的油墨与版纸：理想 / 理光 Priport / 基士得耶 / 得宝
"""
import json, re

# 厂商零件号 -> 中文市场型号
ALIAS = {
    ('惠普', 'W2080A'): '118A',
    ('惠普', 'W2081A'): '118A',
    ('惠普', 'W2082A'): '118A',
    ('惠普', 'W2083A'): '118A',
    ('惠普', 'W1132A'): '132A',
    ('理光', '842128/842129'): 'MP 2014C',
    ('理光', '842135/842136'): 'MP 2014C',
    ('理光', 'MP2014/842128'): 'MP 2014C',
}

# 国内常见机型补齐
CURATED = [
    ('惠普', '118A', ['Color Laser 150a', 'Color Laser 150w', 'Color Laser 150nw',
                      'Color Laser MFP 178nw', 'Color Laser MFP 179fnw']),
    ('惠普', '132A', ['Color Laser 150a', 'Color Laser 150w', 'Color Laser 150nw',
                      'Color Laser MFP 178nw', 'Color Laser MFP 179fnw']),
    ('理光', 'MP 2014C', ['MP 2014', 'MP 2014D', 'MP 2014AD',
                         'M2700', 'M2701', 'M2702',
                         'IM 2700', 'IM 2701', 'IM 2702']),

    # ---- 速印机（数码一体印刷机）：油墨 + 版纸 ----
    # 理想 RISO（来源：理想中国官网机型页、政府采购网耗材参数页）
    ('理想', 'S-7220C', ['CV1200', 'CV1850', 'CV1855', 'CV1860', 'CV1865']),
    ('理想', 'S-7040C', ['CV1200', 'CV1850', 'CV1855', 'CV1860', 'CV1865']),
    ('理想', 'S-8113C', ['SV5231C', 'SV5233C', 'SV5234C', 'SV5250C', 'SV5330C',
                        'SV5351C', 'SV5353C', 'SV5354C', 'SV9350C', 'V9350C']),
    ('理想', 'S-6930C', ['SF5234C', 'SF5354C']),
    ('理想', 'S-8134C', ['SF9390C', 'SV9690C']),
    ('理想', 'S-8140C', ['SF9390C', 'SV9690C']),
    # 理光 Priport / DD / DX
    ('理光', '黑油墨501型', ['DD5451C', 'DD5441C']),
    ('理光', 'A3版纸501型', ['DD5451C', 'DD5441C']),
    ('理光', 'DD黑油墨500', ['DD5450', 'DD5440', 'DD5550', 'DD5650']),
    ('理光', 'JP-14C', ['DX3440', 'DX3444']),
    ('理光', 'DX2432', ['DX2430', 'DX2432', 'DD2433']),
    ('理光', 'HQ-40', ['DX4443', 'DX4445', 'DX4446', 'DD4440', 'DD4450C', 'DD4450P']),
    # 基士得耶 Gestetner
    ('基士得耶', 'CPT11', ['CP6401', 'CP6402', 'CP6403', 'CP6254P', 'CP6450', 'CP6451',
                          'CP6452', 'CP6453', 'CP6454', 'CP6455']),
    ('基士得耶', 'CP6301', ['CP6201C', 'CP6202C', 'CP6301C']),
    # 得宝 DUPLO（来源：DUPLO 山东官网耗材页）
    ('得宝', 'DE84', ['DP-E1200', 'DP-E1205']),
    ('得宝', 'DE84R', ['DP-E1200Z']),
    ('得宝', 'K84', ['DP-K5200', 'DP-K5205', 'DP-K5500', 'DP-K5505', 'DP-K7205', 'DP-K7505']),
    ('得宝', 'K84R', ['DP-K5200Z', 'DP-K5500Z']),
    ('得宝', 'K84SP', ['DP-K8505']),
    ('得宝', '514', ['DP2050', 'DP3100', 'DP3300', 'DP31S', 'DP31E', 'DP33S', 'DP33E',
                     'DP23S', 'DP24S']),
    ('得宝', 'DP671', ['DP670', 'DP671', 'DP672', 'DP673']),
    ('得宝', 'DP871', ['DP871', 'DP872', 'DP873']),
]


def main():
    d = json.load(open('data.json', encoding='utf-8'))
    data = {}
    for b, c, ms in d['groups']:
        data.setdefault((b, c), set()).update(x for x in ms.split(';') if x)

    for (b, c), dst in ALIAS.items():
        if (b, c) in data:
            data.setdefault((b, dst), set()).update(data.pop((b, c)))

    for b, c, ms in CURATED:
        data.setdefault((b, c), set()).update(ms)

    groups = []
    for (b, c), ms in data.items():
        ordered = sorted(ms, key=lambda x: (len(x), x))
        groups.append([b, c, ';'.join(ordered)])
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
    meta['groups'] = len(groups)
    meta['pairs'] = pairs
    meta['models'] = models
    json.dump(meta, open('meta.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))

    print('china_extra: groups %d pairs %d models %d version %s'
          % (len(groups), pairs, models, meta.get('version')))


if __name__ == '__main__':
    main()
