# -*- coding: utf-8 -*-
"""查漏补缺（第二批）：京东在售针式机/墨仓机/复印机耗材补录。
在 china_jd_fix.py 之后运行，同样可重复执行。
"""
import json, re, collections

def N(s): return re.sub(r'[\s\-_.·/\\()（）\[\]【】、，,。:：;；\'"]', '', str(s)).upper()

ADD_MODELS = [
    # 惠普 16A（Q7516A）：5200LX 系列
    ('惠普', r'^粉盒 黑 Q7516A$', '5200LX'),
    # 惠普 222A 系列（W2220A~W2223A / X）：Color LaserJet Pro MFP 3388sdw
    ('惠普', r'^粉盒 .* W222[0-3][AX]$', '3388sdw'),
    # 奔图 TL-2302H：P1/P2、M1/M2 系列
    ('奔图', r'^粉盒 黑 TL-2302H$', 'P1;P1lite;P1 Lite;M1;M1lite;M1 Lite;BM2302;BM2310;BM2312NW;BP2301'),
]

NEW_GROUPS = [
    # 兄弟 8540 / 5580 系列
    ('兄弟', '粉盒 黑 TN-3485', 'MFC-8530DN;MFC-8535DN;MFC-8540DN;HL-5580D;HL-5585D;HL-5590DN;HL-5595DN'),
    ('兄弟', '硒鼓 DR-3485', 'MFC-8530DN;MFC-8535DN;MFC-8540DN;HL-5580D;HL-5585D;HL-5590DN;HL-5595DN'),
    # 爱普生 墨仓式墨水
    ('爱普生', '墨水 057', 'L8058;L8050;L18058;L18050'),
    ('爱普生', '墨水 013', 'L8168;L8188'),
    ('爱普生', '墨水 014', 'L8168;L8188'),
    # 映美针式机色带
    ('映美', '色带 JMR101', 'KY-540;FP-530K;FP-530K+;FP-530KII;FP-580K;FP-580KII;TP-590K'),
    ('映美', '色带 JMR118', 'FP-570K;FP-570KII;FP-570KPro;FP-570KIIPro;FP-730K;FP-830K;打单1号'),
    ('映美', '色带 JMR130', 'FP-538K;FP-530KIII;FP-530KIII+;FP-530K++;FP-630K+;FP-620K+;FP-612K;FP-312K;发票1号;发票2号'),
    ('映美', '色带 JMR126', 'FP-630K;FP-620K;TP-635K+'),
    ('映美', '色带 JMR125', 'FP-630KII;FP-680K;FP-680K Pro'),
    ('映美', '色带 JMR119', 'FP-660K+;FP-700K+;FP-700K;FP-770K;FP-760K'),
    ('映美', '色带 JMR120', 'LQ-660K;LQ-660K+;LQ-660KII;LQ-720K;TP-600K;RP-600'),
    # 得实针式机色带
    ('得实', '色带 80D-8', 'DS-1920;DS-1930;DS-1930Pro;DS-2130;DS-2600H;DS-300II;DS-600pro;DS-620II;'
                         'DS-650Pro;DS-670;AR-570;AR-580P;AR-550II;AR-615K;AR-630K;SK860;TY-6150'),
    ('得实', '色带 80D-3', 'DS-2600II;DS-300;DS-610;DS-610II;DS-620D;DS-650;DS-1100II;DS-1860;DS-7120;'
                         'DS-1000;AR-500II;AR-550;AR-650II;AR-580II;AR-300K'),
]

def main():
    d = json.load(open('data.json', encoding='utf-8'))
    gs = d['groups']
    stat = collections.Counter()

    for brand, pat, models in ADD_MODELS:
        rx = re.compile(pat)
        add = [m.strip() for m in models.split(';') if m.strip()]
        hit = [g for g in gs if g[0] == brand and rx.match(g[1])]
        if not hit:
            stat['未找到组'] += 1
            continue
        for g in hit:
            cur = [m.strip() for m in g[2].split(';') if m.strip()]
            seen = {N(m) for m in cur}
            new = [m for m in add if N(m) not in seen]
            if new:
                g[2] = ';'.join(cur + new)
                stat['补机型'] += len(new)

    index = {(g[0], N(g[1])): g for g in gs}
    for brand, name, models in NEW_GROUPS:
        add = [m.strip() for m in models.split(';') if m.strip()]
        g = index.get((brand, N(name)))
        if g is None:
            gs.append([brand, name, ';'.join(add)])
            index[(brand, N(name))] = gs[-1]
            stat['新建条目'] += 1
        else:
            cur = [m.strip() for m in g[2].split(';') if m.strip()]
            seen = {N(m) for m in cur}
            new = [m for m in add if N(m) not in seen]
            if new:
                g[2] = ';'.join(cur + new)
                stat['补机型'] += len(new)

    if stat:
        d['version'] = int(d.get('version', 0)) + 1
    json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('china_jd_fix2:', dict(stat), 'version', d.get('version'))

if __name__ == '__main__':
    main()
