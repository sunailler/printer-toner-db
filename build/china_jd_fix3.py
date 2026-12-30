# -*- coding: utf-8 -*-
"""查漏补缺（第三批）：东芝 A3 复印机、奔图彩色/商用机耗材补录（按政府采购合同与厂商目录核对）。
在 china_jd_fix2.py 之后运行，可重复执行。
"""
import json, re, collections

def N(s): return re.sub(r'[\s\-_.·/\\()（）\[\]【】、，,。:：;；\'"]', '', str(s)).upper()

ADD_MODELS = [
    # 东芝 T-2323E：2323AMW / 2829AMW 等国内后缀机型
    ('东芝', r'^粉盒 黑 T-2323E$', '2323AMW;2829AMW;2523A;2823AMW'),
    # 奔图 TO-400：M6701DW
    ('奔图', r'^粉盒 黑 TO-400$', 'M6701DW'),
    ('奔图', r'^粉盒 黑 TO-400H$', 'M6701DW'),
    # 柯美 TN-323 覆盖 367 / 7528 等
    ('柯尼卡美能达', r'^粉盒 黑 TN323$', '367;7528;7522'),
]

NEW_GROUPS = [
    # 东芝 2528/3028/3528/4528 系列
    ('东芝', '粉盒 黑 T-3028C', '2528A;3028A;3528A;4528A'),
    # 东芝 2323/2523 系列鼓组件
    ('东芝', '硒鼓 OD-2505', '2523A;2523AD;2323AM;2323AMW;2823AM;2823AMW;2829A;2829AMW;2822AM'),
    # 东芝彩色 T-FC415C（2010AC/2510AC 一代）
    ('东芝', '粉盒 黑 T-FC415C', '2010AC;2110AC;2510AC;2610AC;2515AC;2615AC'),
    ('东芝', '粉盒 青 T-FC415C', '2010AC;2110AC;2510AC;2610AC;2515AC;2615AC'),
    ('东芝', '粉盒 品红 T-FC415C', '2010AC;2110AC;2510AC;2610AC;2515AC;2615AC'),
    ('东芝', '粉盒 黄 T-FC415C', '2010AC;2110AC;2510AC;2610AC;2515AC;2615AC'),
    # 东芝彩色 T-FC425C（3025AC/3525AC/4525AC 一代）
    ('东芝', '粉盒 黑 T-FC425C', '2020AC;2021AC;2525AC;3025AC;3525AC;4525AC;5525AC;2031AC;2535AC;4535AC'),
    ('东芝', '粉盒 青 T-FC425C', '2020AC;2021AC;2525AC;3025AC;3525AC;4525AC;5525AC;2031AC;2535AC;4535AC'),
    ('东芝', '粉盒 品红 T-FC425C', '2020AC;2021AC;2525AC;3025AC;3525AC;4525AC;5525AC;2031AC;2535AC;4535AC'),
    ('东芝', '粉盒 黄 T-FC425C', '2020AC;2021AC;2525AC;3025AC;3525AC;4525AC;5525AC;2031AC;2535AC;4535AC'),
    # 奔图 TL-435 系列（P3365DN / M7165DN 等）
    ('奔图', '粉盒 黑 TL-435', 'P3365DN;P3385DN;M7165DN;M7185DN'),
    ('奔图', '粉盒 黑 TL-435H', 'P3365DN;P3385DN;M7165DN;M7185DN'),
    ('奔图', '硒鼓 DL-435', 'P3365DN;P3385DN;M7165DN;M7185DN'),
    # 奔图 TL-480 系列（P3380DN / M7180DN）
    ('奔图', '粉盒 黑 TL-480', 'P3380DN;M7180DN'),
    ('奔图', '粉盒 黑 TL-480X', 'P3380DN;M7180DN'),
    ('奔图', '粉盒 黑 TL-480H', 'P3380DN;M7180DN'),
    ('奔图', '硒鼓 DL-480', 'P3380DN;M7180DN'),
    # 奔图 CTL-1150 彩色（CP1150DN / CM1150ADN）
    ('奔图', '粉盒 黑 CTL-1150K', 'CP1150DN;CP1155DN;CM1150DN;CM1150ADN;CM1155ADN'),
    ('奔图', '粉盒 青 CTL-1150C', 'CP1150DN;CP1155DN;CM1150DN;CM1150ADN;CM1155ADN'),
    ('奔图', '粉盒 品红 CTL-1150M', 'CP1150DN;CP1155DN;CM1150DN;CM1150ADN;CM1155ADN'),
    ('奔图', '粉盒 黄 CTL-1150Y', 'CP1150DN;CP1155DN;CM1150DN;CM1150ADN;CM1155ADN'),
    # 奔图 CTL-350 彩色（CP5055DN / CM5055DN / CP2510DN 等）
    ('奔图', '粉盒 黑 CTL-350K', 'CP2510DN;CM7115DN;CP5055DN;CM5055DN;CM7000FDN'),
    ('奔图', '粉盒 青 CTL-350C', 'CP2510DN;CM7115DN;CP5055DN;CM5055DN;CM7000FDN'),
    ('奔图', '粉盒 品红 CTL-350M', 'CP2510DN;CM7115DN;CP5055DN;CM5055DN;CM7000FDN'),
    ('奔图', '粉盒 黄 CTL-350Y', 'CP2510DN;CM7115DN;CP5055DN;CM5055DN;CM7000FDN'),
    # 奔图 抗打 Mini 系列（BP2400 / BM2400NW 等）
    ('奔图', '粉盒 黑 TO-2400', 'BP2400;BP2400NW;BM2400;BM2400NW;BM2400A;BM2400ANW'),
    ('奔图', '粉盒 黑 TO-2400H', 'BP2400;BP2400NW;BM2400;BM2400NW;BM2400A;BM2400ANW'),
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
    print('china_jd_fix3:', dict(stat), 'version', d.get('version'))

if __name__ == '__main__':
    main()
