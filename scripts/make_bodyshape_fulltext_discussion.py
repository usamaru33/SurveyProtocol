"""体形の追加分(Phase 4 全文評価、14 件)の協議シートを作る(決定論的。LLM は使わない)。

3 人の判定シートを読み、assignment.csv のペアごとに 6 基準(P・I-1・I-2・C・O・S)から判定を出して突き合わせる。
判定はシートの「判定(自動)」と同じ規則: N が 1 つでもあれば Exclude、? があれば Unsure、全部 Y なら Include。
Y/N/? は大文字小文字を区別しない(著者のシートは小文字)。判定が食い違った論文を「協議」シートに出す。

使い方:
    python -X utf8 scripts/make_bodyshape_fulltext_discussion.py <author.xlsx> <kataoka.xlsx> <watanabe.xlsx> <出力.xlsx>
"""
import csv, sys, pathlib, warnings
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

warnings.filterwarnings('ignore')
ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSIGN = ROOT / 'screening' / 'phase4_bodyshape' / 'assignment.csv'
CRIT = ['P', 'I-1', 'I-2', 'C', 'O', 'S']
NAME = {'author': '著者', 'kataoka': 'Kataoka', 'watanabe': 'WATANABE'}
FONT = 'Arial'
HEAD = Font(name=FONT, bold=True, color='FFFFFF')
HFILL = PatternFill('solid', fgColor='305496')
INP = PatternFill('solid', fgColor='FFF2CC')
DIFF = PatternFill('solid', fgColor='F8CBAD')
BODY = Font(name=FONT, size=10)


def decide(six):
    if any(v == 'N' for v in six):
        return 'Exclude'
    if any(v == '?' for v in six):
        return 'Unsure'
    if all(v == 'Y' for v in six):
        return 'Include'
    return '未記入'


def read(path):
    ws = openpyxl.load_workbook(path)['判定']
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[0]:
            continue
        six = [str(v).strip().upper() if v is not None else '' for v in r[8:14]]
        out[r[0]] = dict(six=six, dec=decide(six), year=r[4], venue=r[5], doi=r[6], title=r[3],
                         ev=(r[16] or '').strip() if isinstance(r[16], str) else '',
                         memo=(r[17] or '').strip() if isinstance(r[17], str) else '')
    return out


def style(ws, widths, wrap_rows_height=None):
    for c in ws[1]:
        c.font = HEAD
        c.fill = HFILL
        c.alignment = Alignment(wrap_text=True, vertical='center')
    ws.row_dimensions[1].height = 32
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = BODY
            c.alignment = Alignment(vertical='top', wrap_text=True)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    if wrap_rows_height:
        for r in range(2, ws.max_row + 1):
            ws.row_dimensions[r].height = wrap_rows_height
    ws.freeze_panes = 'C2'


def main():
    a_path, k_path, w_path, out = sys.argv[1:5]
    D = {'author': read(a_path), 'kataoka': read(k_path), 'watanabe': read(w_path)}
    pairs = list(csv.DictReader(open(ASSIGN, encoding='utf-8-sig')))
    rows = []
    for p in pairs:
        rid, ra, rb = p['record_id'], p['reviewer_a'], p['reviewer_b']
        x, y = D[ra][rid], D[rb][rid]
        diff = [CRIT[i] for i in range(6) if x['six'][i] != y['six'][i]]
        rows.append(dict(rid=rid, ra=ra, rb=rb, x=x, y=y, diff=diff, agree=x['dec'] == y['dec']))

    wb = Workbook()
    ws = wb.active
    ws.title = '説明'
    n_inc = sum(r['agree'] and r['x']['dec'] == 'Include' for r in rows)
    n_exc = sum(r['agree'] and r['x']['dec'] == 'Exclude' for r in rows)
    disc = [r for r in rows if not r['agree']]
    for t, b in [
        ('体形の追加分  Phase 4 全文評価  協議シート', True),
        ('', False),
        (f'14 件を 2 人ずつ判定。判定が一致 {len(rows) - len(disc)} 件(両者 Include {n_inc}・両者 Exclude {n_exc})、食い違い {len(disc)} 件 → 協議。', False),
        ('判定は 6 基準から自動で出したもの(N が 1 つでもあれば Exclude、? があれば Unsure、全部 Y なら Include)。', False),
        ('', False),
        ('■ やること(「協議」シート)', True),
        ('1. 2 人の 6 基準・根拠・メモを見て、論点(食い違った基準)を確認する。赤い列が食い違った基準。', False),
        ('2. 黄色の ★ 列に、協議の結果(Include / Exclude / 保留)、除外理由(Exclude のとき)、協議メモを書く。', False),
        ('3. 保留は、決まらず持ち越すもの。', False),
        ('', False),
        ('「全件の結果」シートは 14 件すべての突き合わせ(参照用。書かない)。', False),
        ('両者 Exclude でも、基準ごとの N の付け方は違うことがある(除外の確定には理由の一致は要らない)。', False),
    ]:
        ws.append([t])
        ws.cell(ws.max_row, 1).font = Font(name=FONT, bold=b, size=12 if b else 10)
    ws.column_dimensions['A'].width = 120

    # 協議
    wd = wb.create_sheet('協議')
    hdr = ['ID', 'タイトル', '年', '掲載先', 'DOI', '評価者 A', 'A の判定'] + [f'A {c}' for c in CRIT] + ['A の根拠', 'A のメモ',
           '評価者 B', 'B の判定'] + [f'B {c}' for c in CRIT] + ['B の根拠', 'B のメモ', '食い違った基準',
           '協議の結果 ★', '除外理由 ★', '協議メモ ★']
    wd.append(hdr)
    for r in disc:
        x, y = r['x'], r['y']
        wd.append([r['rid'], x['title'], x['year'], x['venue'], x['doi'], NAME[r['ra']], x['dec'], *x['six'], x['ev'], x['memo'],
                   NAME[r['rb']], y['dec'], *y['six'], y['ev'], y['memo'], ', '.join(r['diff']), None, None, None])
    n = len(disc)
    style(wd, [12, 30, 6, 18, 16, 10, 9] + [5] * 6 + [40, 30, 10, 9] + [5] * 6 + [40, 30, 12, 14, 24, 40], 150)
    for i, r in enumerate(disc, 2):
        for k, c in enumerate(CRIT):
            if c in r['diff']:
                wd.cell(i, 8 + k).fill = DIFF
                wd.cell(i, 19 + k).fill = DIFF
        for j in range(len(hdr) - 2, len(hdr) + 1):
            wd.cell(i, j).fill = INP
    dv = DataValidation(type='list', formula1='"Include,Exclude,保留"', allow_blank=True)
    wd.add_data_validation(dv)
    dv.add(f'{get_column_letter(len(hdr) - 2)}2:{get_column_letter(len(hdr) - 2)}{n + 1}')
    reasons = ['P: 対象者が不適合', 'I: HMD-VR でない', 'I: スケール操作/多感覚刺激が無い', 'O: スケール知覚の測定が無い',
               'S: ユーザー実験が無い', 'S: 原著論文でない', 'スコープ外(主題が無関係)', '重複(同一研究の別報告)', 'その他']
    dv2 = DataValidation(type='list', formula1='"' + ','.join(reasons) + '"', allow_blank=True)
    wd.add_data_validation(dv2)
    dv2.add(f'{get_column_letter(len(hdr) - 1)}2:{get_column_letter(len(hdr) - 1)}{n + 1}')

    # 全件の結果
    wa = wb.create_sheet('全件の結果')
    wa.append(['ID', 'タイトル', '評価者 A', 'A の判定', 'A の 6 基準', '評価者 B', 'B の判定', 'B の 6 基準', '一致', '食い違った基準'])
    for r in rows:
        wa.append([r['rid'], r['x']['title'], NAME[r['ra']], r['x']['dec'], ' '.join(r['x']['six']), NAME[r['rb']], r['y']['dec'],
                   ' '.join(r['y']['six']), '一致' if r['agree'] else '協議', ', '.join(r['diff'])])
    style(wa, [12, 50, 10, 9, 16, 10, 9, 16, 7, 16])
    for i, r in enumerate(rows, 2):
        if not r['agree']:
            wa.cell(i, 9).fill = DIFF
    wa.auto_filter.ref = wa.dimensions

    wb.save(out)
    print('一致', len(rows) - len(disc), '(Include', n_inc, '/ Exclude', n_exc, ') 協議', len(disc), '→', out)


if __name__ == '__main__':
    main()
