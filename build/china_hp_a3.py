# -*- coding: utf-8 -*-
"""惠普 A3 复合机（三星平台 M433/436/437/438/439/M42523 系列）耗材纠偏。
依据 HP 官方规格页：
  M436 系列：56A(CF256A) / 56X(CF256X) 粉盒 + 57A(CF257A) 成像鼓
  M437/M439：1333A(W1333A) / 1333X(W1333X) 粉盒 + 57A(CF257A) 成像鼓
  M438：1335A(W1335A) / 1335X(W1335X)
  M42523/M42623：1334A(W1334A) / 1334X(W1334X)
原库把 437 误挂到 1335A，436 只挂了 M436n，且型号写的是厂商代码。
本脚本：先从旧代码条目里摘掉这些机型，再按国内叫法（56A/1333A/1335A/57A）重建。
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

    d['groups'] = [g for g in d['groups'] if g[2].strip()]
    d['groups'].sort(key=lambda g: (g[0], g[1]))
    json.dump(d, open('data.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('china_hp_a3: %d consumables fixed' % len(MORE))


if __name__ == '__main__':
    main()
