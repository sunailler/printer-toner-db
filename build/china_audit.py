# -*- coding: utf-8 -*-
"""全库核查：重复合并、垃圾写法清理、跨品牌机型清理、已知错挂修正。
放在 china_more 之后运行（此时耗材名已是国内叫法），并重写 meta.json / printer-toner.csv。
"""
import json, re, collections

NM = re.compile(r'[^A-Z0-9]')
def nm(s): return NM.sub('', str(s).upper())

PRE = ('COLOR LASERJET','COLOR IMAGECLASS','IMAGECLASS','LASERJET','IMAGERUNNER','LASERSHOT',
       'ISENSYS','LASER','WORKFORCE','PHOTOSMART','OFFICEJET','DESKJET','MAXIFY','PIXMA',
       'MULTIFUNCTION','COPIER','PRINTER','COLOR','MFP','MFC','HP','CANON','EPSON','BROTHER')
def core(m):
    t = nm(m); changed = True
    while changed:
        changed = False
        for p in PRE:
            pn = nm(p)
            if t.startswith(pn) and len(t) > len(pn) + 1:
                t = t[len(pn):]; changed = True
    return t

REGION = re.compile(r'[（(]\s*(EUR|AP|AU|NZ|NA|JP|CN|US|EU|UK|ASIA|AUS)\s*[)）]\s*$', re.I)

# 18A 里错挂的其他系列机型：135/136/137/139 与 107/108 是 110A；103 是 103A
MOVE_18A_TO_110A = ['107a','107r','107w','108a','108w','135a','135r','135w',
                    '136a','136nw','136w','137fnw','138p','138pn','138pnw','139fnw']
DROP_18A = ['103a','MFP133pn','MFP 133pn']

def join(ms):
    out, seen = [], set()
    for m in ms:
        m = m.strip()
        if not m: continue
        k = core(m)
        if not k or k in seen: continue
        seen.add(k); out.append(m)
    return ';'.join(out)

def main():
    d = json.load(open('data.json', encoding='utf-8'))
    gs = d['groups']
    stat = collections.Counter()

    # 0) 名称里的地区尾标
    for g in gs:
        g[1] = REGION.sub('', g[1]).strip()

    # 1) 拆逗号、清括号垃圾、组内机型去重
    for g in gs:
        ms = []
        for part in re.split(r'[;；]', g[2]):
            for m in re.split(r'[,，]', part):
                m = m.strip()
                if not m: continue
                m = re.sub(r'^[（(]\s*', '', m)
                m = re.sub(r'^[（(]?\s*(Canon|HP|Epson|Brother)\s+', '', m, flags=re.I)
                m = m.replace('（', '').replace('）', '').replace('(', '').replace(')', '')
                if not m: continue
                ms.append(m)
        before = len([x for x in g[2].split(';') if x])
        new = join(ms)
        stat['机型规范化'] += max(0, before - len(new.split(';')))
        g[2] = new

    # 2) 跨品牌机型清理：只清“惠普组里混进来的佳能机型”
    HP_STYLE = re.compile(r'^(M\d|MFP|LASER|COLOR|HP|CF|CE|CC|CB|W\d|Q\d|1\d{2}[A-Z]?|2\d{2}[A-Z]?|4\d{3}|P\d{4}|LJ)')
    canon_models = set()
    for g in gs:
        if g[0] == '佳能':
            for m in g[2].split(';'):
                if m: canon_models.add(core(m))
    for g in gs:
        if g[0] != '惠普':
            continue
        ms = [m for m in g[2].split(';') if m]
        keep = [m for m in ms if not (core(m) in canon_models and not HP_STYLE.match(nm(m)))]
        if len(keep) != len(ms):
            stat['跨品牌机型清理'] += len(ms) - len(keep)
            g[2] = ';'.join(keep)

    # 3) 18A 错挂修正：135/136/137/139、107/108 归 110A；103/133 从 18A 摘掉
    byname = {(g[0], nm(g[1])): g for g in gs}
    g18 = byname.get(('惠普', '18A'))
    g110 = byname.get(('惠普', '110A'))
    if g18 is not None:
        dn = {nm(x) for x in DROP_18A} | {core(x) for x in DROP_18A}
        ms = [m for m in g18[2].split(';') if m]
        keep = [m for m in ms if nm(m) not in dn and core(m) not in dn]
        stat['18A 摘掉 103/133'] += len(ms) - len(keep)
        g18[2] = ';'.join(keep)
        move_cores = {core(x) for x in MOVE_18A_TO_110A}
        if g110 is not None:
            cur = [m for m in g110[2].split(';') if m]
            have = {core(m) for m in cur}
            add = [m for m in keep if core(m) in move_cores and core(m) not in have]
            g110[2] = join(cur + add)
            stat['18A→110A 迁移'] += len(add)
        g18[2] = join([m for m in keep if core(m) not in move_cores])

    # 4) “CF500A/CF501A/CF503A/CF502A”“CF500A/Toner 054 Black” 这类拼串名合并到单代码条目
    single = {}
    for g in gs:
        if re.search(r'[/、]', g[1]) or '｜' in g[1] or ' ' in g[1].strip():
            continue
        single[(g[0], nm(g[1]))] = g
    for g in list(gs):
        if g[2].strip() == '' or g[0] not in ('惠普','佳能','兄弟','爱普生'):
            continue
        if '/' not in g[1] and '｜' not in g[1]:
            continue
        parts = [p.strip() for p in re.split(r'[/｜]', g[1]) if p.strip()]
        tgt = None
        for p in parts:
            t = single.get((g[0], nm(p)))
            if t is not None and t is not g:
                tgt = t; break
        if tgt is None:
            continue
        tgt[2] = join([m for m in tgt[2].split(';') if m] + [m for m in g[2].split(';') if m])
        g[2] = ''
        stat['拼串名并入单代码'] += 1

    # 5) 组间合并：同品牌 + 归一化型号相同（TK-1147 / TK1147、DR-2400 / DR-2400(EUR)）
    best = {}
    for g in gs:
        k = (g[0], nm(g[1]))
        if k not in best:
            best[k] = g
        else:
            cur = best[k]
            if len(g[1]) > len(cur[1]):
                cur[1] = g[1]
            cur[2] = join([m for m in cur[2].split(';') if m] + [m for m in g[2].split(';') if m])
            g[2] = ''
            stat['重复耗材组合并'] += 1

    gs = [g for g in gs if g[2].strip()]
    gs.sort(key=lambda g: (g[0], g[1]))
    d['groups'] = gs

    pairs = sum(len(g[2].split(';')) for g in gs)
    models = len({(g[0], core(m)) for g in gs for m in g[2].split(';') if m})

    # 版本自增 + 元数据 + CSV 同步（保证 App 能拉到）
    import datetime
    ver = int(d.get('version', 0)) + 1
    d['version'] = ver
    today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).strftime('%Y-%m-%d')
    d['updated'] = today
    json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'version': ver, 'updated': today, 'groups': len(gs),
               'pairs': pairs, 'models': models, 'data': 'data.json'},
              open('meta.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    with open('printer-toner.csv', 'w', encoding='utf-8-sig', newline='') as f:
        f.write('品牌,机型,耗材型号\n')
        for g in gs:
            for m in g[2].split(';'):
                if m.strip():
                    f.write('%s,%s,%s\n' % (g[0], m.strip(), g[1]))

    print('china_audit:', dict(stat))
    print('china_audit: total %d groups %d pairs %d models version %d' % (len(gs), pairs, models, ver))

if __name__ == '__main__':
    main()
