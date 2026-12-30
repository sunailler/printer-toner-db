# -*- coding: utf-8 -*-
"""松下（Panasonic）传真机热转印碳带补录（在 china_more 之前跑）。
来源：松下官方传真机附件表 panasonic.net/cns/pcc/support/fax/fax-ac.htm、
国内耗材对照表（KX-FA54E/55/93/134/136A/200E/300E 长度与机型）、
Print-Rite 兼容表、thermal-ribbon.net 传真机色带对照。
只往 data.json 注入条目，归一化与 CSV 输出仍由 china_more 完成。
"""
import json

MORE = [
    ('松下', '碳带 KX-FA136', [
        'KX-FP101', 'KX-FP101CN', 'KX-FP105', 'KX-FP106', 'KX-FP106CN',
        'KX-FP108', 'KX-FP120', 'KX-FP121', 'KX-FP121CN', 'KX-FP128',
        'KX-FP141', 'KX-FP141CN', 'KX-FP195', 'KX-FP200', 'KX-FP210',
        'KX-FP220', 'KX-FP250', 'KX-FP258', 'KX-FP270', 'KX-FP278',
        'KX-FP280', 'KX-FP303', 'KX-FP303CN',
        'KX-FPC135', 'KX-FPC141', 'KX-FPW111',
        'KX-FM90CN', 'KX-FM106', 'KX-FM205', 'KX-FM210', 'KX-FM220',
        'KX-FM260', 'KX-FM280', 'KX-FMC230',
        'KX-F969', 'KX-F969CN', 'KX-F1010', 'KX-F1015', 'KX-F1016',
        'KX-F1110', 'KX-FHD301',
    ]),
    ('松下', '碳带 KX-FA135', [
        'KX-FP195', 'KX-FP200', 'KX-FP245', 'KX-FP250', 'KX-FP265',
        'KX-FP270', 'KX-FP275', 'KX-FP278', 'KX-FP300', 'KX-FP320',
        'KX-FM205', 'KX-FM210', 'KX-FM220', 'KX-FM260', 'KX-FM280',
        'KX-FM330', 'KX-FMC230',
        'KX-F969', 'KX-F1010', 'KX-F1015', 'KX-F1016', 'KX-F1110',
        'KX-F1810', 'KX-F1820', 'KX-F1830',
    ]),
    ('松下', '碳带 KX-FA137', [
        'KX-FP101', 'KX-FP105', 'KX-FP106', 'KX-FP108', 'KX-FP121',
        'KX-FP128', 'KX-FP302', 'KX-FP303',
        'KX-FM106', 'KX-FM131', 'KX-FPC135', 'KX-FPC141',
        'KX-FPW111', 'KX-FHD301',
    ]),
    ('松下', '碳带 KX-FA134', [
        'KX-F1000', 'KX-F1006', 'KX-F1020', 'KX-F1050', 'KX-F1070',
        'KX-F1100', 'KX-F1150', 'KX-F1200', 'KX-F929CN', 'KX-F133',
        'KX-FP131', 'KX-FP131CN', 'KX-FP143', 'KX-FP145', 'KX-FP148',
    ]),
    ('松下', '碳带 KX-FA57', [
        'KX-FHD331', 'KX-FHD332', 'KX-FHD333', 'KX-FHD351', 'KX-FHD352',
        'KX-FHD353', 'KX-FM386', 'KX-FM387', 'KX-FM388',
        'KX-FP341', 'KX-FP342', 'KX-FP343', 'KX-FP361', 'KX-FP362',
        'KX-FP363', 'KX-FP365', 'KX-FP372', 'KX-FP373',
        'KX-FP701', 'KX-FP702', 'KX-FP703', 'KX-FP706CN', 'KX-FP709CN',
        'KX-FP711', 'KX-FP712',
    ]),
    ('松下', '碳带 KX-FA300E', [
        'KX-FP343CN', 'KX-FP363CN', 'KX-FM383CN',
        'KX-FP706CN', 'KX-FP709CN', 'KX-FP716CN', 'KX-FP719CN',
    ]),
    ('松下', '碳带 KX-FA67', ['KX-FB421', 'KX-FB422', 'KX-FB423']),
    ('松下', '碳带 KX-FA54E', [
        'KX-FP141', 'KX-FP142', 'KX-FP143', 'KX-FP145', 'KX-FP146',
        'KX-FP148', 'KX-FP149',
    ]),
    ('松下', '碳带 KX-FA55', [
        'KX-FP80', 'KX-FP81', 'KX-FP82', 'KX-FP85', 'KX-FP86',
        'KX-FP88', 'KX-FP90', 'KX-FP98', 'KX-FP308', 'KX-FP328',
        'KX-FP328CN', 'KX-FP150', 'KX-FP151', 'KX-FP152', 'KX-FP153',
        'KX-FP155', 'KX-FP158', 'KX-FP163',
        'KX-FPC91', 'KX-FPC95', 'KX-FPC96', 'KX-FPC161',
        'KX-FPC165', 'KX-FPC166', 'KX-FPC888',
    ]),
    ('松下', '碳带 KX-FA52', [
        'KX-FT205', 'KX-FT206', 'KX-FT207', 'KX-FT208', 'KX-FT215',
        'KX-FT218', 'KX-FC225', 'KX-FC226', 'KX-FC228',
        'KX-FC253', 'KX-FC255', 'KX-FC258',
    ]),
    ('松下', '碳带 KX-FA200E', ['KX-FC533CN', 'KX-FC538CN']),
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
    print('china_panasonic: injected %d consumables' % len(MORE))


if __name__ == '__main__':
    main()
