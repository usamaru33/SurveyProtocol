"""本番の抜き出し(担当者に渡す Excel の引用のまとまり)を、全件 LLM で点検する。
道具の点検用であり、値の記入・採否・分類には使わない(rule.md Rev.31)。判定は担当者用の Excel には載せない。

入力: build_handoff_xlsx.py --dump で書き出した JSON
判定: 各まとまりが、その項目の値を決める手がかりになるか(relevant / weak / irrelevant)。
      judge_quotes.py と同じ問い方・同じ項目の定義(prompt_v0.8.txt)・前後 400 字の文脈。
      1 回の呼び出しに同じ項目の 25 個まで。途中で止まっても、終わった束は飛ばして再開する。
使い方: python -X utf8 judge_handoff.py <passages.json> <出力.json> [--dry]
"""
import json, re, subprocess, tempfile, sys, pathlib, collections, concurrent.futures as cf
from rawmap import raw_map, raw_span, nh, AE

CHUNK = 25
SYS = 'You check, for a systematic review, whether quoted passages are relevant to a data-extraction item.'
P = (AE / 'prompt_v0.8.txt').read_text(encoding='utf-8')
items = P[P.index('Items ('):P.index('\nOutput')]
DEF = {m.group(1): ' '.join(m.group(2).split()) for m in re.finditer(r'^\d+\. (\w+): (.*?)(?=^\d+\. |\Z)', items, re.S | re.M)}

src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
ps = json.loads(src.read_text(encoding='utf-8'))
for i, p in enumerate(ps):
    p['pid'] = i
byf = collections.defaultdict(list)
for p in ps:
    byf[p['field']].append(p)
batches = {f'{f}#{k // CHUNK}': v[k:k + CHUNK] for f, v in byf.items() for k in range(0, len(v), CHUNK)}


def case(n, p):
    if p['span']:
        t, _, _ = raw_map(p['record_id'])
        a, b = raw_span(p['record_id'], *p['span'])
        return f'<case id="{n}" paper="{p["record_id"]}">\n{t[max(0, a - 400):a]}<<{t[a:b]}>>{t[b:b + 400]}\n</case>'
    return f'<case id="{n}" paper="{p["record_id"]}">\n(surrounding text unavailable)\n<<{p["text"]}>>\n</case>'


def prompt(key):
    f = key.split('#')[0]
    rows = [case(n, p) for n, p in enumerate(batches[key], 1)]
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
    # 文脈の切り出しが引用と合っているか(正規化して比べる)
    bad = 0
    for p in ps:
        if p['span']:
            t, _, _ = raw_map(p['record_id'])
            a, b = raw_span(p['record_id'], *p['span'])
            first = nh(p['text'].split('\n…\n')[0])
            bad += first[:30] not in nh(t[a:b])
    print('passages', len(ps), 'batches', len(batches), 'prompt chars', sum(len(prompt(k)) for k in batches), 'context mismatch', bad)
    sys.exit()

done = json.loads(dst.read_text(encoding='utf-8')) if dst.exists() else {}


def ask(key):
    cmd = ['claude', '-p', '--model', 'claude-sonnet-5-5', '--system-prompt', SYS, '--tools', '', '--strict-mcp-config',
           '--setting-sources', '', '--no-session-persistence', '--disable-slash-commands', '--output-format', 'json']
    for attempt in range(2):
        p = subprocess.run(cmd, input=prompt(key).encode('utf-8'), capture_output=True, cwd=tempfile.mkdtemp(), timeout=900)
        try:
            r = json.loads(p.stdout.decode('utf-8'))
            s = r['result']
            v = json.loads(s[s.index('['):s.rindex(']') + 1], strict=False)
            if sorted(x['id'] for x in v) == list(range(1, len(batches[key]) + 1)):
                return key, v, r.get('total_cost_usd', 0)
        except Exception as e:
            err = e
    return key, None, 0


todo = [k for k in batches if k not in done]
cost = 0
with cf.ThreadPoolExecutor(4) as ex:
    for key, v, c in ex.map(ask, todo):
        cost += c
        if v is None:
            print('FAILED', key, flush=True)
            continue
        done[key] = [dict(pid=batches[key][x['id'] - 1]['pid'], verdict=x['verdict'], reason=x.get('reason', ''), cost_share=c / len(v)) for x in v]
        dst.write_text(json.dumps(done, ensure_ascii=False, indent=0), encoding='utf-8')
        print(key, round(c, 3), flush=True)
print('batches done', len(done), '/', len(batches), 'cost this run', round(cost, 2))
