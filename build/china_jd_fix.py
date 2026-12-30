# -*- coding: utf-8 -*-
"""查漏补缺：按京东/官网在售热门机型 + 原厂支持页的适配关系，补机型、修正错挂、新建缺失条目。
在 china_name.py 之后运行（此时名字已是「类别 颜色 代码」），可重复运行。
"""
import json, re, collections

def N(s): return re.sub(r'[\s\-_.·/\\()（）\[\]【】、，,。:：;；\'"]', '', str(s)).upper()

# (品牌, 组名正则, 要补的机型)
ADD_MODELS = [
    # 惠普 110A（W1110A）：官方 100 系列中国区码
    ('惠普', r'^粉盒 黑 110A$',
     '102a;102w;103a;103w;1003a;1003w;1008a;1008w;115a;115w;115nw;111nw;131a;133pn;1136w;1139a'),
    # 惠普 137A / 137X：M208 / M232 / M233 系列
    ('惠普', r'^粉盒 黑 W1370A\(137A\)$', 'M208dw;M232dw;M232dwc;M233sdw;M233sdnw'),
    ('惠普', r'^粉盒 黑 W1370X\(137X\)$', 'M208dw;M232dw;M232dwc;M233sdw;M233sdnw'),
    # 佳能 CRG-925：LBP6018 系列 / MF3010
    ('佳能', r'^粉盒 CRG-925$', 'LBP6018L;LBP6018L+;LBP6018w;LBP6020B'),
    # 兄弟 TN-1035：入门机
    ('兄弟', r'^粉盒 TN-1035$', 'HL-1218W;DCP-1618W;DCP-1619;MFC-1816;MFC-1819;MFC-1919NW;HL-1118'),
    # 惠普 166A（W1660A）：1188 系列国内机型
    ('惠普', r'^粉盒 黑 W1660A$', '1188a;1188w;1188nw;1188pnw'),
]

# 需要摘掉的错挂机型（原组名 -> 机型）
DEL_MODELS = [
    ('惠普', r'^粉盒 黑 106A$', '1188a;1188w;103a;1136w'),   # 106A 组里挂的是打印机型号，属错挂，整条清空后删除
]

# 新建条目：(品牌, 名称, 机型串)
NEW_GROUPS = [
    ('惠普', '粉盒 黑 168A/W1680A', '116w'),
    ('惠普', '粉盒 黑 181A/W1810A', '323d;323dn;323dnw;323sdn;323sdnw'),
    ('惠普', '粉盒 黑 181X/W1810X', '323d;323dn;323dnw;323sdn;323sdnw'),
    ('惠普', '硒鼓 黑 181A/W1816A', '323d;323dn;323dnw;323sdn;323sdnw'),
    ('佳能', '粉盒 黑 CRG-075', 'MF664Cdw'),
    ('佳能', '粉盒 青 CRG-075', 'MF664Cdw'),
    ('佳能', '粉盒 品红 CRG-075', 'MF664Cdw'),
    ('佳能', '粉盒 黄 CRG-075', 'MF664Cdw'),
    ('兄弟', '硒鼓 DR-1035', 'HL-1118;HL-1208;HL-1218W;DCP-1518;DCP-1519;DCP-1608;DCP-1618W;'
                            'DCP-1619;MFC-1813;MFC-1816;MFC-1818;MFC-1819;MFC-1906;MFC-1908;MFC-1919NW'),
    ('联想', '粉盒 黑 LT100', 'M1688DW;M1688DW Pro;M1688W;M1520D;M1520W;M1520D Pro;M1520W Pro;L100;M100;M101;M102'),
    ('联想', '硒鼓 黑 LD100', 'M1688DW;M1688DW Pro;M1688W;M1520D;M1520W;M1520D Pro;M1520W Pro;L100;M100;M101;M102'),
]

# 老名字 -> 新名字（速印机油墨/版纸这类公开目录查不到的，手动补类别）
RENAME = [
    ('理想', 'S-7040C', '版纸 S-7040C'),
    ('理想', 'S-7220C', '油墨 黑 S-7220C'),
    ('理想', 'S-6930C', '油墨 黑 S-6930C'),
    ('理想', 'S-7041C', '版纸 S-7041C'),
]

def main():
    d = json.load(open('data.json', encoding='utf-8'))
    gs = d['groups']
    stat = collections.Counter()

    for brand, pat, models in DEL_MODELS:
        rx = re.compile(pat)
        drop = {N(m) for m in models.split(';') if m.strip()}
        for g in list(gs):
            if g[0] != brand or not rx.match(g[1]):
                continue
            cur = [m.strip() for m in g[2].split(';') if m.strip()]
            keep = [m for m in cur if N(m) not in drop]
            if len(keep) != len(cur):
                g[2] = ';'.join(keep)
                stat['摘除错挂'] += len(cur) - len(keep)
                if not g[2]:
                    gs.remove(g)
                    stat['删除空组'] += 1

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

    for brand, old, new in RENAME:
        for g in gs:
            if g[0] == brand and g[1] == old:
                g[1] = new
                stat['改名'] += 1

    if stat:
        d['version'] = int(d.get('version', 0)) + 1
    json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('china_jd_fix:', dict(stat), 'version', d.get('version'))

if __name__ == '__main__':
    main()
