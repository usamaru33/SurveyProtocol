"""v0.6 と v0.8 の抜き出しを LLM で点検する(道具の点検用。採否・分類には使わない)。
(1) 精度: 各版の 1 回目の引用から項目ごとに 15 個 → relevant / weak / irrelevant
(2) 取りこぼし: 自分以外の版が 3 回とも挙げたのに、その版が 3 回とも挙げなかった範囲から項目ごとに 10 個 → 同じ 3 段階
両版とも v0.8 の項目の定義で、同じ呼び出しの中に混ぜて(版は伏せて)判定させる。
使い方: python -X utf8 judge2.py [--dry]"""
import json, random, re, subprocess, tempfile, collections, sys, concurrent.futures as cf, pathlib
from rawmap import *
HERE = pathlib.Path(__file__).parent
VER = {'v0.6': 'claude-sonnet-5-5_v0.6', 'v0.8': 'claude-sonnet-5-5_v0.8'}
ALL = ['claude-sonnet-5-5', 'claude-sonnet-5-5_v0.5', 'claude-sonnet-5-5_v0.6', 'claude-sonnet-5-5_v0.8']
Gs = {m: rc.load(m) for m in ALL}; Rs = {m: rc.per_run(Gs[m]) for m in ALL}
F, ids = Gs[ALL[0]]['FIELDS'], Gs[ALL[0]]['ids']
P = (AE / 'prompt_v0.8.txt').read_text(encoding='utf-8')
items = P[P.index('Items ('):P.index('\nOutput')]
DEF = {m.group(1): ' '.join(m.group(2).split()) for m in re.finditer(r'^\d+\. (\w+): (.*?)(?=^\d+\. |\Z)', items, re.S | re.M)}
assert set(DEF) == set(F)
rng = random.Random(20261203)
core = {m: {(r, f): set.intersection(*(Rs[m][r, f, k] for k in '123')) for r in ids for f in F} for m in ALL}
def segs(s):
    out = []
    for i in sorted(s):
        if out and i == out[-1][1]: out[-1][1] = i + 1
        else: out.append([i, i + 1])
    return [tuple(x) for x in out if x[1] - x[0] >= 30]
cases = collections.defaultdict(list)   # field -> [(kind, ver, rid, (a, b))]
for v, m in VER.items():
    pool = collections.defaultdict(list)
    for rid, f, k, pg, q, st, iv in Gs[m]['quotes']:
        if k == '1' and iv: pool[f].append(('prec', v, rid, iv))
    miss = collections.defaultdict(list)
    for r in ids:
        for f in F:
            ref = set().union(*(core[o][r, f] for o in ALL if o != m))
            got = Rs[m][r, f, '1'] | Rs[m][r, f, '2'] | Rs[m][r, f, '3']
            for a, b in segs(ref - got): miss[f].append(('miss', v, r, (a, b)))
    for f in F:
        cases[f] += rng.sample(pool[f], min(15, len(pool[f]))) + rng.sample(miss[f], min(10, len(miss[f])))
for f in F: rng.shuffle(cases[f])
SYS = 'You check, for a systematic review, whether quoted passages are relevant to a data-extraction item.'
def prompt(f):
    rows = []
    for n, (kind, v, rid, iv) in enumerate(cases[f], 1):
        t, _, _ = raw_map(rid); a, b = raw_span(rid, *iv)
        rows.append(f'<case id="{n}" paper="{rid}">\n{t[max(0, a - 400):a]}<<{t[a:b]}>>{t[b:b + 400]}\n</case>')
    return (f'A model was asked to quote every passage of a VR research paper relevant to the item below. '
            f'Each case shows one passage between << and >>, with surrounding text from the paper.\n\n'
            f'Item "{f}": {DEF[f]}\n\n'
            'For each case, judge whether the passage between << and >> (not the surrounding text) helps a reviewer determine the value of this item for this paper:\n'
            '- "relevant": it states information needed for this item.\n'
            '- "weak": it is related to the topic of the item but does not itself give the information (e.g., only background, motivation, or another study).\n'
            '- "irrelevant": it has nothing to do with this item.\n'
            'Output only JSON: [{"id": 1, "verdict": "relevant|weak|irrelevant", "reason": "<at most 15 words>"}, ...]\n\n'
            + '\n\n'.join(rows))
if '--dry' in sys.argv:
    n = sum(len(c) for c in cases.values()); ch = sum(len(prompt(f)) for f in F)
    print('cases', n, collections.Counter((k, v) for c in cases.values() for k, v, *_ in c)); print('prompt chars', ch); sys.exit()
def ask(f):
    cmd = ['claude', '-p', '--model', 'claude-sonnet-5-5', '--system-prompt', SYS, '--tools', '', '--strict-mcp-config',
           '--setting-sources', '', '--no-session-persistence', '--disable-slash-commands', '--output-format', 'json']
    p = subprocess.run(cmd, input=prompt(f).encode('utf-8'), capture_output=True, cwd=tempfile.mkdtemp(), timeout=900)
    r = json.loads(p.stdout.decode('utf-8')); s = r['result']; v = json.loads(s[s.index('['):s.rindex(']') + 1])
    return f, v, r.get('total_cost_usd', 0)
out, cost = {}, 0
with cf.ThreadPoolExecutor(4) as ex:
    for f, v, c in ex.map(ask, F):
        cost += c
        out[f] = [dict(kind=cases[f][x['id'] - 1][0], ver=cases[f][x['id'] - 1][1], rid=cases[f][x['id'] - 1][2],
                       span=cases[f][x['id'] - 1][3], **x) for x in v]
        print(f, round(c, 3), flush=True)
json.dump(out, open(HERE / 'runs/judge_v06_v08.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('cost', round(cost, 2))
