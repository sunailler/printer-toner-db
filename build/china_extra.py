# -*- coding: utf-8 -*-
"""
中文市场补充层：在 build_db.py 生成的基础数据之上做两件事
1) 把厂商纯数字零件号换成国内好认、好买的中文型号（如 理光 842128 -> MP 2014C）
2) 补一批国内常见但出口目录里没有的机型（如 惠普 Color Laser 150a）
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
