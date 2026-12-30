# -*- coding: utf-8 -*-
"""机型补录：把官方支持页确认过、但公开目录里缺失的国内机型补进对应耗材条目。
放在 china_more.py 之后、china_audit.py 之前运行，miss 的条目会新建，已有条目只做机型合并去重。
"""
import json, re, collections

# (品牌, 耗材名) -> 机型列表（国内叫法，分号分隔）
MODEL_ADD = [
    # 惠普 NS 1005 / NS 1020 系列：108A 智能闪充粉盒（W1108A）、108AD 双支装、109A 成像鼓（W1109A）
    ('惠普', '粉盒 黑 108A/W1108A',
     'NS 1005;NS 1005w;NS 1005c;NS MFP 1005;NS MFP 1005w;NS MFP 1005c;'
     'NS 1020;NS 1020w;NS 1020c;NS MFP 1020;NS MFP 1020w;NS MFP 1020c'),
    ('惠普', '粉盒 黑 108AD/W1108AD',
     'NS 1005;NS 1005w;NS 1005c;NS MFP 1005;NS MFP 1005w;NS MFP 1005c;'
     'NS 1020;NS 1020w;NS 1020c;NS MFP 1020;NS MFP 1020w;NS MFP 1020c'),
    ('惠普', '硒鼓 黑 109A/W1109A',
     'NS 1005;NS 1005w;NS 1005c;NS MFP 1005;NS MFP 1005w;NS MFP 1005c;'
     'NS 1020;NS 1020w;NS 1020c;NS MFP 1020;NS MFP 1020w;NS MFP 1020c'),
]

NM = re.compile(r'[^A-Za-z0-9\u4e00-\u9fff]')
def nm(s): return NM.sub('', str(s)).upper()

def main():
    d = json.load(open('data.json', encoding='utf-8'))
    gs = d['groups']
    idx = {(g[0], nm(g[1])): g for g in gs}
    stat = collections.Counter()
    for brand, name, models in MODEL_ADD:
        add = [m.strip() for m in models.split(';') if m.strip()]
        g = idx.get((brand, nm(name)))
        if g is None:
            gs.append([brand, name, ';'.join(add)])
            idx[(brand, nm(name))] = gs[-1]
            stat['新增条目'] += 1
            continue
        cur = [m.strip() for m in g[2].split(';') if m.strip()]
        seen = {nm(m) for m in cur}
        new = [m for m in add if nm(m) not in seen]
        if new:
            g[2] = ';'.join(cur + new)
            stat['补机型'] += len(new)
    if stat:
        d['version'] = int(d.get('version', 0)) + 1
    json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('china_model_fix:', dict(stat), 'version', d.get('version'))

if __name__ == '__main__':
    main()
