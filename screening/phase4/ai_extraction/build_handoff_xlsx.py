"""抽出担当者に渡す Excel を作る(決定論的。AI は使わない)。rule.md Rev.31 の「3 回分の引用を重ねて担当者に見せる」の実装。

- 対象: provisional_decisions_<日付>.csv で decision=Include の論文(保留・Exclude は入れない)
- 3 回の引用を本文上の範囲で照合し(build_result_xlsx.py と同じ規則)、範囲が重なる引用を 1 つのまとまりにする。
  まとまりごとに「3 回のうち何回出たか」を付ける。
- 本文に無い引用(ABSENT)は捨てる。一部だけ一致した引用(PARTLY: PDF の崩れで照合に通らない)は残し、原文で確かめる印を付ける。
- 担当者は「記入」シートに 17 列の値を書く。

使い方: python -X utf8 build_handoff_xlsx.py <出力.xlsx> [--version v0.8] [--decisions ../provisional_decisions_20261121.csv]
"""
import argparse, csv, json, re, collections, datetime, pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from verify_locate import FIELDS, parse, TXT, HERE, canon

MODEL = 'claude-sonnet-5-5'
RUNS = ['1', '2', '3']
FJ = {'n_total': '全参加者数', 'n_analyzed': '分析人数', 'population': '属性・年齢・性別', 'device': 'HMD の機種',
      'scale_target': '何を変えたか', 'scale_factor': '倍率・値', 'scale_direction': '拡大か縮小か',
      'non_visual': '視覚以外の感覚', 'non_visual_detail': '提示の中身', 'action_contingent': '動作に連動',
      'task': '課題', 'outcome_measures': '測定項目', 'social_context': '他のアバター', 'individual_diff': '個人差',
      'null_effect': '効果なしの条件', 'main_finding': '主な結果', 'attribution_quote': '帰属の原文'}
NUMERIC = {'n_total', 'n_analyzed', 'scale_factor'}


def nh(s):  # build_result_xlsx.py と同じ: NFKC・空白とハイフンを無視
    return re.sub(r'\s+', '', canon(s)).replace('-', '')


def page_texts(rid):
    t = (TXT / f'{rid}.txt').read_text(encoding='utf-8')
    parts = re.split(r'^\[p\.(\d+)\]\s*$', t, flags=re.M)
    pg = {int(parts[i]): nh(parts[i + 1]) for i in range(1, len(parts) - 1, 2)}
    off, acc = {}, 0
    for p in sorted(pg):
        off[p] = acc
        acc += len(pg[p])
    return pg, off


def page_of(pos, off):
    return max((p for p in off if off[p] <= pos), default=None)


def locate(quote, page, pg, off):
    q = nh(quote)
    if not q:
        return 'ABSENT', None
    if isinstance(page, int) and page in pg:
        i = pg[page].find(q)
        if i >= 0:
            return 'OK', (off[page] + i, off[page] + i + len(q))
    joined = ''.join(pg[p] for p in sorted(pg))
    i = joined.find(q)
    if i >= 0:
        return 'WRONG_PAGE', (i, i + len(q))
    pieces = [q[k:k + 40] for k in range(0, max(len(q) - 39, 1), 40)]
    hit = sum(x in joined for x in pieces) / len(pieces)
    return ('PARTLY' if hit >= 0.3 else 'ABSENT'), None


def groups(qs, off):
    """範囲が重なる引用をまとめる。qs: (run, page, quote, status, span)。"""
    located = sorted((x for x in qs if x[4]), key=lambda x: x[4])
    out, cur, end = [], [], -1
    for x in located:
        if cur and x[4][0] < end:
            cur.append(x)
            end = max(end, x[4][1])
        else:
            if cur:
                out.append(cur)
            cur, end = [x], x[4][1]
    if cur:
        out.append(cur)
    rows = []
    for g in out:
        # 表示する引用: 長い順に、まだ覆われていない部分を足すものだけ採る。本文の順に並べる
        covered, shown = set(), []
        for x in sorted(g, key=lambda x: -(x[4][1] - x[4][0])):
            r = set(range(*x[4]))
            if r - covered:
                shown.append(x)
                covered |= r
        shown.sort(key=lambda x: x[4][0])
        pages = sorted({page_of(x[4][0], off) for x in shown} - {None})
        rows.append(dict(start=g[0][4][0], span=(g[0][4][0], max(x[4][1] for x in g)), runs=len({x[0] for x in g}), pages=pages,
                         text='\n…\n'.join(x[2].strip() for x in shown), partly=False))
    seen = {}
    for x in qs:
        if x[3] == 'PARTLY':
            seen.setdefault(nh(x[2]), []).append(x)
    for k, xs in seen.items():
        rows.append(dict(start=10 ** 9, span=None, runs=len({x[0] for x in xs}), pages=[xs[0][1]] if isinstance(xs[0][1], int) else [],
                         text=xs[0][2].strip(), partly=True))
    return rows


ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--version', default='v0.8')
ap.add_argument('--dump', help='引用のまとまりを JSON にも書き出す(judge_handoff.py の入力)')
ap.add_argument('--decisions', default=str(HERE.parent / 'provisional_decisions_20261121.csv'))
a = ap.parse_args()

dec = [r for r in csv.DictReader(open(a.decisions, encoding='utf-8-sig')) if r['decision'] == 'Include']
ass = {r['record_id']: r for r in csv.DictReader(open(HERE.parent / 'assignment.csv', encoding='utf-8-sig'))}
rundir = HERE / 'runs' / f'{MODEL}_{a.version}'
ids = sorted(r['record_id'] for r in dec)
title = {r['record_id']: r['title'] for r in dec}

passages, cellinfo, dropped, meta = [], {}, 0, {}
for rid in ids:
    pg, off = page_texts(rid)
    per = {}
    for k in RUNS:
        rec = json.loads((rundir / f'run{k}' / f'{rid}.json').read_text(encoding='utf-8'))
        meta[rid, k] = rec
        d = parse(rec) or {}
        for f in FIELDS:
            for q in d.get('fields', {}).get(f, []):
                st, sp = locate(q.get('quote', ''), q.get('page'), pg, off)
                if st == 'ABSENT':
                    dropped += 1
                    continue
                per.setdefault(f, []).append((k, q.get('page'), q.get('quote', ''), st, sp))
    for f in FIELDS:
        qs = per.get(f, [])
        gs = sorted(groups(qs, off), key=lambda g: g['start'])
        runs_with = {x[0] for x in qs}
        covs = [set().union(*[set(range(*x[4])) for x in qs if x[0] == k and x[4]] or [set()]) for k in RUNS]
        if not qs:
            st = '3回とも0件'
        elif len(runs_with) < 3:
            st = '一部の回で0件'
        elif covs[0] & covs[1] & covs[2]:
            st = '3回に共通する箇所あり'
        else:
            st = '3回に共通する箇所なし'
        cellinfo[rid, f] = dict(n=len(gs), n3=sum(g['runs'] == 3 for g in gs), status=st,
                                partly=sum(g['partly'] for g in gs))
        for j, g in enumerate(gs, 1):
            passages.append((rid, f, j, g))

# ---------- Excel ----------
BLUE = PatternFill('solid', fgColor='1F6FE0')
thin = Side(style='thin', color='BFBFBF')
B = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical='top')
top = Alignment(vertical='top')
RED, YEL, GRN, GRY, INP = (PatternFill('solid', fgColor=c) for c in ('FBE3E3', 'FFF7D6', 'DCEFE0', 'EDEDED', 'FFFDE7'))


def head(ws, labels, widths_):
    for j, (t, w) in enumerate(zip(labels, widths_), 1):
        c = ws.cell(1, j, t)
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = BLUE
        c.border = B
        c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
        ws.column_dimensions[L(j)].width = w
    ws.row_dimensions[1].height = 32
    ws.freeze_panes = 'A2'


def put(ws, i, row, wrapcols=()):
    for j, v in enumerate(row, 1):
        if isinstance(v, str):
            v = ILLEGAL_CHARACTERS_RE.sub('', v)  # PDF 由来の制御文字は Excel に入らない
        c = ws.cell(i, j, v)
        c.border = B
        c.alignment = wrap if j in wrapcols else top


wb = Workbook()
ws = wb.active
ws.title = '説明'
dates = sorted({str(m.get('started', ''))[:10] for m in meta.values() if m.get('started')})
cost = sum((m.get('response') or {}).get('total_cost_usd') or 0 for m in meta.values())
st_c = collections.Counter(c['status'] for c in cellinfo.values())
lines = [
    (f'Phase 4 事実抽出 — AI が抜き出した該当箇所({len(ids)} 件 × 17 列)', 'h'),
    (f'作成: {datetime.date.today()}。プロンプト prompt_{a.version}.txt、モデル {MODEL}、同じ論文を 3 回処理'
     + (f'(実行日 {dates[0]}〜{dates[-1]})' if dates else '') + '。rule.md Rev.31 による。', ''),
    (f'対象: 暫定 Include の {len(ids)} 件({pathlib.Path(a.decisions).name})。保留中の論文は入っていない。', ''),
    ('', ''),
    ('担当者にお願いすること', 'b'),
    ('1. 「記入」シートで、自分の担当(抽出担当の列でフィルタ)の論文を開く。', ''),
    ('2. 「引用」シートで、その論文・列の引用を読み、「記入」シートの「値」に書く。AI は値を書いていない。値を決めるのは担当者。', ''),
    ('3. 数字(人数・倍率など)は、引用ではなく必ず原文(PDF)で確かめる。AI が数字を写し間違えた例がある。', ''),
    ('4. 引用が 0 件の列(黄色)は、本文を自分で確かめてから、無ければ「記載なし」と書く。AI の見落としの可能性がある。', ''),
    ('5. 引用は、その列の答えとして適切とは限らない(本文にあることだけを機械で確かめてある)。関係ない引用は無視してよい。', ''),
    ('', ''),
    ('「引用」シートの見方', 'b'),
    ('・3 回の出力で本文の同じ箇所を指す引用は、1 行にまとめた。「3回中」は、そのまとまりが 3 回のうち何回出たか。3 は安定して拾われた箇所、1 は 1 回だけ拾われた箇所。', ''),
    ('・まとまりの中で切り方が違う引用は、「…」でつないで並べた(重なる部分が二重に見えることがある)。', ''),
    ('・照合の列が「一部だけ一致」の行は、PDF から取り出した本文が崩れていて(頁の境目・表など)機械で照合しきれなかった引用。原文で確かめる。', ''),
    ('・本文にまったく無い引用は捨ててある' + f'(3 回の合計で {dropped} 個)。', ''),
    ('', ''),
    ('集計', 'b'),
    (f'引用のまとまり: {len(passages)} 行(うち 3 回とも出たもの {sum(g["runs"] == 3 for *_, g in passages)}、'
     f'一部だけ一致 {sum(g["partly"] for *_, g in passages)})', ''),
    (f'論文 × 列 = {len(cellinfo)} 組: ' + ' / '.join(f'{k} {v}' for k, v in st_c.most_common()), ''),
    (f'実行の費用の目安: {cost:.2f} ドル({len(meta)} 回)', ''),
]
for i, (t, s) in enumerate(lines, 1):
    ws.cell(i, 1, t).font = Font(bold=bool(s), size=14 if s == 'h' else 11)
ws.column_dimensions['A'].width = 150

ws = wb.create_sheet('論文一覧')
head(ws, ['record_id', '抽出担当', 'タイトル', '引用のまとまり', '3回とも0件の列', '一部だけ一致'], [13, 11, 80, 12, 12, 12])
for i, rid in enumerate(ids, 2):
    cs = [cellinfo[rid, f] for f in FIELDS]
    put(ws, i, [rid, ass.get(rid, {}).get('extractor', ''), title[rid], sum(c['n'] for c in cs),
                sum(c['status'] == '3回とも0件' for c in cs), sum(c['partly'] for c in cs)], wrapcols=(3,))
ws.auto_filter.ref = f'A1:F{len(ids) + 1}'

ws = wb.create_sheet('記入')
head(ws, ['record_id', '抽出担当', '列', '内容', '引用のまとまり', 'うち3回とも', '3回の一致の状況', '値(担当者が書く)', '根拠の頁', 'メモ'],
     [13, 11, 19, 16, 10, 10, 20, 40, 9, 30])
i = 2
for rid in ids:
    for f in FIELDS:
        c = cellinfo[rid, f]
        put(ws, i, [rid, ass.get(rid, {}).get('extractor', ''), f, FJ[f] + (' ※原文で確認' if f in NUMERIC else ''),
                    c['n'], c['n3'], c['status'], None, None, None], wrapcols=(8, 10))
        ws.cell(i, 7).fill = {'3回とも0件': YEL, '一部の回で0件': YEL, '3回に共通する箇所なし': RED}.get(c['status'], GRN)
        for j in (8, 9, 10):
            ws.cell(i, j).fill = INP
        i += 1
ws.auto_filter.ref = f'A1:J{i - 1}'
ws.freeze_panes = 'E2'

ws = wb.create_sheet('引用')
head(ws, ['record_id', '抽出担当', '列', '内容', '番号', '3回中', '頁', '照合', '引用(AI の出力そのまま)'],
     [13, 11, 19, 16, 6, 7, 8, 14, 110])
for i, (rid, f, j, g) in enumerate(passages, 2):
    put(ws, i, [rid, ass.get(rid, {}).get('extractor', ''), f, FJ[f], j, g['runs'],
                ', '.join(map(str, g['pages'])), '一部だけ一致' if g['partly'] else '一致', g['text']], wrapcols=(9,))
    ws.cell(i, 6).fill = GRN if g['runs'] == 3 else (GRY if g['runs'] == 1 else None) or PatternFill()
    if g['partly']:
        ws.cell(i, 8).fill = RED
ws.auto_filter.ref = f'A1:I{len(passages) + 1}'
ws.freeze_panes = 'E2'

wb.save(a.out)
if a.dump:
    json.dump([dict(record_id=rid, field=f, no=j, extractor=ass.get(rid, {}).get('extractor', ''), **g) for rid, f, j, g in passages],
              open(a.dump, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('papers', len(ids), 'passages', len(passages), 'dropped', dropped, dict(st_c), 'cost', round(cost, 2))
