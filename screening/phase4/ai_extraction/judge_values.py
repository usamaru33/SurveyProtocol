"""v0.9.1 の「実験ごとの値」が正しいかを、試しに LLM に判定させる(参考の集計用)。
**値の記入・採否・分類・人の確認の代わりには使わない**(rule.md Rev.35。12/14 著者: メインの判断には用いない)。
結果は担当者に渡すシートに載せない。

1 論文 = 1 回の呼び出し。全文(参考文献を除く。run_locate.py と同じ)と、その論文で抽出した値を渡す。
渡す値: 3 回のうち 2 回以上で一致した値(agree3 = 3 回とも / agree2 = 2 回)。3 回ともばらばらのセル(split)は
3 つの値をすべて渡し、それぞれを判定させる。実験の数が run で違う論文は run1 の実験を使う。
判定: correct / incorrect / cannot_tell。incorrect なら正しい値と根拠の引用。

使い方: python -X utf8 judge_values.py <model_dir> <出力.json> [--dry] [--workers N] [--ids ids.txt]
"""
import json, subprocess, tempfile, sys, pathlib, collections, concurrent.futures as cf
from verify_locate import load, TXT, HERE
from run_locate import trim_references
from check_values import COLS, MCOLS, key

SYS = 'You check, for a systematic review, whether values extracted from a research paper are correct.'
P91 = (HERE / 'prompt_v0.9.1.txt').read_text(encoding='utf-8')
COLDEF = P91[P91.index('Special values'):P91.index('\nOutput\n')]


def cells_for(rid, data):
    runs = sorted(data)
    exps = {k: (data[k].get(rid) or {}).get('experiments') or [] for k in runs}
    n = {k: len(v) for k, v in exps.items()}
    same_n = len(set(n.values())) == 1
    base = exps[runs[0]]
    out = []

    def add(exp_i, label, col, vals):
        ks = [key(v) for v in vals]
        c = collections.Counter(ks)
        top, cnt = c.most_common(1)[0]
        if cnt >= 2:
            v = vals[ks.index(top)]
            out.append(dict(exp=exp_i, exp_label=label, column=col, value=v, agreement=f'agree{cnt}'))
        else:
            for j, v in enumerate(vals):
                out.append(dict(exp=exp_i, exp_label=label, column=col, value=v, agreement='split', run=runs[j]))

    for i, e in enumerate(base):
        label = e.get('exp_label', f'#{i + 1}')
        for c in COLS:
            vals = [((exps[k][i] if same_n else e).get(c) or {}).get('value') for k in runs] if same_n else [(e.get(c) or {}).get('value')]
            if not same_n:
                out.append(dict(exp=i + 1, exp_label=label, column=c, value=vals[0], agreement='nexp_differ'))
            else:
                add(i + 1, label, c, vals)
        ms = {k: (exps[k][i].get('manipulations') or []) if same_n else [] for k in runs}
        m_same = same_n and len({len(v) for v in ms.values()}) == 1
        for j, m in enumerate(e.get('manipulations') or []):
            scaled = (m.get('scaled') or {}).get('quote', '')
            for c in MCOLS[:-1]:  # factor_raw は書き写しなので判定しない
                col = f'm{j + 1}.{c}'
                if m_same:
                    add(i + 1, label, col, [(ms[k][j].get(c) or {}).get('value') for k in runs])
                else:
                    out.append(dict(exp=i + 1, exp_label=label, column=col, value=(m.get(c) or {}).get('value'),
                                    agreement='nmanip_differ'))
                out[-1]['scaled'] = scaled
    for n_, x in enumerate(out, 1):
        x['cid'] = n_
    return out


def prompt(rid, cells):
    text = trim_references((TXT / f'{rid}.txt').read_text(encoding='utf-8'))[0]
    rows = []
    for x in cells:
        extra = f' (manipulated quantity: "{x["scaled"]}")' if x.get('scaled') else ''
        rows.append(f'{x["cid"]}. {x["exp_label"]} / {x["column"].split(".")[-1]}{extra}: {json.dumps(x["value"], ensure_ascii=False)}')
    return (f'<paper record_id="{rid}">\n{text}\n</paper>\n\n'
            'Another model read the paper above and recorded the values below, one per numbered line, for each '
            'experiment the paper reports. Check each value against the whole paper, using the column '
            'definitions and the special values below, and decide whether it is correct.\n\n'
            f'{COLDEF}\n\n'
            'Values to check\n' + '\n'.join(rows) + '\n\n'
            'For each numbered value, give "correct", "incorrect", or "cannot_tell" (the paper is ambiguous, or the '
            'column definition does not settle it). If incorrect, give the value you think is correct under the '
            'definitions, and one short verbatim quotation from the paper that shows it. The same column may '
            'appear more than once with different values for the same experiment; judge each one separately.\n\n'
            'Output only JSON, with no preamble:\n'
            '[{"id": 1, "verdict": "correct"}, {"id": 2, "verdict": "incorrect", "correct_value": 24, '
            '"quote": "<verbatim text>", "reason": "<one short sentence>"}, ...]')


def call(rid, cells):
    p = prompt(rid, cells)
    cmd = ['claude', '-p', '--model', 'claude-sonnet-5-5', '--system-prompt', SYS, '--tools', '', '--strict-mcp-config',
           '--output-format', 'json']
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run(cmd, input=p.encode('utf-8'), capture_output=True, cwd=td, timeout=1500)
    res = json.loads(r.stdout.decode('utf-8'))
    t = res.get('result', '')
    v = json.loads(t[t.index('['):t.rindex(']') + 1], strict=False)
    return rid, v, res.get('total_cost_usd', 0)


def main():
    model, dst = sys.argv[1], pathlib.Path(sys.argv[2])
    workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 4
    data = {k: load(model, k) for k in ['1', '2', '3']}
    rids = sorted(data['1'])
    if '--ids' in sys.argv:
        rids = [l.strip() for l in open(sys.argv[sys.argv.index('--ids') + 1]) if l.strip()]
    cells = {rid: cells_for(rid, data) for rid in rids}
    if '--dry' in sys.argv:
        chars = sum(len(prompt(r, c)) for r, c in cells.items())
        cnt = collections.Counter(x['agreement'] for c in cells.values() for x in c)
        print('papers', len(rids), 'cells', sum(map(len, cells.values())), dict(cnt), 'prompt chars', chars)
        return
    done = json.loads(dst.read_text(encoding='utf-8')) if dst.exists() else {}
    todo = [r for r in rids if r not in done]
    cost = 0
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(call, r, cells[r]): r for r in todo}
        for f in cf.as_completed(futs):
            r = futs[f]
            try:
                _, v, c = f.result()
            except Exception as e:
                print(r, 'FAILED', e)
                continue
            vd = {x['id']: x for x in v}
            done[r] = [dict(x, **{k: vd.get(x['cid'], {}).get(k) for k in ('verdict', 'correct_value', 'quote', 'reason')}) for x in cells[r]]
            cost += c
            dst.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding='utf-8')
            print(r, 'ok', round(c, 3))
    print('papers done', len(done), '/', len(rids), 'cost this run', round(cost, 2))


if __name__ == '__main__':
    main()
