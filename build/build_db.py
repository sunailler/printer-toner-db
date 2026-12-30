import csv,collections,re,json,os,datetime,urllib.request

SRC_URL='https://chusiprint.com/downloads/chusiprint-full-catalog.csv'
CSV='catalog.csv'
if not os.path.exists(CSV):
    print('downloading', SRC_URL)
    req=urllib.request.Request(SRC_URL, headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=120) as r, open(CSV,'wb') as f:
        f.write(r.read())
print('csv bytes', os.path.getsize(CSV))
rows=list(csv.DictReader(open(CSV,encoding='utf-8-sig')))

CN={'HP':'惠普','Brother':'兄弟','Canon':'佳能','Epson':'爱普生','EPSON':'爱普生','Kyocera':'京瓷',
 'Lexmark':'利盟','Xerox':'施乐','Fuji Xerox':'富士施乐','Fujifilm':'富士胶片','Ricoh':'理光',
 'Pantum':'奔图','Samsung':'三星','OKI':'OKI','Konica Minolta':'柯尼卡美能达','Dell':'戴尔',
 'Sharp':'夏普','UTAX':'UTAX','Toshiba':'东芝','Mimaki':'Mimaki','Olivetti':'好利获得',
 'Deli':'得力','Kodak':'柯达','Katusha':'Katusha','F+imaging':'F+imaging','Triumph Adler':'凯旋',
 'Gestetner':'基士得耶','Panasonic':'松下'}
BAD={'Other','Epson/Canon/HP/Lexmark','Universal'}

def split_models(s):
    s=s.replace('；','|').replace(';','|').replace('／','/')
    out=[]
    for g in [x.strip() for x in s.split('|') if x.strip()]:
        prev=None
        last=None
        for t in [x.strip() for x in g.split('/') if x.strip()]:
            if re.fullmatch(r'\d+[A-Za-z]?',t) and prev:
                t=prev+t
            elif re.fullmatch(r'[A-Za-z]{1,3}',t) and last and re.search(r'\d',last):
                # 目录里的省略写法：M304/M404n/dn/dw → M404dn
                t=re.sub(r'[A-Za-z]+$','',last)+t
            else:
                m=re.match(r'^([A-Za-z][A-Za-z\-\s]*[-\s])',t)
                prev=m.group(1) if (m and re.search(r'\d',t)) else None
            out.append(t); last=t
    return out

def strip_brand(m,brand):
    for pre in (brand,CN.get(brand,''),'Hewlett Packard','Konica Minolta','Fuji Xerox','HP','Brother',
                'Canon','Epson','Kyocera','Ricoh','Samsung','Xerox','Lexmark','OKI','Pantum','Dell',
                'Sharp','Toshiba'):
        if pre and m.lower().startswith(pre.lower()+' '):
            return m[len(pre)+1:].strip()
    return m

def clean(m):
    m=re.sub(r'^\([^)]*\)\s*','',m)          # 去掉括号前缀
    m=m.replace('：',' ').replace(':',' ')
    m=re.sub(r'\s+',' ',m).strip(' ,.;')
    if any(ch in m for ch in ['！','？','应用','apply']): return ''
    return m

data=collections.defaultdict(set)
for r in rows:
    brand=r['Brand']
    if brand in BAD: continue
    code=(r['OEM Code'] or '').strip()
    if not code or len(code)>28: continue
    b=CN.get(brand,brand)
    for m in split_models(r['Compatible Printers'] or ''):
        m=strip_brand(clean(m),brand)
        if len(m)<2 or len(m)>48: continue
        if not re.search(r'\d',m): continue
        data[(b,code)].add(m)

# 合并精选中文市场数据（补充 L3158/M7400/M126a 等被目录漏掉的机型）
curated=[
 ('惠普','88A',['M1136','M126a','M128fn','M1213nf','P1007','P1008','P1106','P1108']),
 ('惠普','110A',['136a','136w','136nw','108a','108w','138pnw']),
 ('惠普','12A',['1020plus','M1005','1010','1018','3050','3052','3055']),
 ('惠普','106A',['1188a','1188w','103a','1136w']),
 ('惠普','30A',['M203d','M203dn','M203dw','M227fdn','M227fdw']),
 ('惠普','26A',['M402d','M402dn','M402dw','M426fdn','M426fdw']),
 ('佳能','CRG-303',['LBP2900','LBP2900+','LBP3000']),
 ('佳能','CRG-912',['LBP3018','LBP3108','MF4010','MF4012','MF4120','MF4320d','MF4350d','MF4370dn']),
 ('佳能','CRG-925',['LBP6000','LBP6018','LBP6020','MF3010','MF4410','MF4412','MF4450','MF4452']),
 ('佳能','CRG-337',['MF211','MF212w','MF215','MF216n','MF217w','MF223d','MF226dn','MF229dw']),
 ('佳能','CRG-052',['LBP212dw','LBP214dw','MF421dw','MF423dw','MF425dw','MF426dw']),
 ('佳能','GI-890',['G1810','G2810','G3810','G4810','G5080']),
 ('佳能','PG-845/CL-846',['MG2580','MG2580s','MG2980','MG3080','MG3580','MG3680','E408','E418','E468','E478']),
 ('爱普生','004',['L3151','L3153','L3156','L3158','L3118','L3119','L1118','L1119','L5198']),
 ('爱普生','002',['L4158','L4168','L4156','L4166','L4169','L6198']),
 ('爱普生','672',['L301','L303','L351','L353','L358','L360','L363','L365','L380','L383','L385','L1300']),
 ('兄弟','TN-2215',['HL-2240D','HL-2250DN','MFC-7360','MFC-7470D','MFC-7860DN','DCP-7057','DCP-7060D']),
 ('兄弟','DR-2250',['HL-2240D','HL-2250DN','MFC-7360','MFC-7470D','DCP-7057','DCP-7060D']),
 ('兄弟','TN-2325',['HL-2260','HL-2260D','HL-2560DN','DCP-7080','DCP-7080D','DCP-7180DN','MFC-7380','MFC-7480D']),
 ('兄弟','DR-2350',['HL-2260','HL-2260D','HL-2560DN','DCP-7080','DCP-7080D','DCP-7180DN','MFC-7380','MFC-7480D']),
 ('兄弟','TN-1035',['HL-1118','HL-1208','DCP-1518','DCP-1608','MFC-1813','MFC-1818','MFC-1906','MFC-1908']),
 ('联想','LD2441',['M7400','M7400D','M7450','M7450F','M7600','M7600D','M7650DF','LJ2400','LJ2400L']),
 ('联想','LT2441',['M7400','M7400D','M7450','M7450F','M7600','M7600D','M7650DF','LJ2400','LJ2400L']),
 ('联想','LD2451',['M7605D','M7615DNA','M7655DHF','M7675DXF','LJ2405D','LJ2605D','LJ2655DN']),
 ('联想','LT2451',['M7605D','M7615DNA','M7655DHF','M7675DXF','LJ2405D','LJ2605D','LJ2655DN']),
 ('奔图','PD-201',['P2200','P2200W','P2500','P2500W','P2600','M6500','M6550','M6600','M6700D','M6800FDW']),
 ('奔图','TL-413',['P3300DN','P3302DN','M7100DN','M7105DN','M7200FDW','M7300FDW']),
 ('奔图','DL-413',['P3300DN','P3302DN','M7100DN','M7105DN','M7200FDW','M7300FDW']),
 ('理光','MP 2014C',['MP 2014','MP 2014D','MP 2014AD','M2701']),
 ('京瓷','TK-1113',['FS-1040','FS-1060DN','FS-1025MFP','FS-1125MFP','P1025d']),
 ('三星','MLT-D101S',['ML-2160','ML-2165','SCX-3400','SCX-3405','SF-760P']),
 ('三星','MLT-D111S',['M2020','M2021','M2070','M2070W','M2071']),
]
def nkey(x): return re.sub(r'[^A-Z0-9]','',x.upper())
idx={}
for (b,c) in list(data.keys()):
    idx.setdefault((b,nkey(c)),(b,c))
for b,c,ms in curated:
    k=(b,nkey(c))
    real=idx.get(k,(b,c))
    idx[k]=real
    for m in ms: data[real].add(m)

# 输出
groups=[]
for (b,c),ms in data.items():
    ms=sorted(ms,key=lambda x:(len(x),x))
    groups.append([b,c,';'.join(ms)])
groups.sort(key=lambda g:(g[0],g[1]))

old=0
if os.path.exists('meta.json'):
    try: old=int(json.load(open('meta.json',encoding='utf-8')).get('version',0))
    except Exception: old=0
version=old+1
today=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
models=len({m for g in groups for m in g[2].split(';')})
pairs=sum(len(g[2].split(';')) for g in groups)

json.dump({'version':version,'updated':today,'groups':groups},
          open('data.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))

lines=['\ufeff品牌,机型,耗材型号']
for g in groups:
    for m in g[2].split(';'):
        lines.append('%s,%s,%s'%(g[0],m,g[1]))
open('printer-toner.csv','w',encoding='utf-8').write('\n'.join(lines))

json.dump({'version':version,'updated':today,'groups':len(groups),'pairs':pairs,
           'models':models,'data':'data.json'},
          open('meta.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('version',version,'groups',len(groups),'pairs',pairs,'models',models)
