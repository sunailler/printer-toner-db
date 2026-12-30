# -*- coding: utf-8 -*-
"""
中文市场补充层：在 build_db.py 生成的基础数据之上做四件事
1) 把厂商纯数字零件号换成国内好认、好买的中文型号（如 理光 842128 -> MP 2014C）
2) 补一批国内常见但出口目录里没有的机型（如 惠普 Color Laser 150a）
3) 补速印机（数码一体印刷机）的油墨与版纸：理想 / 理光 Priport / 基士得耶 / 得宝 / 佳文
4) 鼓粉分离机型合并成一条：粉盒 XXX｜硒鼓 YYY（同一机型不再出现两条）
"""
import json, re

# 厂商零件号 -> 中文市场型号
ALIAS = {
    ('惠普', 'W2080A'): '118A',
    ('惠普', 'W2081A'): '118A',
    ('惠普', 'W2082A'): '118A',
    ('惠普', 'W2083A'): '118A',
    ('惠普', 'W1132A'): '132A',
    ('理光', '842128/842129'): 'MP 2014C',
    ('理光', '842135/842136'): 'MP 2014C',
    ('理光', 'MP2014/842128'): 'MP 2014C',
    # 爱普生墨瓶：给数字型号加个“墨水”前缀，避免和机器型号混淆
    ('爱普生', '002'): '墨水 002',
    ('爱普生', '004'): '墨水 004',
    ('爱普生', '009'): '墨水 009',
    ('爱普生', '672'): '墨水 672',
}

# 国内常见机型补齐
CURATED = [
    ('惠普', '118A', ['Color Laser 150a', 'Color Laser 150w', 'Color Laser 150nw',
                      'Color Laser MFP 178nw', 'Color Laser MFP 179fnw']),
    ('惠普', '132A', ['Color Laser 150a', 'Color Laser 150w', 'Color Laser 150nw',
                      'Color Laser MFP 178nw', 'Color Laser MFP 179fnw']),
    ('理光', 'MP 2014C', ['MP 2014', 'MP 2014D', 'MP 2014AD',
                         'M2700', 'M2701', 'M2702',
                         'IM 2700', 'IM 2701', 'IM 2702']),
    # 惠普鼓粉分离常见款：18A 粉盒 + 19A 成像鼓、30A 粉盒 + 32A 成像鼓
    ('惠普', '18A', ['LaserJet Pro M104a', 'LaserJet Pro M104w',
                     'LaserJet Pro MFP M132a', 'LaserJet Pro MFP M132fn',
                     'LaserJet Pro MFP M132fw', 'LaserJet Pro MFP M132nw',
                     'LaserJet Pro MFP M132snw']),
    ('惠普', '19A', ['LaserJet Pro M104a', 'LaserJet Pro M104w',
                     'LaserJet Pro MFP M132a', 'LaserJet Pro MFP M132fn',
                     'LaserJet Pro MFP M132fw', 'LaserJet Pro MFP M132nw',
                     'LaserJet Pro MFP M132snw']),
    ('惠普', '30A', ['LaserJet Pro M203dn', 'LaserJet Pro M203dw',
                     'LaserJet Pro MFP M227fdn', 'LaserJet Pro MFP M227fdw',
                     'LaserJet Pro MFP M227sdn']),
    ('惠普', '32A', ['LaserJet Pro M203dn', 'LaserJet Pro M203dw',
                     'LaserJet Pro MFP M227fdn', 'LaserJet Pro MFP M227fdw',
                     'LaserJet Pro MFP M227sdn']),

    # ---- 爱普生墨仓式：墨瓶型号（来源：爱普生中国官网耗材页、京东自营墨水适用机型）----
    ('爱普生', '墨水 002', ['L4151', 'L4153', 'L4156', 'L4158', 'L4163', 'L4165', 'L4166',
                          'L4167', 'L4168', 'L4169', 'L4263', 'L4266', 'L4267', 'L4268',
                          'L4269', 'L6166', 'L6168', 'L6176', 'L6178', 'L6198', 'L6268',
                          'L6276', 'L6278', 'L6279', 'L6298']),
    ('爱普生', '墨水 004', ['L1118', 'L1119', 'L1218', 'L1258', 'L1259', 'L3106', 'L3108',
                          'L3109', 'L3115', 'L3116', 'L3117', 'L3118', 'L3119', 'L3151',
                          'L3153', 'L3158', 'L3218', 'L3219', 'L3251', 'L3253', 'L3255',
                          'L3256', 'L3258', 'L3267', 'L3269', 'L3351', 'L3353', 'L3355',
                          'L3556', 'L3558', 'L5198', 'L5298']),
    ('爱普生', '墨水 009', ['L15150', 'L15158', 'L15168', 'L6468', 'L6558', 'L6578']),
    ('爱普生', '墨水 672', ['L360', 'L365', 'L380', 'L383', 'L385', 'L455', 'L485', 'L550',
                          'L551', 'L555', 'L565', 'L1300']),

    # ---- 速印机（数码一体印刷机）：油墨 + 版纸 ----
    # 理想 RISO（来源：理想中国官网机型页、政府采购网耗材参数页）
    ('理想', 'S-7220C', ['CV1200', 'CV1850', 'CV1855', 'CV1860', 'CV1865']),
    ('理想', 'S-7040C', ['CV1200', 'CV1850', 'CV1855', 'CV1860', 'CV1865']),
    ('理想', 'S-8113C', ['SV5231C', 'SV5233C', 'SV5234C', 'SV5250C', 'SV5330C',
                        'SV5351C', 'SV5353C', 'SV5354C', 'SV9350C', 'V9350C']),
    ('理想', 'S-6930C', ['SF5234C', 'SF5354C']),
    ('理想', 'S-8134C', ['SF9390C', 'SV9690C']),
    ('理想', 'S-8140C', ['SF9390C', 'SV9690C']),
    # 理想 ES / EV / RV：S-6651 油墨、S-6649 版纸（纳思达商品页、陕西政府采购合同）
    ('理想', 'S-6651', ['ES2561C', 'ES2591C', 'ES3561C', 'ES3761C', 'ES3791C',
                       'EV2560C', 'EV2590C', 'RV2450C', 'RV2460C', 'RV2490C',
                       'RV2660C', 'RV3650C', 'RV3660C', 'RV3690C', 'RV5690C']),
    ('理想', 'S-6649', ['ES2561C', 'ES2591C', 'ES3561C', 'RV2450', 'RV2460', 'RV2490',
                       'RV2660', 'RZ230', 'RZ234', 'EV235']),
    # 理光 Priport / DD / DX（来源：理光中国 DD-5451C 耗材清单、理光日本耗材页、速印机耗材对照表）
    ('理光', '黑油墨501型', ['DD5451C', 'DD5441C']),
    ('理光', 'A3版纸501型', ['DD5451C', 'DD5441C']),
    ('理光', 'DD黑油墨500', ['DD5450', 'DD5440', 'DD5550', 'DD5650']),
    ('理光', 'DD B4版纸500', ['DD5450', 'DD5440', 'DD5550', 'DD5650']),
    ('理光', 'JP-14C', ['DX3440', 'DX3444']),
    ('理光', 'DX2432', ['DX2430', 'DX2430C', 'DX2432', 'DX2432C', 'DD2433']),
    ('理光', 'DX2430 版纸', ['DX2430', 'DX2430C', 'DX2432', 'DX2432C', 'DD2433']),
    ('理光', 'HQ-40', ['DX4443', 'DX4445', 'DX4446', 'DD4440', 'DD4450C', 'DD4450P']),
    # 基士得耶 Gestetner
    ('基士得耶', 'CPT11', ['CP6401', 'CP6402', 'CP6403', 'CP6254P', 'CP6450', 'CP6451',
                          'CP6452', 'CP6453', 'CP6454', 'CP6455']),
    ('基士得耶', 'CP6301', ['CP6201C', 'CP6202C', 'CP6301C']),
    # 得宝 DUPLO（来源：DUPLO 山东官网耗材页、速印机耗材对照表）
    ('得宝', 'DE84', ['DP-E1200', 'DP-E1205']),
    ('得宝', 'DE84R', ['DP-E1200Z']),
    ('得宝', 'K84', ['DP-K5200', 'DP-K5205', 'DP-K5500', 'DP-K5505', 'DP-K7205', 'DP-K7505']),
    ('得宝', 'K84R', ['DP-K5200Z', 'DP-K5500Z']),
    ('得宝', 'K84SP', ['DP-K8505']),
    ('得宝', '514', ['DP2050', 'DP3100', 'DP3300', 'DP31S', 'DP31E', 'DP33S', 'DP33E',
                     'DP23S', 'DP24S', 'DP3060', 'DP3070', 'DP3080', 'DP3085']),
    ('得宝', 'DP671', ['DP670', 'DP671', 'DP672', 'DP673']),
    ('得宝', 'DP871', ['DP871', 'DP872', 'DP873']),
    ('得宝', 'DP580', ['DP3060', 'DP3070', 'DP3080', 'DP3085']),
    # 佳文 CAVON（来源：佳文耗材规格页、政府采购商品页）
    ('佳文', 'C-323', ['326', '336', '526', '536', '625', '636', '725', '736']),
    ('佳文', 'C-32GA', ['326', '336', '526', '536', '625', '636', '725', '736']),
    ('佳文', 'C-413S', ['VC277CS', 'VC376CS', 'VC575CS']),
    ('佳文', 'C-41GBS', ['VC277CS', 'VC376CS', 'VC575CS', 'VC676CS', 'VC686CS']),
    ('佳文', 'C-423', ['VC676C', 'VC686C', 'VC770C', 'VC772C', 'VC776C', 'VC765T',
                      'VC795T', 'VC676CS', 'VC686CS', 'VC772CS', 'VC776CS', 'VC765TS']),
    ('佳文', 'C-41GB', ['VC676C', 'VC686C', 'VC770C', 'VC772C', 'VC776C', 'VC765T',
                       'VC795T']),
]

# 鼓粉分离里的粉盒 / 硒鼓判定：先按型号前缀，个别型号单独指定
ROLE_EXACT = {
    ('惠普', '118A'): '粉盒', ('惠普', '132A'): '硒鼓',
    ('惠普', '18A'): '粉盒', ('惠普', '19A'): '硒鼓',
    ('惠普', '30A'): '粉盒', ('惠普', '32A'): '硒鼓',
}

ROLE_RULES = {
    '兄弟': [(r'^TN', '粉盒'), (r'^DR', '鼓架')],
    '联想': [(r'^LT', '粉盒'), (r'^LD', '鼓架')],
    '京瓷': [(r'^TK', '粉盒'), (r'^DK', '硒鼓')],
    '三星': [(r'^MLT-D', '粉盒'), (r'^MLT-R', '硒鼓')],
    '柯尼卡美能达': [(r'^TN', '粉盒'), (r'^DR', '硒鼓')],
    '震旦': [(r'^ADDT', '粉盒'), (r'^ADDV', '硒鼓')],
    '奔图': [(r'^TL', '粉盒'), (r'^DL', '硒鼓')],
    '富士施乐': [(r'^CT', '粉盒')],
    '光电通': [(r'^T-', '粉盒'), (r'^D-', '硒鼓')],
}


def role_of(brand, code):
    if not code or '｜' in code:
        return ''
    r = ROLE_EXACT.get((brand, code))
    if r:
        return r
    for pat, role in ROLE_RULES.get(brand, []):
        if re.match(pat, code, re.I):
            return role
    return ''


def slim(codes):
    """去重：TN-2325 与 TN-2385 都包含在 TN-2325/TN-2385 里时，只留合并的那一个"""
    codes = sorted(set(codes), key=lambda x: (len(x), x))
    keep = []
    for c in codes:
        toks = set(t.strip() for t in c.split('/') if t.strip())
        covered = False
        for k in keep:
            if toks <= set(t.strip() for t in k.split('/') if t.strip()):
                covered = True
                break
        if not covered:
            keep = [k for k in keep
                    if not (set(t.strip() for t in k.split('/') if t.strip()) <= toks)]
            keep.append(c)
    return keep


def merge_drum_toner(data):
    """鼓粉分离：同一机型有 1 个粉盒 + 1 个硒鼓时，合并成「粉盒 X｜硒鼓 Y」一条"""
    m2roles = {}
    for (b, c), ms in data.items():
        r = role_of(b, c)
        if not r:
            continue
        r = '硒鼓' if r == '鼓架' else r      # 鼓架按硒鼓处理，只是称呼不同
        for m in ms:
            m2roles.setdefault((b, m), {}).setdefault(r, []).append(c)

    merged = {}
    for (b, m), roles in m2roles.items():
        toners = slim([c for c in roles.get('粉盒', []) if '+' not in c])
        drums = slim(roles.get('硒鼓', []))
        if not toners or not drums:
            continue
        if not ((len(toners) <= 3 and len(drums) <= 1) or
                (len(toners) == 1 and len(drums) <= 3)):
            continue
        dname = '鼓架' if b in ('兄弟', '联想') else '硒鼓'
        key = (b, '粉盒 ' + '/'.join(toners) + '｜' + dname + ' ' + '/'.join(drums))
        merged.setdefault(key, set()).add(m)

    for (b, c), ms in list(merged.items()):
        for (bb, cc), src in list(data.items()):
            if bb != b:
                continue
            if role_of(b, cc) in ('粉盒', '硒鼓', '鼓架'):
                hit = src & ms
                if hit:
                    src -= hit
                    if not src:
                        del data[(bb, cc)]

    for key, ms in merged.items():
        data.setdefault(key, set()).update(ms)
    return len(merged)


def main():
    d = json.load(open('data.json', encoding='utf-8'))
    data = {}
    for b, c, ms in d['groups']:
        data.setdefault((b, c), set()).update(x for x in ms.split(';') if x)

    for (b, c), dst in ALIAS.items():
        if (b, c) in data:
            data.setdefault((b, dst), set()).update(data.pop((b, c)))

    for b, c, ms in CURATED:
        data.setdefault((b, c), set()).update(ms)

    n_merge = merge_drum_toner(data)

    groups = []
    for (b, c), ms in data.items():
        ordered = sorted(ms, key=lambda x: (len(x), x))
        groups.append([b, c, ';'.join(ordered)])
    groups.sort(key=lambda g: (g[0], g[1]))

    pairs = sum(len(g[2].split(';')) for g in groups)
    models = len({m for g in groups for m in g[2].split(';')})

    d['groups'] = groups
    json.dump(d, open('data.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))

    lines = ['\ufeff品牌,机型,耗材型号']
    for b, c, ms in groups:
        for m in ms.split(';'):
            lines.append('%s,%s,%s' % (b, m, c))
    open('printer-toner.csv', 'w', encoding='utf-8').write('\n'.join(lines))

    meta = json.load(open('meta.json', encoding='utf-8'))
    meta['version'] = d.get('version', meta.get('version'))   # 版本号以 data.json 为准，避免并发构建写歪
    meta['groups'] = len(groups)
    meta['pairs'] = pairs
    meta['models'] = models
    json.dump(meta, open('meta.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))

    print('china_extra: merged %d groups, total %d groups %d pairs %d models, version %s'
          % (n_merge, len(groups), pairs, models, meta.get('version')))


if __name__ == '__main__':
    main()
