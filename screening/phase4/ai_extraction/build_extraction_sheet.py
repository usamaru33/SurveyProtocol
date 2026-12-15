"""人が値を書く抽出シートを作る(Rev.37。決定論的。このスクリプトは LLM を呼ばない)。

抽出の列はすべて人が書く(Rev.36)。1 論文 1 人(extraction_assignment.csv の extractor)。
Rev.37 で、AI(v0.9.1、3 回)の結果を、書く列のすぐ右に灰青の参考列として並べる:
  - AI の値: 値を決めていた事実の列(n_total・hmd・factor_min・factor_max・factor_raw)。
    3 回のうち 2 回以上で同じ値(ばらばらなら「要確認」)と、その値の根拠の引用と頁。
  - AI の切り抜き: 値を決めていない列(手がかり・同期・測定・帰属・操作対象・体形)。
    該当箇所の引用と頁(論文単位、3 回分を合わせ重複を除く)。分類の値は AI に付けさせていない。
引用シート(列に関係する 10 項目)も残す。
列は RQ と図表に使うものに絞った(Rev.36 追記、2026-12-15)。

実験と操作の行の枠は LLM の抽出(v0.9.1。3 回で数が違えば 1 回目)から作る(値は入れない)。
足りなければ担当者が行を足し、余計な行は memo に「該当なし」と書く。
担当者 = ../extraction/extraction_assignment.csv の extractor(make_extraction_assignment.py で 3 人に均等に割り当て、Rev.37 追記)。
対象は同ファイルの論文(Phase 4 本体の Include 53 本 + 体形の追加分の Include 9 本)。選択肢は options.csv(コードブックの B〜G)。
媒体名(venue)は DOI で data/merged/ResearchVR4.csv から引いて参照用に出す(field を決める目安)。

使い方: python -X utf8 build_extraction_sheet.py <model_dir>
出力: ../extraction/options.csv、../extraction/sheets/extraction_<担当者>.xlsx
"""
import csv, sys, collections
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from verify_locate import HERE
from build_overview_xlsx import gather, majority, CHECK
from verify_locate import load
from check_values import key

FONT = 'Arial'
OUT = HERE.parent / 'extraction'
ASSIGN = OUT / 'extraction_assignment.csv'
HEAD = Font(name=FONT, bold=True, color='FFFFFF')
HFILL = PatternFill('solid', fgColor='305496')
REF = PatternFill('solid', fgColor='EDEDED')   # 参照(書かない)
INP = PatternFill('solid', fgColor='FFF2CC')   # 書くところ
AIF = PatternFill('solid', fgColor='DDEBF7')   # AI の参考(書かない)
AIH = PatternFill('solid', fgColor='5B9BD5')   # AI の列の見出し
HMD_LABEL = {'HTC_Vive': 'HTC Vive', 'Vive_Pro': 'Vive Pro(Pro 2 含む)', 'Rift_DK': 'Oculus Rift DK1・DK2',
             'Rift_CV1': 'Rift CV1', 'Rift_S': 'Rift S', 'Quest': 'Quest・Quest 2・Quest 3', 'Valve_Index': 'Valve Index',
             'nVisor_SX111': 'nVisor SX111', 'HOLD': '保留', 'NR': 'NR'}
BODY = Font(name=FONT, size=10)

# (列, 型, 選択肢, 定義)
COLS_EXP = [
    ('field', 'one', ['HCI・CS', '心理・神経科学', 'その他'], '分野。venue を目安に、論文の中身で決める'),
    ('n_total', 'num', None, '参加者数(除外前、整数)。書かれていなければ NR'),
    ('hmd', 'one', ['HTC Vive', 'Vive Pro(Pro 2 含む)', 'Oculus Rift DK1・DK2', 'Rift CV1', 'Rift S',
                    'Quest・Quest 2・Quest 3', 'Valve Index', 'nVisor SX111', '保留', 'NR'],
     '参加者がかぶった HMD。選択肢にない機種は 保留 にして機種名をメモ'),
    ('nv_touch', '01', None, '触覚(視覚と対応した接触・物体への接触)'),
    ('nv_audio', '01', None, '聴覚(操作の一部として変わる音。全条件で同じ音が鳴るだけは数えない)'),
    ('nv_proprio', '01', None, '自分の動き(歩行、リーチなど。固有感覚・運動)'),
    ('nv_vestibular', '01', None, '前庭'),
    ('synchrony', 'one', ['同期のみ', '同期と非同期を比較', '非同期のみ', 'なし・NR'], '自分の動きとアバター・視点の動きが連動したか'),
    ('dv_questionnaire', '01', None, '測定: 質問紙(所有感・存在感など主観)'),
    ('dv_size_estimate', '01', None, '測定: サイズ・距離の推定(言葉・数値で答える、手で示す、合わせる、比べるを含む)'),
    ('dv_behavior', '01', None, '測定: 行動(通過・到達の判断、把持、移動の時間・精度・軌跡)'),
    ('dv_other', '01', None, '測定: その他(生理指標、固有感覚ドリフト、閾値、身体イメージなど)'),
    ('attribution_quote', 'text', None, '知覚の変化を何のせいと説明したかを示す原文の引用 + 頁(引用シートの 17 から選んで貼ってよい)。値は分類で付ける'),
    ('memo', 'text', None, '迷ったこと。協議したいものは「協議」と書く'),
]
COLS_OP = [
    ('target', 'one', ['自己アバターの全身', '自己アバターの部位', '視点だけ', '環境・物体', '他者のアバター', '保留'],
     '大きさを変えた対象。「視点だけ」は体を変えずに眼高・IPD だけを変えた場合に限る'),
    ('body_shape', '01', None, '体形の変化(太る・痩せる)なら 1'),
    ('factor_min', 'num', None, '倍率の最小(基準 = 1.0)。% や cm は倍率に直す。直せなければ NR'),
    ('factor_max', 'num', None, '倍率の最大(基準 = 1.0)。直せなければ NR'),
    ('factor_raw', 'text', None, '論文の書き方のまま(例「20cm / 40cm 延長」「手を 1.5 倍」)。部位はここに書く。書かれた値どうしを割って倍率を作らない'),
    ('needs_discussion', 'auto', None, '同じ実験の行の target が 2 種類以上なら自動で 1(式)。協議で確定したら resolved_note に結論を書く'),
    ('resolved_note', 'text', None, '協議の結論'),
    ('memo', 'text', None, '迷ったこと'),
]
ITEMS = [('n_total', '1 参加者数'), ('device', '4 HMD'), ('scale_target', '5 大きさを変えた対象'),
         ('scale_factor', '6 倍率'), ('scale_direction', '7 向き'), ('non_visual', '8 視覚以外の手がかり'),
         ('non_visual_detail', '9 手がかりの詳細'), ('action_contingent', '10 動きとの連動(同期)'),
         ('outcome_measures', '12 測定'), ('attribution_quote', '17 帰属')]


def head(ws, names, ref_n):
    ws.append(names)
    for i, c in enumerate(ws[1]):
        c.font = HEAD
        c.fill = HFILL
        c.alignment = Alignment(wrap_text=True, vertical='center')
    ws.row_dimensions[1].height = 45


def write_options():
    rows = []
    for col, typ, ch, d in COLS_EXP + COLS_OP:
        if typ == '01':
            rows += [(col, '1', d), (col, '0', '当てはまらない')]
        elif typ == 'one':
            rows += [(col, v, d if k == 0 else '') for k, v in enumerate(ch)]
    with open(OUT / 'options.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['column', 'value', 'definition'])
        w.writerows(rows)


def add_dv(ws, col_idx, typ, choices, n):
    if typ == '01':
        f = '"1,0"'
    elif typ == 'one':
        f = '"' + ','.join(choices) + '"'
        if len(f) > 255:
            raise ValueError(f'list too long: {choices}')
    else:
        return
    dv = DataValidation(type='list', formula1=f, allow_blank=True)
    ws.add_data_validation(dv)
    L = get_column_letter(col_idx)
    dv.add(f'{L}2:{L}{n + 40}')  # 行を足しても使えるよう 40 行余分に


# 実験シートの並び: ('in', 列) = 書く列、('ai', 見出し, 種類, 対象) = AI の参考列
#   種類 val = AI の値(2/3 一致)、vq = その値の根拠の引用、q = 論文単位の切り抜き(項目のリスト)
EXP_LAYOUT = [
    ('in', 'field'),
    ('in', 'n_total'), ('ai', 'AI: n_total', 'val', 'n_total'), ('ai', 'AI: n_total の根拠', 'vq', 'n_total'),
    ('in', 'hmd'), ('ai', 'AI: hmd', 'val', 'hmd'), ('ai', 'AI: hmd の根拠', 'vq', 'hmd'),
    ('in', 'nv_touch'), ('in', 'nv_audio'), ('in', 'nv_proprio'), ('in', 'nv_vestibular'),
    ('ai', 'AI: 切り抜き(8 視覚以外の手がかり・9 詳細)', 'q', ['non_visual', 'non_visual_detail']),
    ('in', 'synchrony'), ('ai', 'AI: 切り抜き(10 動きとの連動)', 'q', ['action_contingent']),
    ('in', 'dv_questionnaire'), ('in', 'dv_size_estimate'), ('in', 'dv_behavior'), ('in', 'dv_other'),
    ('ai', 'AI: 切り抜き(12 測定)', 'q', ['outcome_measures']),
    ('in', 'attribution_quote'), ('ai', 'AI: 切り抜き(17 帰属)', 'q', ['attribution_quote']),
    ('in', 'memo'),
]
OP_LAYOUT = [
    ('in', 'target'), ('ai', 'AI: 何を変えたかの引用', 'scaled', None),
    ('in', 'body_shape'), ('ai', 'AI: 向きの根拠(太る・痩せるの手がかり)', 'vq', 'direction'),
    ('in', 'factor_min'), ('ai', 'AI: factor_min', 'val', 'factor_min'),
    ('in', 'factor_max'), ('ai', 'AI: factor_max', 'val', 'factor_max'),
    ('in', 'factor_raw'), ('ai', 'AI: factor_raw', 'val', 'factor_raw'), ('ai', 'AI: factor_raw の根拠', 'vq', 'factor_raw'),
    ('in', 'needs_discussion'), ('in', 'resolved_note'), ('in', 'memo'),
]
assert [x[1] for x in EXP_LAYOUT if x[0] == 'in'] == [c[0] for c in COLS_EXP]
assert [x[1] for x in OP_LAYOUT if x[0] == 'in'] == [c[0] for c in COLS_OP]


def show(v, col):
    """AI の値を表示用に。hmd はシートの選択肢の名前に直す。"""
    if v is None:
        return ''
    if col == 'hmd':
        return HMD_LABEL.get(v, v)
    if isinstance(v, list):
        return ', '.join(map(str, v))
    return v


def ai_detail(model):
    """AI の値(2/3 一致)と根拠の引用。行の対応は build_overview_xlsx.gather と同じ(実験・操作の数が回ごとに違えば 1 回目)。
    返り値: {(rid, exp): {列: (値, '[p.頁] 引用')}}、{(rid, exp, m): {...}}"""
    data = {k: load(model, k) for k in '123'}
    E, M = {}, {}

    def pick(trip, c, v, first=False):
        for x in trip:
            d = (x or {}).get(c) or {}
            if first or (v != CHECK and key(d.get('value')) == key(v)):
                q = ' '.join((d.get('quote') or '').split())
                return (v, f'[p.{d.get("page")}] {q}' if q else '')
        return (v, '')

    for rid in data['1']:
        ex = [(data[k].get(rid) or {}).get('experiments') or [] for k in '123']
        nexp_diff = len({len(e) for e in ex}) > 1
        for i in range(len(ex[0])):
            trip = [ex[0][i]] * 3 if nexp_diff else [e[i] if i < len(e) else None for e in ex]
            E[(rid, i + 1)] = {c: pick(trip, c, majority([((x or {}).get(c) or {}).get('value') for x in trip])[0])
                               for c in ('n_total', 'hmd')}
            ms = [(x or {}).get('manipulations') or [] for x in trip]
            nm_diff = len({len(m) for m in ms}) > 1
            for j in range(len(ms[0])):
                mt = [ms[0][j]] * 3 if nm_diff else [m[j] if j < len(m) else None for m in ms]
                d = {}
                for c in ('direction', 'factor_min', 'factor_max'):
                    d[c] = pick(mt, c, majority([((x or {}).get(c) or {}).get('value') for x in mt])[0])
                d['factor_raw'] = pick(mt, 'factor_raw', ((mt[0] or {}).get('factor_raw') or {}).get('value'), first=True)
                M[(rid, i + 1, j + 1)] = d
    return E, M


def qtext(quotes, rid, items):
    qs = [x for it in items for x in quotes[rid].get(it, [])]
    t = '\n'.join(f'[p.{pg}] {q}' for q, pg in qs)
    return t[:32000] + '…(以下略)' if len(t) > 32000 else t


def table(ws, ref, refrows, layout, spec, aival, nrows):
    """ref 列 + layout の列を書く。書く列は黄色・プルダウン、AI の列は灰青。返り値: 列名 -> 列番号"""
    names = ref + [x[1] for x in layout]
    head(ws, names, len(ref))
    pos = {}
    for k, x in enumerate(layout, len(ref) + 1):
        if x[0] == 'in':
            pos[x[1]] = k
        else:
            ws.cell(1, k).fill = AIH
    for r, rr in enumerate(refrows, 2):
        for j, v in enumerate(rr, 1):
            ws.cell(r, j, v).fill = REF
        for k, x in enumerate(layout, len(ref) + 1):
            if x[0] == 'ai':
                ws.cell(r, k, aival(r - 2, x)).fill = AIF
    for k, x in enumerate(layout, len(ref) + 1):
        if x[0] != 'in':
            continue
        typ, ch, d = spec[x[1]]
        add_dv(ws, k, typ, ch, nrows)
        ws.cell(1, k).comment = Comment(d, 'extraction')
        for r in range(2, nrows + 2):
            ws.cell(r, k).fill = REF if typ == 'auto' else INP
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = BODY
            c.alignment = Alignment(vertical='top', wrap_text=True)
    for r in range(2, nrows + 2):
        ws.row_dimensions[r].height = 90
    for k, x in enumerate(layout, len(ref) + 1):
        if x[0] == 'in':
            t = spec[x[1]][0]
            w = 7 if t in ('01', 'auto') else 9 if t == 'num' else 16 if t == 'one' else 30
        else:
            w = 12 if x[2] == 'val' else 45
        ws.column_dimensions[get_column_letter(k)].width = w
    return pos


def build(who, rids, exps, mans, quotes, titles, venues, aiE, aiM):
    wb = Workbook()
    ws = wb.active
    ws.title = '説明'
    lines = [
        (f'抽出シート({who})', True),
        ('抽出の列はすべて人が書く。1 論文を 1 人で書く(Rev.36)。AI の結果は、書く列のすぐ右に参考として並べた(Rev.37)。', False),
        ('', False),
        ('列の色', True),
        ('  黄色 = 書く列。灰色 = 参照(書かない)。灰青(見出しが「AI:」)= AI の参考(書かない)。', False),
        ('  AI の値(n_total・hmd・倍率): AI に 3 回抽出させ、2 回以上で同じだった値。ばらばらなら「要確認」。右の「根拠」はその値の元の文と頁。', False),
        ('  AI の切り抜き(手がかり・同期・測定・帰属・操作対象): AI が本文から抜き出した該当箇所。この列は AI に値を付けさせていない(分類は人が決める)。論文単位なので、実験が複数あると同じ切り抜きが並ぶ。', False),
        ('', False),
        ('AI の参考の使い方', True),
        ('  AI の値・切り抜きは、論文のどこを読めばよいかの目安。値は必ず論文本文で確かめて書く。AI の値が正しければそのまま写してよいが、AI は数字の写し間違いや、別の実験の値を拾うことがある。', False),
        ('  AI に切り抜きが無い項目も、論文に書かれていないとは限らない。見つからなければ本文を探す。', False),
        ('  セルが狭くて読めないときは、セルを選んで数式バーで読むか、引用シートを見る。', False),
        ('', False),
        ('書き方', True),
        ('  実験シート: 1 行 = 1 実験。参加者数は数値(書かれていなければ NR)、それ以外はプルダウン。0/1 の列は当てはまれば全部 1(手がかりが全部 0 なら視覚のみ)。', False),
        ('  操作シート: 1 行 = 1 実験 × 1 つの操作(例: 実験 1 で手と視点の高さを変えていれば 2 行)。target を選ぶ。同じ実験で target が 2 種類以上になると needs_discussion が 1 になり、協議で確定する。', False),
        ('  引用シート: AI が本文から抜き出した該当箇所の一覧(シートの列に関係する 10 項目)。', False),
        ('行の過不足: 実験・操作の行の枠は AI の抽出から作った。足りなければ行を足して同じ形で書く(record_id・exp_no・op_no も書く)。余計な行は memo に「該当なし」と書く。', False),
        ('選択肢に当てはまらないもの: 保留 を選ぶ(選択肢は固定。足さない)。書かれていない → NR、当てはまらない → NA。', False),
        ('空欄は「未記入」の意味。当てはまらない 0/1 の列は 0 を入れる。', False),
        ('field(分野): venue(参照)を目安に、論文の中身で決める。venue が空欄の論文は書誌データに媒体がないもの(スノーボールで追加した分など)なので、論文で媒体を確かめる。', False),
        ('数値の列: 論文に書かれた数をそのまま書く。自由度や表から推定しない。書かれていなければ NR。拡大か縮小かは倍率の最小・最大で分かるので書かない。', False),
        ('', False),
        ('列の定義(docs/extraction_codebook_draft.md の A〜G と同じ):', True),
    ]
    for t, b in lines:
        ws.append([t])
        ws.cell(ws.max_row, 1).font = Font(name=FONT, bold=b, size=11 if b else 10)
    for col, typ, ch, d in COLS_OP + COLS_EXP:
        ws.append([f'  {col}: {d}' + (f'(選択肢: {" / ".join(ch)})' if ch else '')])
        ws.cell(ws.max_row, 1).font = BODY
    ws.column_dimensions['A'].width = 150

    # 実験シート
    we = wb.create_sheet('実験シート')
    ref = ['record_id', 'title', 'venue(参照)', 'exp_no', 'exp_label']
    rows = [e for e in exps if e['record_id'] in rids]

    def eval_(i, x):
        e = rows[i]
        if x[2] == 'q':
            return qtext(quotes, e['record_id'], x[3])
        v, q = aiE.get((e['record_id'], e['exp']), {}).get(x[3], (None, ''))
        return show(v, x[3]) if x[2] == 'val' else q

    n = len(rows)
    table(we, ref, [[e['record_id'], e['title'], venues.get(e['record_id'], ''), e['exp'], e['exp_label']] for e in rows],
          EXP_LAYOUT, {c[0]: c[1:] for c in COLS_EXP}, eval_, n)
    for i, w in enumerate([12, 30, 22, 6, 12], 1):
        we.column_dimensions[get_column_letter(i)].width = w
    we.freeze_panes = 'F2'

    # 操作シート
    wo = wb.create_sheet('操作シート')
    oref = ['record_id', 'exp_no', 'op_no']
    orows = [m for m in mans if m['record_id'] in rids]

    def oval(i, x):
        m = orows[i]
        if x[2] == 'scaled':
            return ' '.join((m['scaled'] or '').split())
        v, q = aiM.get((m['record_id'], m['exp'], m['m']), {}).get(x[3], (None, ''))
        if x[2] == 'val':
            return show(v, x[3])
        return (f'{v}: ' if x[3] == 'direction' and v not in (None, CHECK) else '') + q

    no = len(orows)
    pos = table(wo, oref, [[m['record_id'], m['exp'], m['m']] for m in orows],
                OP_LAYOUT, {c[0]: c[1:] for c in COLS_OP}, oval, no)
    # needs_discussion: 同じ record_id・exp_no で、空でない target が自分と違う行があれば 1
    tL = get_column_letter(pos['target'])
    for r in range(2, no + 41):
        f = (f'=IF(A{r}="","",IF(SUMPRODUCT(($A$2:$A${no + 40}=A{r})*($B$2:$B${no + 40}=B{r})'
             f'*(${tL}$2:${tL}${no + 40}<>"")*(${tL}$2:${tL}${no + 40}<>{tL}{r}))>0,1,0))')
        wo.cell(r, pos['needs_discussion'], f).font = BODY
    for i, w in enumerate([12, 6, 6], 1):
        wo.column_dimensions[get_column_letter(i)].width = w
    wo.freeze_panes = 'D2'

    # 引用シート
    wq = wb.create_sheet('引用シート')
    head(wq, ['record_id', 'title', '項目', '引用の数', '引用([p.頁] 本文の文。AI の 3 回分を合わせ重複を除く)'], 4)
    for rid in sorted(rids):
        for it, ja in ITEMS:
            qs = quotes[rid].get(it, [])
            wq.append([rid, titles.get(rid, ''), ja, len(qs), qtext(quotes, rid, [it])])
    for row in wq.iter_rows(min_row=2):
        for c in row:
            c.font = BODY
            c.alignment = Alignment(vertical='top', wrap_text=True)
    for i, w in enumerate([12, 28, 20, 8, 110], 1):
        wq.column_dimensions[get_column_letter(i)].width = w
    wq.freeze_panes = 'D2'
    wq.auto_filter.ref = wq.dimensions

    path = OUT / 'sheets' / f'extraction_{who}.xlsx'
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return n, no


def load_venues():
    """record_id -> 媒体名。extraction_assignment.csv の DOI(なければ題名)で ResearchVR4.csv を引く(会議名があれば会議名)。"""
    import re
    csv.field_size_limit(10 ** 9)
    norm = lambda t: re.sub(r'[^a-z0-9]', '', (t or '').lower())
    root = HERE.parents[2]
    by_doi, by_title = {}, {}
    for r in csv.DictReader(open(root / 'data' / 'merged' / 'ResearchVR4.csv', encoding='utf-8-sig')):
        v = (r.get('Conference Name') or '').strip() or (r.get('Publication Title') or '').strip()
        if not v:
            continue
        d = (r.get('DOI') or '').strip().lower()
        if d:
            by_doi[d] = v
        by_title.setdefault(norm(r.get('Title')), v)
    out = {}
    for r in csv.DictReader(open(ASSIGN, encoding='utf-8-sig')):
        out[r['record_id']] = by_doi.get((r['doi'] or '').strip().lower()) or by_title.get(norm(r['title']), '')
    return out


def main():
    model = sys.argv[1]
    exps, mans, quotes, titles = gather(model)
    OUT.mkdir(parents=True, exist_ok=True)
    write_options()
    venues = load_venues()
    aiE, aiM = ai_detail(model)
    rows = list(csv.DictReader(open(ASSIGN, encoding='utf-8-sig')))
    assign = {r['record_id']: r['extractor'] for r in rows}
    titles = {r['record_id']: r['title'] for r in rows}
    for e in exps:
        e['title'] = titles.get(e['record_id'], e['title'])
    missing = [r for r in assign if r not in quotes]
    if missing:
        raise SystemExit(f'AI の抽出が無い論文: {missing}')
    by = collections.defaultdict(set)
    for rid in assign:
        by[assign[rid]].add(rid)
    for who, rids in sorted(by.items()):
        n, no = build(who, rids, exps, mans, quotes, titles, venues, aiE, aiM)
        print(who, 'papers', len(rids), 'experiments', n, 'operations', no)


if __name__ == '__main__':
    main()
