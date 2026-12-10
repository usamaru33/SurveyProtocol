"""judge_handoff.py の判定を Excel にまとめる(決定論的)。道具の点検の記録であり、担当者には渡さない。
使い方: python -X utf8 build_judge_xlsx.py <passages.json> <judge.json> <出力.xlsx>
"""
import json, sys, collections, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from verify_locate import FIELDS

FJ = {'n_total': '全参加者数', 'n_analyzed': '分析人数', 'population': '属性・年齢・性別', 'device': 'HMD の機種',
      'scale_target': '何を変えたか', 'scale_factor': '倍率・値', 'scale_direction': '拡大か縮小か',
      'non_visual': '視覚以外の感覚', 'non_visual_detail': '提示の中身', 'action_contingent': '動作に連動',
      'task': '課題', 'outcome_measures': '測定項目', 'social_context': '他のアバター', 'individual_diff': '個人差',
      'null_effect': '効果なしの条件', 'main_finding': '主な結果', 'attribution_quote': '帰属の原文'}

ps = json.load(open(sys.argv[1], encoding='utf-8'))
jd = json.load(open(sys.argv[2], encoding='utf-8'))
V = {x['pid']: x for b in jd.values() for x in b}
for i, p in enumerate(ps):
    p['pid'] = i
    p['verdict'] = V.get(i, {}).get('verdict', '未判定')
    p['reason'] = V.get(i, {}).get('reason', '')
cost = sum(x['cost_share'] for x in V.values())
VJ = {'relevant': '手がかりになる', 'weak': '関係はあるが弱い', 'irrelevant': '関係ない', '未判定': '未判定'}
KEYS = ['relevant', 'weak', 'irrelevant']

BLUE = PatternFill('solid', fgColor='1F6FE0')
thin = Side(style='thin', color='BFBFBF')
B = Border(left=thin, right=thin, top=thin, bottom=thin)
FILL = {'relevant': PatternFill('solid', fgColor='DCEFE0'), 'weak': PatternFill('solid', fgColor='FFF7D6'),
        'irrelevant': PatternFill('solid', fgColor='FBE3E3')}


def head(ws, labels, widths):
    for j, (t, w) in enumerate(zip(labels, widths), 1):
        c = ws.cell(1, j, t)
        c.font = Font(bold=True, color='FFFFFF'); c.fill = BLUE; c.border = B
        c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
        ws.column_dimensions[L(j)].width = w
    ws.row_dimensions[1].height = 32
    ws.freeze_panes = 'A2'


def put(ws, i, row, wrapcols=()):
    for j, v in enumerate(row, 1):
        if isinstance(v, str):
            v = ILLEGAL_CHARACTERS_RE.sub('', v)
        c = ws.cell(i, j, v)
        c.border = B
        c.alignment = Alignment(wrap_text=j in wrapcols, vertical='top')


def rate(xs):
    c = collections.Counter(p['verdict'] for p in xs)
    n = sum(c[k] for k in KEYS)
    return [n] + [c[k] for k in KEYS] + [round(c['relevant'] / n, 2) if n else '']


wb = Workbook()
ws = wb.active
ws.title = '概要'
tot = rate(ps)
by_runs = {r: rate([p for p in ps if p['runs'] == r and not p['partly']]) for r in (3, 2, 1)}
partly = rate([p for p in ps if p['partly']])
cells = collections.defaultdict(list)
for p in ps:
    cells[p['record_id'], p['field']].append(p)
no_rel = [(k, v) for k, v in cells.items() if all(p['verdict'] in KEYS for p in v) and not any(p['verdict'] == 'relevant' for p in v)]
lines = [
    ('Phase 4 抜き出しの AI 点検(v0.8・暫定 Include 53 件、全件)', 'h'),
    (f'作成: {datetime.date.today()}。担当者に渡した Excel の引用のまとまり {len(ps)} 個を、claude-sonnet-5-5 に 1 個ずつ判定させた(前後 400 字の文脈つき、項目の定義は prompt_v0.8.txt)。', ''),
    ('道具の点検用。値の記入・採否・分類には使わない(rule.md Rev.31)。担当者が AI の判定に引っ張られないよう、担当者用の Excel には載せていない。', ''),
    ('判定: 手がかりになる(relevant)= その列の値を決める情報が書いてある / 関係はあるが弱い(weak)= 背景・動機・他の研究など / 関係ない(irrelevant)。', ''),
    ('', ''),
    ('結果', 'b'),
    (f'全体: {tot[0]} 個のうち 手がかりになる {tot[1]}({tot[4]:.0%})・弱い {tot[2]}・関係ない {tot[3]}', ''),
    *[(f'  3 回中 {r} 回出た引用: {v[0]} 個のうち 手がかりになる {v[1]}({v[4]:.0%})・弱い {v[2]}・関係ない {v[3]}', '') for r, v in by_runs.items() if v[0]],
    (f'  一部だけ一致の引用(PDF の崩れ): {partly[0]} 個のうち 手がかりになる {partly[1]}' + (f'({partly[4]:.0%})' if partly[0] else ''), ''),
    (f'引用はあるのに、手がかりになる引用が 1 つも無い 論文×列: {len(no_rel)} 組(「手がかり無しの組」シート)。担当者は本文を自分で読む必要がある。', ''),
    (f'点検の費用: {cost:.2f} ドル', ''),
    ('', ''),
    ('シート', 'b'),
    ('列別: 17 列それぞれの判定の内訳。列 × 出た回数: 3 回・2 回・1 回の引用で分けた内訳。', ''),
    ('手がかり無しの組: 引用はあるが、どれも「弱い」か「関係ない」だった組。', ''),
    ('判定一覧: すべての引用と判定・理由(AI の英語の短い理由)。', ''),
]
for i, (t, s) in enumerate(lines, 1):
    ws.cell(i, 1, t).font = Font(bold=bool(s), size=14 if s == 'h' else 11)
ws.column_dimensions['A'].width = 150

ws = wb.create_sheet('列別')
head(ws, ['列', '内容', '判定した数', '手がかりになる', '弱い', '関係ない', '手がかりの割合'], [20, 18, 10, 12, 10, 10, 12])
for i, f in enumerate(FIELDS, 2):
    r = rate([p for p in ps if p['field'] == f])
    put(ws, i, [f, FJ[f], *r])

ws = wb.create_sheet('列×出た回数')
head(ws, ['列', '内容'] + [f'{r}回: 数' if k == 0 else f'{r}回: 手がかりの割合' for r in (3, 2, 1) for k in (0, 1)], [20, 18] + [11] * 6)
for i, f in enumerate(FIELDS, 2):
    row = [f, FJ[f]]
    for r in (3, 2, 1):
        x = rate([p for p in ps if p['field'] == f and p['runs'] == r and not p['partly']])
        row += [x[0], x[4]]
    put(ws, i, row)

ws = wb.create_sheet('手がかり無しの組')
head(ws, ['record_id', '抽出担当', '列', '内容', '引用の数', '弱い', '関係ない'], [13, 11, 20, 18, 9, 9, 9])
for i, ((rid, f), v) in enumerate(sorted(no_rel, key=lambda kv: (FIELDS.index(kv[0][1]), kv[0][0])), 2):
    c = collections.Counter(p['verdict'] for p in v)
    put(ws, i, [rid, v[0]['extractor'], f, FJ[f], len(v), c['weak'], c['irrelevant']])
ws.auto_filter.ref = f'A1:G{len(no_rel) + 1}'

ws = wb.create_sheet('判定一覧')
head(ws, ['record_id', '抽出担当', '列', '内容', '番号', '3回中', '照合', '判定', '理由(AI)', '引用'], [13, 11, 19, 16, 6, 7, 12, 14, 40, 90])
for i, p in enumerate(ps, 2):
    put(ws, i, [p['record_id'], p['extractor'], p['field'], FJ[p['field']], p['no'], p['runs'],
                '一部だけ一致' if p['partly'] else '一致', VJ[p['verdict']], p['reason'], p['text']], wrapcols=(9, 10))
    if p['verdict'] in FILL:
        ws.cell(i, 8).fill = FILL[p['verdict']]
ws.auto_filter.ref = f'A1:J{len(ps) + 1}'

wb.save(sys.argv[3])
print('total', tot, 'by_runs', by_runs, 'partly', partly, 'no_rel', len(no_rel), 'cost', round(cost, 2))
