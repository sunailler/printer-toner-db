# -*- coding: utf-8 -*-
"""惠普耗材纠偏（在 china_more 之前跑）：
1) A3 复合机（三星平台 M433/436/437/438/439/M42523）粉盒与成像鼓：
   M436：56A(CF256A)/56X(CF256X) + 57A(CF257A)；M437/M439：1333A/1333X + 57A；
   M438：1335A/1335X；M42523/M42623：1334A/1334X
2) 18A 里错挂的 110A 机型（136w/136nw/108w/138pnw…）摘掉；
3) 区域代码 W1112A（境外版 110A）并入 110A，避免同一机型出两个耗材。
"""
import json, re

DEF = re.compile(r'[^A-Z0-9]')

# 旧条目（厂商代码）里要摘掉的机型
LEGACY_CODES = {'CF256A', 'CF256X', 'CF257ADRUMUNIT', 'W1333A', 'W1333X',
                'W1334A', 'W1334X', 'W1335A', 'W1335X'}

M433 = ['M433a', 'M433n', 'M433nda', 'MFP M433a', 'MFP M433n']
M436 = ['M436n', 'M436dn', 'M436da', 'M436nda', 'MFP M436n', 'MFP M436dn', 'MFP M436nda']
M437 = ['M437n', 'M437dn', 'M437nda', 'MFP M437n', 'MFP M437dn', 'MFP M437nda']
M438 = ['M438n', 'M438dn', 'M438nda', 'MFP M438n', 'MFP M438nda']
M439 = ['M439n', 'M439nda', 'MFP M439n', 'MFP M439nda']
M425 = ['M42523n', 'M42523d', 'M42523dn', 'M42525n', 'M42525dn', 'M42623n', 'M42623dn']

MORE = [
    ('惠普', '56A', M433 + M436),
    ('惠普', '56X', M433 + M436),
    ('惠普', '1333A', M437 + M439),
    ('惠普', '1333X', M437 + M439),
    ('惠普', '1334A', M425),
    ('惠普', '1334X', M425),
    ('惠普', '1335A', M438),
    ('惠普', '1335X', M438),
    # 57A 成像鼓：同平台机型共用，80,000 页
    ('惠普', '57A', M433 + M436 + M437 + M438 + M439 + M425),
]


# 出口目录把 110A 机器的机型塞进了 18A（CF218A），导致 136w/136nw 同时出现两个耗材。
# 这些机型国内就是 110A，18A 只留 M104/M132 那一代。
DROP = {
    '18A': ['108w', '136w', '136nw', '138p', '138pn', '138pnw', 'MFP136a'],
    # 脚本在 china_more 之前跑，这时条目还叫厂商代码，两个名字都要匹配
    'CF218A': ['108w', '136w', '136nw', '138p', '138pn', '138pnw', 'MFP136a'],
}

# W1112A 是 HP 在境外销售的 110A 同一支粉盒（Laser 107/108/135/136/137 系列），
# 不并掉就会出现“136w 有两个耗材”。
RENAME = {'W1112A': '110A'}


def nm(s):
    return DEF.sub('', s.upper())


TARGET_CORES = {nm(m) for m in (M433 + M436 + M437 + M438 + M439 + M425)}


def core(m):
    """把 'LaserJet MFP M436n' 这类带前缀的写法规整成 M436N 便于比对。"""
    t = nm(m)
    changed = True
    while changed:
        changed = False
        for pre in ('LASERJET', 'MFP', 'MFC', 'HP'):
            if t.startswith(pre) and len(t) > len(pre):
                t = t[len(pre):]
                changed = True
    return t


def main():
    d = json.load(open('data.json', encoding='utf-8'))
    keep = []
    for g in d['groups']:
        if g[0] == '惠普' and nm(g[1]) in LEGACY_CODES:
            ms = [m for m in g[2].split(';') if m]
            leftover = [m for m in ms if core(m) not in TARGET_CORES]
            if leftover:
                g[2] = ';'.join(leftover)
                keep.append(g)
            continue
        keep.append(g)
    d['groups'] = keep

    # 1) 去掉错挂到 18A 的 110A 机型
    for g in d['groups']:
        if g[0] == '惠普' and g[1] in DROP:
            drop = {nm(x) for x in DROP[g[1]]}
            ms = [m for m in g[2].split(';') if m]
            g[2] = ';'.join([m for m in ms if nm(m) not in drop])

    # 2) 区域代码并入国内叫法
    for g in list(d['groups']):
        if g[0] != '惠普' or nm(g[1]) not in RENAME:
            continue
        tgt = RENAME[nm(g[1])]
        merged = False
        for h in d['groups']:
            if h is not g and h[0] == '惠普' and nm(h[1]) == nm(tgt):
                cur = [x for x in h[2].split(';') if x]
                for m in [x for x in g[2].split(';') if x]:
                    if m not in cur:
                        cur.append(m)
                h[2] = ';'.join(cur)
                g[2] = ''
                merged = True
                break
        if not merged:
            g[1] = tgt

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

    # 清掉空壳（机型被摘空的旧条目）
    d['groups'] = [g for g in d['groups'] if g[2].strip()]
    d['groups'].sort(key=lambda g: (g[0], g[1]))
    json.dump(d, open('data.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('china_hp_a3: %d consumables fixed' % len(MORE))


if __name__ == '__main__':
    main()
