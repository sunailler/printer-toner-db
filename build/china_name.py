# -*- coding: utf-8 -*-
"""耗材名统一：把纯英文/数字代码统一成「类别 + 颜色 + 代码」。
数据取自官方目录 catalog.csv；目录里查不到的，再按厂商编码规则补类别（不猜颜色）。
放在 china_audit.py 之后运行，最后重写 meta.json / printer-toner.csv。
"""
import csv, json, re, collections, datetime

CNB = {'HP':'惠普','Brother':'兄弟','Canon':'佳能','Epson':'爱普生','Kyocera':'京瓷','Lexmark':'利盟',
       'Xerox':'施乐','Fuji Xerox':'富士施乐','Ricoh':'理光','Pantum':'奔图','Samsung':'三星','OKI':'OKI',
       'Konica Minolta':'柯尼卡美能达','Sharp':'夏普','Toshiba':'东芝','Mimaki':'Mimaki','Katusha':'Katusha',
       'F+imaging':'F+imaging','Gestetner':'基士得耶','Panasonic':'松下','Dell':'戴尔','UTAX':'UTAX',
       'Olivetti':'好利获得','Deli':'得力','Kodak':'柯达','Triumph Adler':'凯旋'}

CAT = [('Copier-Toner assembly','粉盒'),('Toner assembly','粉盒'),('Copier-Toner','粉盒'),
       ('Bottle toner','粉盒'),('Jumbo','粉盒'),('Copier-Jumbo','粉盒'),('Toner','粉盒'),
       ('Ink Cartridge','墨盒'),('Ink Bottle','墨水'),('Ink','墨水'),
       ('Drum-套装','硒鼓套装'),('Copier-Drum','硒鼓'),('Drum','硒鼓'),
       ('Ribbon','色带'),('Waste','废粉盒'),('Fuser','定影'),('套装','套装')]

COLOR = {'Black':'黑','Mono':'黑','Cyan':'青','Magenta':'品红','Yellow':'黄','Grey':'灰',
         'Photo Black':'照片黑','Black/Cyan/Magenta/Yellow':'四色','Cyan/Magenta/Yellow':'彩三色'}

NM = re.compile(r'[^A-Z0-9]')
def nm(s): return NM.sub('', str(s).upper())

HP_CN = {'88A':'粉盒 黑 ','12A':'粉盒 黑 ','05A':'粉盒 黑 ','15A':'粉盒 黑 ','16A':'粉盒 黑 ',
         '17A':'粉盒 黑 ','18A':'粉盒 黑 ','19A':'粉盒 黑 ','26A':'粉盒 黑 ','30A':'粉盒 黑 ',
         '35A':'粉盒 黑 ','36A':'粉盒 黑 ','49A':'粉盒 黑 ','53A':'粉盒 黑 ','55A':'粉盒 黑 ',
         '56A':'粉盒 黑 ','64A':'粉盒 黑 ','65A':'粉盒 黑 ','78A':'粉盒 黑 ','80A':'粉盒 黑 ',
         '83A':'粉盒 黑 ','85A':'粉盒 黑 ','86A':'粉盒 黑 ','90A':'粉盒 黑 ','92A':'粉盒 黑 ',
         '93A':'粉盒 黑 ','96A':'粉盒 黑 ','103A':'粉盒 黑 ','105A':'粉盒 黑 ','106A':'粉盒 黑 ',
         '107A':'粉盒 黑 ','110A':'粉盒 黑 ','126A':'粉盒 黑 ','128A':'粉盒 黑 ','130A':'粉盒 黑 ',
         '131A':'粉盒 黑 ','1333A':'粉盒 黑 ','1334A':'粉盒 黑 ','1335A':'粉盒 黑 ',
         '32A':'粉盒 黑 ','118A':'粉盒 黑 ','56X':'粉盒 黑 ','1333X':'粉盒 黑 ',
         '1334X':'粉盒 黑 ','1335X':'粉盒 黑 ','57A':'硒鼓 黑 '}

# 目录里查不到时，按命名规则补类别（不猜颜色）
PREFIX_RULES = [
    ('兄弟', re.compile(r'^DR[-\s]?\d'), '硒鼓 '),
    ('兄弟', re.compile(r'^TN[-\s]?\d'), '粉盒 '),
    ('兄弟', re.compile(r'^LC[-\s]?\d'), '墨盒 '),
    ('佳能', re.compile(r'^CRG[-\s]?\d'), '粉盒 '),
    ('施乐', re.compile(r'^106R'), '粉盒 '),
    ('施乐', re.compile(r'^108R'), '硒鼓 '),
    ('理光', re.compile(r'^\d{6}$'), '粉盒 '),
    ('理光', re.compile(r'^\d{3,5}[A-Z]$'), '粉盒 '),
    ('理光', re.compile(r'^\d{6}/'), '粉盒 '),
    ('施乐', re.compile(r'^00[69]R'), '粉盒 '),
    ('三星', re.compile(r'^CLT-?[KC]'), '粉盒 '),
    ('戴尔', re.compile(r'^(310|330|331|332|593|592)-'), '粉盒 '),
    ('利盟', re.compile(r'^(50F|55B|10N|12A|155|200|100)'), '粉盒 '),
]

def cat_of(c):
    for k, v in CAT:
        if c.lower().startswith(k.lower()):
            return v
    return ''

def load_catalog():
    idx = {}
    rows = list(csv.DictReader(open('catalog.csv', encoding='utf-8-sig')))
    for r in rows:
        b = CNB.get(r['Brand'], r['Brand'])
        k = (b, nm(r['OEM Code']))
        if k not in idx:
            idx[k] = r
    return idx

def main():
    idx = load_catalog()
    d = json.load(open('data.json', encoding='utf-8'))
    gs = d['groups']
    stat = collections.Counter()

    for g in gs:
        name = g[1]
        if re.search(r'[\u4e00-\u9fff]', name):
            continue
        parts = [p.strip() for p in re.split(r'[/｜]', name) if p.strip()]
        if not parts:
            continue
        info = []
        for p in parts:
            r = idx.get((g[0], nm(p)))
            info.append((p, cat_of(r['Category']) if r else '', COLOR.get(r['Color'], '') if r else ''))
        if not any(c for _, c, _ in info):
            continue
        cats = [c for _, c, _ in info if c]
        cat = cats[0] if len(set(cats)) == 1 else ''
        colors = [x for _, _, x in info if x]
        color = colors[0] if len(set(colors)) == 1 else ''
        if cat and color:
            new = '%s %s %s' % (cat, color, name)
        elif cat:
            new = '%s %s' % (cat, name)
        elif color:
            new = '%s %s' % (color, name)
        else:
            continue
        if new != name:
            g[1] = new
            stat['目录匹配统一'] += 1
            if color: stat['补颜色'] += 1

    # 目录查不到时的兜底：惠普国内通用叫法 + 各厂编码规则
    for g in gs:
        if re.search(r'[\u4e00-\u9fff]', g[1]):
            continue
        name = g[1]
        if g[0] == '惠普' and name.upper() in HP_CN:
            g[1] = HP_CN[name.upper()] + name
            stat['惠普叫法补类'] += 1
            continue
        for b, pat, pre in PREFIX_RULES:
            if g[0] == b and pat.match(name):
                g[1] = pre + name
                stat['规则补类别'] += 1
                break

    gs.sort(key=lambda g: (g[0], g[1]))
    pairs = sum(len(g[2].split(';')) for g in gs)
    models = len({(g[0], m) for g in gs for m in g[2].split(';') if m})
    ver = int(d.get('version', 0)) + 1
    today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).strftime('%Y-%m-%d')
    d['version'] = ver; d['updated'] = today
    json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'version': ver, 'updated': today, 'groups': len(gs), 'pairs': pairs,
               'models': models, 'data': 'data.json'},
              open('meta.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    with open('printer-toner.csv', 'w', encoding='utf-8-sig', newline='') as f:
        f.write('品牌,机型,耗材型号\n')
        for g in gs:
            for m in g[2].split(';'):
                if m.strip():
                    f.write('%s,%s,%s\n' % (g[0], m.strip(), g[1]))
    print('china_name:', dict(stat))
    print('china_name: total %d groups %d pairs %d models version %d' % (len(gs), pairs, models, ver))

if __name__ == '__main__':
    main()
