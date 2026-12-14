"""v0.9(Rev.35)の「実験ごとの値」を検査する(決定論的。LLM は使わない)。

1. 形: experiments があるか、各列があるか、値の型と選択肢が決まりどおりか。
2. 根拠の引用: 各値の quote が全文テキストにあるか(verify_locate.py と同じ正規化。loose = 空白を無視)。
3. 3 回の一致: 実験は出てきた順で対応させる(実験の数が run で違う論文は別に数える)。
   列ごとに、3 回とも同じ値か / 食い違うかを数え、食い違ったセルを一覧にする。
   操作(manipulations)は、数が同じ run どうしで順に対応させて direction・factor_* を比べる。
   Rev.35: 食い違ったセルは全件を人が確かめる。一致したセルから 10% を抜いて人が確かめる。

使い方: python -X utf8 check_values.py <model_dir> [run 番号 ...]   (既定 1 2 3)
出力: runs/<model_dir>/values_check.csv(セルごと)、values_summary.txt
"""
import csv, json, sys, pathlib, collections
from verify_locate import HERE, load, pages, ws0

COLS = ['n_total', 'n_analyzed', 'n_female', 'age_mean', 'age_group', 'sample_source', 'hmd', 'social',
        'indiv_diff', 'null_effect']
MCOLS = ['direction', 'factor_min', 'factor_max', 'factor_levels', 'factor_raw']
SPECIAL = {'NR', 'NA', 'HOLD'}
CHOICES = {
    'age_group': {'adults', 'children', 'older_adults', 'mixed'},
    'sample_source': {'university', 'general', 'clinical'},
    'hmd': {'HTC_Vive', 'Vive_Pro', 'Rift_DK', 'Rift_CV1', 'Rift_S', 'Quest', 'Valve_Index', 'nVisor_SX111'},
    'social': {'present', 'absent'},
    'null_effect': {'yes', 'no'},
    'direction': {'enlarged', 'reduced', 'both'},
}
INTS = {'n_total', 'n_analyzed', 'n_female', 'factor_levels'}
NUMS = {'age_mean', 'factor_min', 'factor_max'}
INDIV = {'height', 'gender', 'age', 'bmi_body_shape', 'HOLD', 'none'}


def type_ok(col, v):
    if col == 'indiv_diff':
        if v == 'none' or (isinstance(v, str) and v in SPECIAL):  # "none" を配列にせず返すことがある(12/10 試し)
            return True
        return isinstance(v, list) and v and set(v) <= INDIV and ('none' not in v or v == ['none'])
    if isinstance(v, str) and v in SPECIAL:
        return True
    if col in INTS:
        return isinstance(v, int) and not isinstance(v, bool)
    if col in NUMS:
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    if col in CHOICES:
        return v in CHOICES[col]
    return isinstance(v, str)  # factor_raw


def key(v):
    if v == 'none':
        v = ['none']
    if isinstance(v, list):
        return tuple(sorted(map(str, v)))
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v)


def nohy(s):
    # 行末のハイフン分割(Institu-\ntional)を LLM がつなげて写すことがある。build_result_xlsx.py と同じくハイフンも無視
    return s.replace('-', '').replace('‐', '').replace('‑', '')


def quote_ok(q, full0):
    if not q:
        return None
    return nohy(ws0(q)) in full0


def main():
    model = sys.argv[1]
    runs = sys.argv[2:] or ['1', '2', '3']
    data = {k: load(model, k) for k in runs}
    rids = sorted(set().union(*[set(d) for d in data.values()]))
    rows, tot = [], collections.Counter()
    agree = collections.defaultdict(collections.Counter)  # col -> {'same','diff'}
    nexp_diff = []
    for rid in rids:
        _, full = pages(rid)
        full0 = nohy(ws0(full))
        exps = {}
        for k in runs:
            d = data[k].get(rid)
            if not d or not isinstance(d.get('experiments'), list):
                tot['no_experiments'] += 1
                rows.append([rid, k, '', '', '', 'NO_EXPERIMENTS', '', ''])
                continue
            exps[k] = d['experiments']
            for i, e in enumerate(d['experiments'], 1):
                cells = [(c, e.get(c)) for c in COLS]
                for j, m in enumerate(e.get('manipulations') or [], 1):
                    cells += [(f'm{j}.{c}', m.get(c)) for c in MCOLS]
                    sc = m.get('scaled') or {}
                    ok = quote_ok(sc.get('quote'), full0)
                    tot['quotes'] += 1
                    tot['quote_found'] += bool(ok)
                    rows.append([rid, k, i, f'm{j}.scaled', '', 'ok' if ok else 'QUOTE_NOT_FOUND', sc.get('quote', ''), sc.get('page')])
                for c, cell in cells:
                    base = c.split('.')[-1]
                    if not isinstance(cell, dict) or 'value' not in cell:
                        tot['missing_cell'] += 1
                        rows.append([rid, k, i, c, '', 'MISSING', '', ''])
                        continue
                    v = cell['value']
                    st = []
                    if not type_ok(base, v):
                        st.append('BAD_VALUE')
                        tot['bad_value'] += 1
                    ok = quote_ok(cell.get('quote'), full0)
                    if ok is not None:
                        tot['quotes'] += 1
                        tot['quote_found'] += ok
                        if not ok:
                            st.append('QUOTE_NOT_FOUND')
                    elif not (isinstance(v, str) and v in ('NR', 'NA', 'none')) and v != ['none']:
                        st.append('NO_QUOTE')
                        tot['no_quote'] += 1
                    tot['cells'] += 1
                    rows.append([rid, k, i, c, json.dumps(v, ensure_ascii=False), ' '.join(st) or 'ok',
                                 cell.get('quote', ''), cell.get('page')])
        # 3 回の一致
        if len(exps) < len(runs):
            continue
        ns = {k: len(v) for k, v in exps.items()}
        if len(set(ns.values())) > 1:
            nexp_diff.append(f'{rid} {ns}')
            tot['papers_nexp_differ'] += 1
            continue
        for i in range(ns[runs[0]]):
            for c in COLS:
                vals = [key((exps[k][i].get(c) or {}).get('value')) for k in runs]
                s = 'same' if len(set(vals)) == 1 else 'diff'
                agree[c][s] += 1
                if s == 'diff':
                    rows.append([rid, '/'.join(runs), i + 1, c, ' | '.join(map(str, vals)), 'RUNS_DIFFER', '', ''])
            ms = {k: exps[k][i].get('manipulations') or [] for k in runs}
            if len({len(v) for v in ms.values()}) > 1:
                agree['manipulations(count)']['diff'] += 1
                rows.append([rid, '/'.join(runs), i + 1, 'manipulations', str({k: len(v) for k, v in ms.items()}), 'RUNS_DIFFER', '', ''])
                continue
            agree['manipulations(count)']['same'] += 1
            for j in range(len(ms[runs[0]])):
                for c in MCOLS:
                    if c == 'factor_raw':  # 原文の書き写しで、写す範囲が run ごとに違うだけのことが多い。一致は数えない
                        continue
                    vals = [key((ms[k][j].get(c) or {}).get('value')) for k in runs]
                    s = 'same' if len(set(vals)) == 1 else 'diff'
                    agree[c][s] += 1
                    if s == 'diff':
                        rows.append([rid, '/'.join(runs), i + 1, f'm{j + 1}.{c}', ' | '.join(map(str, vals)), 'RUNS_DIFFER', '', ''])
    out = HERE / 'runs' / model
    with open(out / 'values_check.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['record_id', 'run', 'exp', 'column', 'value', 'status', 'quote', 'page'])
        w.writerows(rows)
    lines = [f'{model}  runs={runs}  papers={len(rids)}',
             f'cells={tot["cells"]}  bad_value={tot["bad_value"]}  missing_cell={tot["missing_cell"]}  no_quote={tot["no_quote"]}  no_experiments={tot["no_experiments"]}',
             f'quotes={tot["quotes"]}  found={tot["quote_found"]} ({tot["quote_found"] / max(tot["quotes"], 1):.1%})',
             f'実験の数が run で違う論文: {tot["papers_nexp_differ"]}'] + [f'  {x}' for x in nexp_diff] + ['', '列ごとの 3 回の一致(same / diff)']
    for c in COLS + ['manipulations(count)'] + MCOLS[:-1]:
        a = agree[c]
        n = a['same'] + a['diff']
        if n:
            lines.append(f'  {c:22s} {a["same"]:3d} / {a["diff"]:3d}   一致 {a["same"] / n:.0%}')
    tot_s = sum(a['same'] for a in agree.values())
    tot_n = sum(a['same'] + a['diff'] for a in agree.values())
    lines.append(f'  {"全体":22s} {tot_s:3d} / {tot_n - tot_s:3d}   一致 {tot_s / max(tot_n, 1):.0%}')
    (out / 'values_summary.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
