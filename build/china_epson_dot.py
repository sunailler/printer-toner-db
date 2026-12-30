# -*- coding: utf-8 -*-
"""爱普生针式打印机（点阵机）色带补录（在 china_more 之前跑）。
来源：爱普生中国官网耗材页、京东爱普生自营旗舰店色带适用机型、
纳思达云商/苏宁商品页、ZOL 色带参数页。
只往 data.json 注入条目，归一化与 CSV 输出仍由 china_more 完成。
"""
import json

SMALL = ['LQ-610K', 'LQ-615K', 'LQ-630K', 'LQ-635K', 'LQ-730K',
         'LQ-80KF', 'LQ-80KFII', 'LQ-82KF']
SMALL2 = ['LQ-610KII', 'LQ-615KII', 'LQ-630KII', 'LQ-635KII', 'LQ-730KII',
          'LQ-735K', 'LQ-735KII']
BIG690 = ['LQ-675KT', 'LQ-680KII', 'LQ-690K', 'LQ-106KF', 'LQ-2680K']
L1900 = ['LQ-1600KIII+', 'LQ-1600K3+', 'LQ-1600KIV+', 'LQ-1600K4+',
         'LQ-1600KII+', 'LQ-1900KII', 'LQ-1900K2+', 'LQ-1900KIIH',
         'LQ-1900K2H', 'LQ-1900KII+', 'LQ-2600K']
K3H = ['LQ-1600KIIIH', 'LQ-1600K3H', 'LQ-136KW']
K4H = ['LQ-1600KIIIH', 'LQ-1600KIVH', 'LQ-136KW', 'LQ-136KWII']
L590 = ['LQ-590K', 'LQ-595K', 'LQ-590KII', 'LQ-595KII']
L300 = ['LQ-300K+II', 'LQ-305KT', 'LQ-305KTII', 'LQ-580K+']

MORE = [
    ('爱普生', '色带 S015290', SMALL),
    ('爱普生', '色带 S015583', SMALL2),
    ('爱普生', '色带芯 S010076', ['LQ-630K', 'LQ-635K', 'LQ-730K', 'LQ-630']),
    ('爱普生', '色带 S015555', BIG690),
    ('爱普生', '色带芯 S010079', BIG690),
    ('爱普生', '色带 S015016', ['LQ-660K', 'LQ-670K', 'LQ-670K+T', 'LQ-680K',
                             'LQ-680K Pro', 'LQ-680KPro']),
    ('爱普生', '色带 S015086', L1900),
    ('爱普生', '色带 S015336', K3H),
    ('爱普生', '色带 S015588', K4H),
    ('爱普生', '色带 S015337', L590),
    ('爱普生', '色带芯 S010085', L590),
    ('爱普生', '色带 S015509', L300),
    ('爱普生', '色带芯 S010067', L300),
    ('爱普生', '色带 S015339', ['PLQ-20K', 'PLQ-20K增强版', 'LQ-90KP']),
    ('爱普生', '色带 S015630', ['LQ-790K', 'LQ-790KII']),
    ('爱普生', '色带 S015022', ['LQ-1600K', 'LQ-1600KII', 'LQ-1800K']),
    ('爱普生', '色带 S015587', ['DLQ-3000', 'DLQ-3000+', 'DLQ-3500']),
    ('爱普生', '色带 S015066', ['DLQ-3000K']),
]


def main():
    d = json.load(open('data.json', encoding='utf-8'))
    idx = {(g[0], g[1]): g for g in d['groups']}
    for b, c, ms in MORE:
        g = idx.get((b, c))
        if g is None:
            g = [b, c, '']
            d['groups'].append(g)
            idx[(b, c)] = g
        cur = [x for x in g[2].split(';') if x]
        for m in ms:
            if m not in cur:
                cur.append(m)
        g[2] = ';'.join(cur)
    d['groups'].sort(key=lambda g: (g[0], g[1]))
    json.dump(d, open('data.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('china_epson_dot: injected %d consumables' % len(MORE))


if __name__ == '__main__':
    main()
