# -*- coding: utf-8 -*-
"""把 meta.json 与 data.json 对齐（版本号 / 组数 / 配对数 / 机型数）。
build.yml 里放在所有改数据脚本之后、提交之前，避免出现 data.json 已升级而 meta.json 落后，
导致 App 的「检查更新」一直提示已是最新的问题。
"""
import json

def N(s):
    return str(s).upper().replace(' ', '').replace('　', '')

def main():
    d = json.load(open('data.json', encoding='utf-8'))
    groups = d.get('groups', [])
    pairs = 0
    models = set()
    for g in groups:
        for m in str(g[2]).split(';'):
            m = m.strip()
            if not m:
                continue
            pairs += 1
            models.add(N(m))
    meta = {
        "version": d.get("version", 0),
        "updated": d.get("updated", ""),
        "groups": len(groups),
        "pairs": pairs,
        "models": len(models),
        "data": "data.json",
    }
    json.dump(meta, open('meta.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('meta_sync:', meta)

if __name__ == '__main__':
    main()
