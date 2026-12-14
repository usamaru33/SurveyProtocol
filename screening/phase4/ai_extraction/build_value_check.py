"""Rev.35 の「人が確かめるシート」を作る(決定論的。LLM は使わない)。

確かめるセル:
  - 3 回で値が食い違ったセル(全件)
  - 実験の数が回ごとに違う論文は、論文の全セル
  - 操作の数が回ごとに違う実験は、その実験の操作のセル全部
  - 根拠の引用が全文に見つからなかったセル(rule.md §Phase 4: 担当者が原文で確かめる)
  - 3 回とも一致したセルから無作為に 10%(列ごとに 10% を切り上げ。乱数の種は SEED で固定)
judge_values.py(AI による試しの判定)の結果は使わない・載せない。

使い方: python -X utf8 build_value_check.py <model_dir>
出力: ../extraction/value_check/value_check_cells.csv(全セルと、確かめる対象かどうか)
      ../extraction/value_check/value_check_<担当者>.xlsx(担当者 = assignment.csv の extractor)
"""
import csv, json, math, random, sys, collections, pathlib
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from verify_locate import load, HERE
from check_values import COLS, key

SEED = 20261214
RATE = 0.10
MC = ['direction', 'factor_min', 'factor_max', 'factor_levels']  # factor_raw は比べない(参考として横に出す)
OUT = HERE.parent / 'extraction' / 'value_check'
REASON = {
    'differ': '3回で食い違い',
    'nexp_differ': '実験の数が回ごとに違う(論文全体)',
    'nmanip_differ': '操作の数が回ごとに違う',
    'quote_not_found': '引用が本文に見つからない',
    'sample': '一致したセルの無作為 10%',
}
COLJA = {
    'n_total': '参加者数(除外前)', 'n_analyzed': '分析した人数', 'n_female': '女性の人数', 'age_mean': '平均年齢',
    'age_group': '年齢層', 'sample_source': '対象者', 'hmd': 'HMD', 'social': '他者のアバター',
    'indiv_diff': '個人差', 'null_effect': '効果なしの条件', 'direction': '方向', 'factor_min': '倍率(最小)',
    'factor_max': '倍率(最大)', 'factor_levels': '水準の数',
}


def show(v):
    if v is None:
        return ''
    if v == 'none':
        return 'none'
    if isinstance(v, list):
        return ', '.join(map(str, v))
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def get(exp, col, m=None):
    """col の {value, quote, page}。無ければ None。"""
    if exp is None:
        return None
    if m is None:
        return exp.get(col)
    ms = exp.get('manipulations') or []
    return ms[m].get(col) if m < len(ms) else None


def notfound_set(model):
    s = set()
    p = HERE / 'runs' / model / 'values_check.csv'
    for r in csv.DictReader(open(p, encoding='utf-8-sig')):
        if r['status'] == 'QUOTE_NOT_FOUND':
            s.add((r['record_id'], r['exp'], r['column']))
    return s


def cells(model):
    data = {k: load(model, k) for k in ['1', '2', '3']}
    nf = notfound_set(model)
    out = []
    for rid in sorted(data['1']):
        exps = [(data[k].get(rid) or {}).get('experiments') or [] for k in '123']
        nexp_diff = len({len(e) for e in exps}) > 1
        for i in range(max(map(len, exps))):
            ex = [e[i] if i < len(e) else None for e in exps]
            label = next((x.get('exp_label', '') for x in ex if x), '')
            todo = [(c, None) for c in COLS]
            nms = [len((x or {}).get('manipulations') or []) for x in ex]
            nm_diff = len(set(nms)) > 1
            todo += [(c, m) for m in range(max(nms)) for c in MC]
            for c, m in todo:
                vs = [get(x, c, m) for x in ex]
                vals = [(v or {}).get('value') for v in vs]
                colname = c if m is None else f'm{m + 1}.{c}'
                keys = [key(v) if v is not None else '<なし>' for v in vals]
                agree = len(set(keys)) == 1
                if nexp_diff:
                    reason = 'nexp_differ'
                elif m is not None and nm_diff:
                    reason = 'nmanip_differ'
                elif not agree:
                    reason = 'differ'
                elif (rid, str(i + 1), colname) in nf:
                    reason = 'quote_not_found'
                else:
                    reason = ''  # 3 回一致 → 無作為抽出の候補
                sc = get(ex[0], 'scaled', m) if m is not None else None
                raw = get(ex[0], 'factor_raw', m) if m is not None else None
                out.append(dict(
                    record_id=rid, exp=i + 1, exp_label=label, column=colname, base_column=c,
                    agree3=int(agree and not nexp_diff and not (m is not None and nm_diff)),
                    reason=reason,
                    **{f'value{j + 1}': show(vals[j]) for j in range(3)},
                    **{f'quote{j + 1}': (vs[j] or {}).get('quote', '') or '' for j in range(3)},
                    **{f'page{j + 1}': show((vs[j] or {}).get('page')) for j in range(3)},
                    scaled=(sc or {}).get('quote', '') if isinstance(sc, dict) else '',
                    factor_raw=show((raw or {}).get('value')) if isinstance(raw, dict) else '',
                ))
    return out


def sample(rows):
    pool = collections.defaultdict(list)
    for i, r in enumerate(rows):
        if r['agree3'] and not r['reason']:
            pool[r['base_column']].append(i)
    rng = random.Random(SEED)
    picked = {}
    for col in sorted(pool):
        n = math.ceil(len(pool[col]) * RATE)
        for i in rng.sample(pool[col], n):
            rows[i]['reason'] = 'sample'
        picked[col] = (n, len(pool[col]))
    return picked


def write_xlsx(path, rows, titles):
    wb = Workbook()
    ws = wb.active
    ws.title = '確認'
    head = ['No', 'record_id', 'タイトル', '実験', '実験ラベル', '列', '列(日本語)', '確かめる理由',
            'AI 1回目', 'AI 2回目', 'AI 3回目', '根拠 1回目', '頁1', '根拠 2回目', '頁2', '根拠 3回目', '頁3',
            '何を変えたか(AI の引用)', 'factor_raw(1回目)', '正しい値', '判定', 'メモ']
    ws.append(head)
    for n, r in enumerate(rows, 1):
        same = r['reason'] in ('sample', 'quote_not_found')
        ws.append([n, r['record_id'], titles.get(r['record_id'], ''), r['exp'], r['exp_label'], r['column'],
                   COLJA.get(r['base_column'], r['base_column']), REASON[r['reason']],
                   r['value1'], r['value2'], r['value3'],
                   r['quote1'], r['page1'],
                   '' if same else r['quote2'], '' if same else r['page2'],
                   '' if same else r['quote3'], '' if same else r['page3'],
                   r['scaled'], r['factor_raw'], '', '', ''])
    widths = [5, 12, 30, 5, 14, 16, 14, 20, 12, 12, 12, 50, 5, 40, 5, 40, 5, 30, 20, 14, 16, 30]
    for i, w in enumerate(widths):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w
    for c in ws[1]:
        c.font = Font(bold=True)
    fill = PatternFill('solid', fgColor='FFF2CC')
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
        for c in row[19:22]:
            c.fill = fill
    ws.freeze_panes = 'G2'
    ws.auto_filter.ref = ws.dimensions
    dv = DataValidation(type='list', formula1='"AIの値で正しい,AIの値が誤り,判断できない"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f'U2:U{len(rows) + 1}')

    h = wb.create_sheet('説明')
    for line in [
        '抽出した値(事実の列)を人が確かめるシート(Rev.35)。AI が 3 回抽出した値を並べています。',
        '',
        '書くところ(黄色の列):',
        '  正しい値: 原文で確かめた値。AI の値で正しければ空欄でよい。選択肢と NR / NA / HOLD の決まりは docs/extraction_codebook_draft.md と同じ。',
        '  判定: AIの値で正しい / AIの値が誤り / 判断できない。3 回で食い違ったセルは「正しい値」を必ず書き、判定は空欄でよい。',
        '  メモ: 迷ったこと。協議したいものは「協議」と書く。',
        '',
        '確かめる理由:',
        '  3回で食い違い / 実験の数・操作の数が回ごとに違う: 原文を読んで正しい値を書く(全件)。',
        '  引用が本文に見つからない: 引用を原文で確かめ、値が正しいかを判定する(全件)。',
        '  一致したセルの無作為 10%: 3 回とも同じ値だったセルから列ごとに 10% を抜いたもの。誤り率を論文で報告する。',
        '    列ごとの誤り率が 5% を超えたら、その列の全件を確かめる(Rev.35 で事前に固定した基準)。',
        '',
        '数字は引用ではなく原文で確かめてください(AI が写し間違える例がある)。',
        '実験の数が回ごとに違う論文は、実験の対応が回ごとにずれていることがあります。論文全体を読んで実験ごとに書いてください。',
        '分類の材料になる列(操作対象・部位・体形・手がかり・課題・測定・帰属)は、このシートではなく抽出シートで人が書きます。',
        f'無作為抽出の乱数の種: {SEED}',
    ]:
        h.append([line])
    h.column_dimensions['A'].width = 140
    wb.save(path)


def main():
    model = sys.argv[1]
    rows = cells(model)
    picked = sample(rows)
    assign = {r['record_id']: r for r in csv.DictReader(open(HERE.parent / 'assignment.csv', encoding='utf-8-sig'))}
    titles = {k: v['title'] for k, v in assign.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0].keys()) + ['extractor', 'check']
    with open(OUT / 'value_check_cells.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        for r in rows:
            w.writerow(dict(r, extractor=assign[r['record_id']]['extractor'], check=int(bool(r['reason']))))
    by = collections.defaultdict(list)
    for r in rows:
        if r['reason']:
            by[assign[r['record_id']]['extractor']].append(r)
    for who, rs in sorted(by.items()):
        write_xlsx(OUT / f'value_check_{who}.xlsx', rs, titles)
    print('cells', len(rows), 'to check', sum(map(len, by.values())))
    print('by reason', dict(collections.Counter(r['reason'] or '-' for r in rows)))
    print('by extractor', {k: len(v) for k, v in by.items()},
          'papers', {k: len({r['record_id'] for r in v}) for k, v in by.items()})
    print('sample per column (picked / agreed):', picked)


if __name__ == '__main__':
    main()
