# -*- coding: utf-8 -*-
"""第三轮：富士胶片／原富士施乐 Apeos 系列补录（在 china_more 之前跑）。
来源：富士胶片商业创新（中国）官网「数码多功能机耗材」表、江苏／黑龙江政采与商城适用机型。
只往 data.json 注入条目，归一化与 CSV 输出仍由 china_more 完成。
"""
import json

MORE = [
    # Apeos 2150/2350（黑白 A3）
    ('富士施乐', 'CT203552', ['Apeos 2150N', 'S2150N', 'Apeos 2150']),
    ('富士施乐', 'CT203553', ['Apeos 2350NDA', 'S2350NDA', 'Apeos 2350']),
    ('富士施乐', 'CT351309', ['Apeos 2150N', 'Apeos 2350NDA', 'S2150N', 'S2350NDA',
                             'Apeos 2150', 'Apeos 2350']),
    # Apeos 2560/3060/3560（黑白 A3，含国内叫法 2561）
    ('富士施乐', 'CT202509', ['Apeos 2560', 'Apeos 3060', 'Apeos 3560', 'Apeos 2561',
                             'ApeosPort 2560', 'ApeosPort 3060', 'ApeosPort 3560',
                             'DocuCentre-V 2060', 'DocuCentre-V 3060', 'DocuCentre-V 3065']),
    ('富士施乐', 'CT351357', ['Apeos 2560', 'Apeos 3060', 'Apeos 3560']),
    ('富士施乐', 'CT351089', ['DocuCentre-V 2060', 'DocuCentre-V 3060', 'DocuCentre-V 3065',
                             'ApeosPort-V 3060', 'ApeosPort-V 3065']),
]

# Apeos C2060/C2560/C3060 四色（沿用已有 CT202496~499 条目补机型）
C2060 = ['Apeos C2060', 'Apeos C2560', 'Apeos C3060', 'C2060', 'C2560', 'C3060']
for ct in ('CT202496', 'CT202497', 'CT202498', 'CT202499'):
    MORE.append(('富士施乐', ct, C2060))

# Apeos C2061/C2561/C3061 四色：标准容量 CT204249~252、高容量 CT204253~256
C2061 = ['Apeos C2061', 'Apeos C2561', 'Apeos C3061', 'C2061', 'C2561', 'C3061']
for ct in ('CT204249', 'CT204250', 'CT204251', 'CT204252',
           'CT204253', 'CT204254', 'CT204255', 'CT204256'):
    MORE.append(('富士施乐', ct, C2061))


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
    json.dump(d, open('data.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('china_fuji: injected %d consumables' % len(MORE))


if __name__ == '__main__':
    main()
