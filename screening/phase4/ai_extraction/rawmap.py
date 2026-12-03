"""build_result_xlsx の正規化した位置 → 元の本文の位置。"""
import re, sys, pathlib
AE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AE))
import recall_compare as rc
G = rc.load('claude-sonnet-5-5')
nh, TXT = G['nh'], G['TXT']
_cache = {}
def raw_map(rid):
    if rid in _cache: return _cache[rid]
    t = (TXT / f'{rid}.txt').read_text(encoding='utf-8')
    m = list(re.finditer(r'^\[p\.(\d+)\]\s*$', t, flags=re.M))
    mp, bad = [], 0
    for j, x in enumerate(m):
        a = x.end(); b = m[j+1].start() if j+1 < len(m) else len(t)
        seg = t[a:b]; out = []
        for i, ch in enumerate(seg):
            for _ in nh(ch): out.append(a + i)
        if len(out) != len(nh(seg)): bad += 1
        mp += out
    _cache[rid] = (t, mp, bad)
    return _cache[rid]
def raw_span(rid, a, b):
    t, mp, _ = raw_map(rid)
    return mp[a], mp[b-1] + 1
