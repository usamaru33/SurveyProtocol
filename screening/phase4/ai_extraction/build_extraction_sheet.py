"""人が値を書く抽出シートを作る(Rev.36。決定論的。LLM は使わない)。

Rev.36 で、抽出の列はすべて人が書く(事実の列も)。LLM の値はシートに載せない。
LLM は Rev.31 どおり、該当箇所の引用と頁だけを参考として引用シートに出す(17 項目)。

実験と操作の行の枠は LLM の抽出(v0.9.1。3 回で数が違えば 1 回目)から作る(値は入れない)。
足りなければ担当者が行を足し、余計な行は memo に「該当なし」と書く。
担当者 = assignment.csv の extractor。選択肢は options.csv(コードブックの B〜G)。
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
from build_overview_xlsx import gather

FONT = 'Arial'
OUT = HERE.parent / 'extraction'
HEAD = Font(name=FONT, bold=True, color='FFFFFF')
HFILL = PatternFill('solid', fgColor='305496')
REF = PatternFill('solid', fgColor='EDEDED')   # 参照(書かない)
INP = PatternFill('solid', fgColor='FFF2CC')   # 書くところ
BODY = Font(name=FONT, size=10)

# (列, 型, 選択肢, 定義)
COLS_EXP = [
    ('field', 'one', ['HCI・CS', '心理・神経科学', 'その他'], '分野。venue を目安に、論文の中身で決める'),
    ('n_total', 'num', None, '除外前の人数(整数)。書かれていなければ NR'),
    ('n_analyzed', 'num', None, '分析に使った人数(整数)。NR 可'),
    ('n_female', 'num', None, '女性の人数(整数)。NR 可。割合だけなら人数に直さず NR にしてメモ'),
    ('age_mean', 'num', None, '平均年齢。NR 可'),
    ('age_group', 'one', ['成人', '子ども', '高齢者', '混在', 'NR'], '対象者の年齢層'),
    ('sample_source', 'one', ['大学(学生・職員)', '一般', '臨床群', 'NR'], '参加者の集め方'),
    ('hmd', 'one', ['HTC Vive', 'Vive Pro(Pro 2 含む)', 'Oculus Rift DK1・DK2', 'Rift CV1', 'Rift S',
                    'Quest・Quest 2・Quest 3', 'Valve Index', 'nVisor SX111', '保留', 'NR'],
     '参加者がかぶった HMD。選択肢にない機種は 保留 にして機種名をメモ'),
    ('social', 'one', ['他者のアバターあり', 'なし'], '他者のアバターがいたか。記述がなければ なし'),
    ('indiv_height', '01', None, '個人差として分析した: 身長'),
    ('indiv_gender', '01', None, '個人差として分析した: 性別'),
    ('indiv_age', '01', None, '個人差として分析した: 年齢'),
    ('indiv_bmi', '01', None, '個人差として分析した: BMI・体形'),
    ('indiv_hold', '01', None, '個人差として分析した: 保留(上のどれでもない)'),
    ('indiv_none', '01', None, '個人差の分析なし(刺激の調整のためだけに測った特徴は数えない)'),
    ('null_effect', 'one', ['効果なしの条件あり', 'なし', 'NR'], 'スケールの操作で効果が出なかった条件があるか'),
    ('nv_touch', '01', None, '触覚(視覚と対応した接触・物体への接触)'),
    ('nv_audio', '01', None, '聴覚(操作の一部として変わる音。全条件で同じ音が鳴るだけは数えない)'),
    ('nv_proprio', '01', None, '固有感覚・運動(歩行、リーチなど自分の動き)'),
    ('nv_vestibular', '01', None, '前庭'),
    ('nv_none', '01', None, '視覚のみ'),
    ('synchrony', 'one', ['同期のみ', '同期と非同期を比較', '非同期のみ', 'なし・NR'], '動きとの連動'),
    ('task_estimate_verbal', '01', None, 'サイズ・距離・身長の言語・数値報告'),
    ('task_estimate_action', '01', None, '行為による推定(手で幅を示す、ブラインドウォーク、リーチ)'),
    ('task_affordance', '01', None, '通過・到達できるかの判断'),
    ('task_manipulation', '01', None, '物体の把持・選択・操作'),
    ('task_locomotion', '01', None, '移動・探索'),
    ('task_exposure', '01', None, '身体所有感の誘導・観察だけ'),
    ('task_matching', '01', None, '調整・マッチング(比較物の大きさ・位置を動かして合わせる)'),
    ('task_comparison', '01', None, '比較判断(2 肢強制選択など)'),
    ('task_avatar_rating', '01', None, 'アバターの評定・選択(体の違う複数のアバターから選ぶ・評定する)'),
    ('task_hold', '01', None, '保留: 上のどれにも当たらない課題'),
    ('dv_questionnaire', '01', None, '質問紙(所有感・存在感など主観)'),
    ('dv_size_estimate', '01', None, 'サイズ・距離の推定値'),
    ('dv_behavior', '01', None, '行動指標(時間・精度・軌跡)'),
    ('dv_physio', '01', None, '生理指標(EDA・心拍など)'),
    ('dv_drift', '01', None, '固有感覚ドリフト'),
    ('dv_threshold', '01', None, '心理物理の閾値(JND・PSE)'),
    ('dv_body_image', '01', None, '身体イメージ・満足度(Figure Rating Scale など)'),
    ('main_finding', 'text', None, '主な結果を 1 文で(日本語可)。表の脚注・本文用'),
    ('attribution_quote', 'text', None, '知覚の変化を何のせいと説明したかを示す原文の引用 + 頁(引用シートの 17 から選んで貼る)。値は分類で付ける'),
    ('memo', 'text', None, '迷ったこと。協議したいものは「協議」と書く'),
]
COLS_OP = [
    ('target', 'one', ['自己アバターの全身', '自己アバターの部位', '視点だけ', '環境・物体', '他者のアバター', '保留'],
     '大きさを変えた対象。「視点だけ」は体を変えずに眼高・IPD だけを変えた場合に限る'),
    ('body_part', 'one', ['手', '腕', '脚', '胴・腹部', '保留', 'NA'], 'target = 自己アバターの部位のときだけ。それ以外は NA'),
    ('body_shape', '01', None, '体形の変化(太る・痩せる)なら 1'),
    ('direction', 'one', ['拡大', '縮小', '両方', 'NR'], 'この変えた量の向き(基準より大きくしたか小さくしたか)'),
    ('factor_min', 'num', None, '倍率の最小(基準 = 1.0)。% や cm は倍率に直す。直せなければ NR'),
    ('factor_max', 'num', None, '倍率の最大(基準 = 1.0)。直せなければ NR'),
    ('factor_levels', 'num', None, '倍率の水準の数(基準を含む)'),
    ('factor_raw', 'text', None, '論文の書き方のまま(例「20cm / 40cm 延長」)。書かれた値どうしを割って倍率を作らない'),
    ('needs_discussion', 'auto', None, '同じ実験の行の target が 2 種類以上なら自動で 1(式)。協議で確定したら resolved_note に結論を書く'),
    ('resolved_note', 'text', None, '協議の結論'),
    ('memo', 'text', None, '迷ったこと'),
]
ITEMS = [('n_total', '1 参加者数'), ('n_analyzed', '2 分析した人数'), ('population', '3 対象者'),
         ('device', '4 HMD'), ('scale_target', '5 大きさを変えた対象'), ('scale_factor', '6 倍率'),
         ('scale_direction', '7 向き'), ('non_visual', '8 視覚以外の手がかり'), ('non_visual_detail', '9 手がかりの詳細'),
         ('action_contingent', '10 動きとの連動(同期)'), ('task', '11 課題'), ('outcome_measures', '12 測定'),
         ('social_context', '13 他者'), ('individual_diff', '14 個人差'), ('null_effect', '15 効果なし'),
         ('main_finding', '16 主な結果'), ('attribution_quote', '17 帰属')]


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


def build(who, rids, exps, mans, quotes, titles, venues):
    wb = Workbook()
    ws = wb.active
    ws.title = '説明'
    lines = [
        (f'抽出シート({who})', True),
        ('抽出の列をすべて人が書くシート(Rev.36)。AI の値は載せていない。', False),
        ('', False),
        ('書くところ: 黄色の列。灰色の列は参照用(書かない)。', True),
        ('  実験シート: 1 行 = 1 実験。人数・年齢・倍率は数値(書かれていなければ NR)、それ以外はプルダウン。0/1 の列は当てはまれば全部 1。', False),
        ('  操作シート: 1 行 = 1 実験 × 1 変えた量。target を選ぶ。同じ実験で target が 2 種類以上になると needs_discussion が 1 になり、協議で確定する。', False),
        ('  引用シート: AI が本文から抜き出した該当箇所(17 項目)。探す手間を減らすための参考。値は必ず論文本文で確かめて書く(AI は数字を写し間違えることがある)。', False),
        ('', False),
        ('行の過不足: 実験・操作の行の枠は AI の抽出から作った(値は入れていない)。足りなければ行を足して同じ形で書く(record_id・exp_no・op_no も書く)。余計な行は memo に「該当なし」と書く。', False),
        ('選択肢に当てはまらないもの: 保留 を選ぶ(選択肢は固定。足さない)。書かれていない → NR、当てはまらない → NA。', False),
        ('空欄は「未記入」の意味。当てはまらない 0/1 の列は 0 を入れる。', False),
        ('field(分野): venue(参照)を目安に、論文の中身で決める。venue が空欄の論文は書誌データに媒体がないもの(スノーボールで追加した分など)なので、論文で媒体を確かめる。', False),
        ('数値の列: 論文に書かれた数をそのまま書く。自由度や表から推定しない。書かれていなければ NR。', False),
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
    head(we, ref + [c[0] for c in COLS_EXP], len(ref))
    rows = [e for e in exps if e['record_id'] in rids]
    for e in rows:
        we.append([e['record_id'], e['title'], venues.get(e['record_id'], ''), e['exp'], e['exp_label']] + [None] * len(COLS_EXP))
    n = len(rows)
    for j, (col, typ, ch, d) in enumerate(COLS_EXP, len(ref) + 1):
        add_dv(we, j, typ, ch, n)
        we.cell(1, j).comment = Comment(d, 'extraction')
        for r in range(2, n + 2):
            we.cell(r, j).fill = INP
    for r in range(2, n + 2):
        for j in range(1, len(ref) + 1):
            we.cell(r, j).fill = REF
    for row in we.iter_rows(min_row=2):
        for c in row:
            c.font = BODY
            c.alignment = Alignment(vertical='top', wrap_text=True)
    widths = [12, 30, 22, 6, 12] + [7 if t == '01' else 9 if t == 'num' else 16 if t == 'one' else 40 for _, t, _, _ in COLS_EXP]
    for i, w in enumerate(widths, 1):
        we.column_dimensions[get_column_letter(i)].width = w
    we.freeze_panes = 'F2'

    # 操作シート
    wo = wb.create_sheet('操作シート')
    oref = ['record_id', 'exp_no', 'op_no', 'scaled_quote(何を変えたか、AI の引用)']
    head(wo, oref + [c[0] for c in COLS_OP], len(oref))
    orows = [m for m in mans if m['record_id'] in rids]
    for m in orows:
        wo.append([m['record_id'], m['exp'], m['m'], m['scaled']] + [None] * len(COLS_OP))
    no = len(orows)
    # needs_discussion: 同じ record_id・exp_no で、空でない target が自分と違う行があれば 1
    NC = len(oref) + 1  # target の列
    tL = get_column_letter(NC)
    for r in range(2, no + 41):
        f = (f'=IF(A{r}="","",IF(SUMPRODUCT(($A$2:$A${no + 40}=A{r})*($B$2:$B${no + 40}=B{r})'
             f'*(${tL}$2:${tL}${no + 40}<>"")*(${tL}$2:${tL}${no + 40}<>{tL}{r}))>0,1,0))')
        wo.cell(r, len(oref) + 1 + [c[0] for c in COLS_OP].index('needs_discussion'), f)
    for j, (col, typ, ch, d) in enumerate(COLS_OP, len(oref) + 1):
        add_dv(wo, j, typ, ch, no)
        wo.cell(1, j).comment = Comment(d, 'extraction')
        for r in range(2, no + 2):
            wo.cell(r, j).fill = REF if typ == 'auto' else INP
    for r in range(2, no + 2):
        for j in range(1, len(oref) + 1):
            wo.cell(r, j).fill = REF
    for row in wo.iter_rows(min_row=2):
        for c in row:
            c.font = BODY
            c.alignment = Alignment(vertical='top', wrap_text=True)
    for i, w in enumerate([12, 6, 6, 50] + [18 if t == 'one' else 9 if t in ('01', 'num', 'auto') else 30 for _, t, _, _ in COLS_OP], 1):
        wo.column_dimensions[get_column_letter(i)].width = w
    wo.freeze_panes = 'E2'

    # 引用シート
    wq = wb.create_sheet('引用シート')
    head(wq, ['record_id', 'title', '項目', '引用の数', '引用([p.頁] 本文の文。AI の 3 回分を合わせ重複を除く)'], 4)
    for rid in sorted(rids):
        for it, ja in ITEMS:
            qs = quotes[rid].get(it, [])
            txt = '\n'.join(f'[p.{pg}] {q}' for q, pg in qs)
            if len(txt) > 32000:
                txt = txt[:32000] + '…(以下略)'
            wq.append([rid, titles.get(rid, ''), ja, len(qs), txt])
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
    """record_id -> 媒体名。assignment.csv の DOI(なければ題名)で ResearchVR4.csv を引く(会議名があれば会議名)。"""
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
    for r in csv.DictReader(open(HERE.parent / 'assignment.csv', encoding='utf-8-sig')):
        out[r['record_id']] = by_doi.get((r['doi'] or '').strip().lower()) or by_title.get(norm(r['title']), '')
    return out


def main():
    model = sys.argv[1]
    exps, mans, quotes, titles = gather(model)
    OUT.mkdir(parents=True, exist_ok=True)
    write_options()
    venues = load_venues()
    assign = {r['record_id']: r['extractor'] for r in csv.DictReader(open(HERE.parent / 'assignment.csv', encoding='utf-8-sig'))}
    by = collections.defaultdict(set)
    for rid in quotes:
        by[assign[rid]].add(rid)
    for who, rids in sorted(by.items()):
        n, no = build(who, rids, exps, mans, quotes, titles, venues)
        print(who, 'papers', len(rids), 'experiments', n, 'operations', no)


if __name__ == '__main__':
    main()
