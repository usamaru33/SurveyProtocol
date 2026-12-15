"""抽出結果(v0.9.1、3 回)をまとめた Excel を作る(決定論的。LLM は使わない)。

値: 3 回のうち 2 回以上で同じ値。3 回ともばらばらのセルは「要確認」。
実験の数が回ごとに違う論文は 1 回目の実験を使い、flag に書く。
人の確認(value_check)の前の値なので、集計は目安。

使い方: python -X utf8 build_overview_xlsx.py <model_dir> <出力.xlsx>
"""
import csv, collections, sys
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from verify_locate import load, HERE
from check_values import COLS, key

FONT = 'Arial'
MC = ['direction', 'factor_min', 'factor_max', 'factor_levels', 'factor_raw']
CHECK = '要確認'
ITEMS = [('n_total', '参加者数'), ('n_analyzed', '分析した人数'), ('population', '対象者・年齢・性別'), ('device', '装置(HMD)'),
         ('scale_target', '大きさを変えた対象'), ('scale_factor', '倍率'), ('scale_direction', '方向'), ('non_visual', '視覚以外の手がかり'),
         ('non_visual_detail', '手がかりの詳細'), ('action_contingent', '動きとの連動(同期)'), ('task', '課題'),
         ('outcome_measures', '測定'), ('social_context', '他者の存在'), ('individual_diff', '個人差'), ('null_effect', '効果なし'),
         ('main_finding', '主な結果'), ('attribution_quote', '帰属(何のせいと説明したか)')]


def majority(vals):
    ks = [key(v) if v is not None else '<なし>' for v in vals]
    top, cnt = collections.Counter(ks).most_common(1)[0]
    if cnt >= 2 and top != '<なし>':
        return vals[ks.index(top)], cnt
    return CHECK, 1


def cellval(v):
    if v == 'none':
        return 'none'
    if isinstance(v, list):
        return ', '.join(map(str, v))
    return v


def gather(model):
    data = {k: load(model, k) for k in '123'}
    titles = {r['record_id']: r['title'] for r in csv.DictReader(open(HERE.parent / 'assignment.csv', encoding='utf-8-sig'))}
    exps, mans = [], []
    for rid in sorted(data['1']):
        ex = [(data[k].get(rid) or {}).get('experiments') or [] for k in '123']
        nexp_diff = len({len(e) for e in ex}) > 1
        for i in range(len(ex[0])):
            trip = [ex[0][i]] * 3 if nexp_diff else [e[i] if i < len(e) else None for e in ex]  # 数が違えば 1 回目
            row = dict(record_id=rid, title=titles.get(rid, ''), exp=i + 1, exp_label=trip[0].get('exp_label', ''))
            flags = ['実験の数が回ごとに違う(1回目の値)'] if nexp_diff else []
            for c in COLS:
                v, cnt = majority([((x or {}).get(c) or {}).get('value') for x in trip])
                row[c] = cellval(v)
                if v == CHECK:
                    flags.append(c)
            ms = [(x or {}).get('manipulations') or [] for x in trip]
            nm_diff = len({len(m) for m in ms}) > 1
            nm = len(ms[0])
            if nm_diff:
                flags.append('操作の数が回ごとに違う(1回目の操作)')
            row['n_manip'] = nm
            row['flag'] = '; '.join(flags)
            exps.append(row)
            for j in range(nm):
                mtrip = [m[j] if j < len(m) else None for m in ms] if not nm_diff else [ms[0][j]] * 3
                mr = dict(record_id=rid, exp=i + 1, m=j + 1,
                          scaled=((mtrip[0] or {}).get('scaled') or {}).get('quote', ''))
                mf = []
                for c in MC:
                    vals = [((x or {}).get(c) or {}).get('value') for x in mtrip]
                    if c == 'factor_raw':
                        mr[c] = cellval(vals[0])
                        continue
                    v, _ = majority(vals)
                    mr[c] = cellval(v)
                    if v == CHECK:
                        mf.append(c)
                mr['flag'] = '; '.join(mf + (['操作の数が回ごとに違う'] if nm_diff else []))
                mans.append(mr)
    quotes = {}
    for rid in sorted(data['1']):
        seen, out = set(), collections.defaultdict(list)
        for k in '123':
            for it, lst in ((data[k].get(rid) or {}).get('fields') or {}).items():
                for q in lst if isinstance(lst, list) else []:
                    t = (q.get('quote') or '').strip()
                    n = ' '.join(t.split()).lower()
                    if t and (it, n) not in seen:
                        seen.add((it, n))
                        out[it].append((' '.join(t.split()), q.get('page')))
        quotes[rid] = out
    return exps, mans, quotes, titles


HEAD = Font(name=FONT, bold=True, color='FFFFFF')
HFILL = PatternFill('solid', fgColor='305496')
BODY = Font(name=FONT, size=10)


def style_table(ws, ncol, widths):
    for c in ws[1][:ncol]:
        c.font = HEAD
        c.fill = HFILL
        c.alignment = Alignment(wrap_text=True, vertical='center')
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = BODY
            c.alignment = Alignment(vertical='top', wrap_text=isinstance(c.value, str) and len(c.value) > 30)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'B2'
    ws.auto_filter.ref = ws.dimensions


def bar(ws, title, cats, vals, anchor, ytitle='実験の数', xtitle=None):
    ch = BarChart()
    ch.type = 'col'
    ch.title = title
    ch.y_axis.title = ytitle
    if xtitle:
        ch.x_axis.title = xtitle
    ch.add_data(vals, titles_from_data=True)
    ch.set_categories(cats)
    ch.legend = None
    ch.roundedCorners = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    ch.y_axis.majorGridlines = None
    ch.title.overlay = False
    ch.x_axis.title and setattr(ch.x_axis.title, 'overlay', False)
    ch.y_axis.title.overlay = False
    ch.gapWidth = 60
    ch.height, ch.width = 7, 13
    ch.series[0].graphicalProperties.solidFill = '4472C4'
    ch.series[0].graphicalProperties.line.solidFill = '4472C4'
    ws.add_chart(ch, anchor)


def main():
    model, dst = sys.argv[1], sys.argv[2]
    exps, mans, quotes, titles = gather(model)
    papers = sorted(quotes)
    wb = Workbook()

    # 説明
    ws = wb.active
    ws.title = '説明'
    lines = [
        ('抽出結果のまとめ(v0.9.1、暫定 Include 53 件)', True),
        ('', False),
        ('値の出どころ: LLM(claude-sonnet-5-5)で各論文を 3 回抽出し、2 回以上で同じだった値を載せた。', False),
        ('3 回ともばらばらのセルは「要確認」。実験や操作の数が回ごとに違う論文は 1 回目の値を使い、flag 列に書いた。', False),
        ('人の確認(screening/phase4/extraction/value_check)の前の値。論文の数字にはせず、全体像を見る目安として使う。', False),
        ('NR = 書かれていない、NA = 当てはまらない、HOLD = 選択肢に当てはまらない(保留)。数値の列の NR などはグラフの集計から外れる。', False),
        ('', False),
        ('シート:', True),
        ('  実験データ: 1 行 = 1 実験。人数・年齢・HMD など', False),
        ('  操作データ: 1 行 = 1 実験 × 1 変えた量。方向・倍率', False),
        ('  グラフ: 数値の列(人数・女性の割合・平均年齢・倍率・水準の数)の分布。数はこのシートの式で実験データ・操作データから数えている', False),
        ('  集計テーブル: 選択肢の列(年齢層・対象者・HMD・他者のアバター・個人差・効果なし・方向)の数と、17 項目の引用の数', False),
        ('  引用(17項目): 1 行 = 1 論文 × 1 項目。AI が本文から抜き出した文(値は人が書く項目も含む)', False),
        ('', False),
        ('操作対象・手がかり・課題・測定・帰属などの分類の材料は、人が抽出シートで書くのでここには無い(Rev.35)。', False),
    ]
    for t, b in lines:
        ws.append([t])
        ws.cell(ws.max_row, 1).font = Font(name=FONT, bold=b, size=12 if b else 10)
    ws.column_dimensions['A'].width = 120

    # 実験データ
    we = wb.create_sheet('実験データ')
    hdr = ['record_id', 'title', 'exp', 'exp_label', 'n_total', 'n_analyzed', 'n_female', 'female_ratio',
           'age_mean', 'age_group', 'sample_source', 'hmd', 'social', 'indiv_diff', 'null_effect', 'n_manip', 'flag']
    we.append(hdr)
    for i, r in enumerate(exps, 2):
        we.append([r['record_id'], r['title'], r['exp'], r['exp_label'], r['n_total'], r['n_analyzed'], r['n_female'],
                   f'=IF(AND(ISNUMBER(G{i}),ISNUMBER(E{i}),E{i}>0),G{i}/E{i},"")',
                   r['age_mean'], r['age_group'], r['sample_source'], r['hmd'], r['social'], r['indiv_diff'],
                   r['null_effect'], r['n_manip'], r['flag']])
        we.cell(i, 8).number_format = '0%'
    style_table(we, len(hdr), [12, 40, 5, 14, 9, 9, 9, 9, 9, 11, 12, 13, 10, 24, 10, 8, 30])
    ne = len(exps) + 1

    # 操作データ
    wm = wb.create_sheet('操作データ')
    mh = ['record_id', 'exp', 'm', 'scaled(何を変えたか、AI の引用)', 'direction', 'factor_min', 'factor_max',
          'factor_levels', 'factor_raw', 'flag']
    wm.append(mh)
    for r in mans:
        wm.append([r['record_id'], r['exp'], r['m'], r['scaled'], r['direction'], r['factor_min'], r['factor_max'],
                   r['factor_levels'], r['factor_raw'], r['flag']])
    style_table(wm, len(mh), [12, 5, 4, 50, 10, 10, 10, 10, 30, 24])
    nm = len(mans) + 1

    # 引用(17項目)
    wq = wb.create_sheet('引用(17項目)')
    qh = ['record_id', 'title', '項目', '項目(日本語)', '引用の数', '引用([p.頁] 本文の文。3 回分を合わせ重複を除く)']
    wq.append(qh)
    for rid in papers:
        for it, ja in ITEMS:
            qs_ = quotes[rid].get(it, [])
            txt = '\n'.join(f'[p.{pg}] {q}' for q, pg in qs_)
            if len(txt) > 32000:
                txt = txt[:32000] + '…(以下略)'
            wq.append([rid, titles.get(rid, ''), it, ja, len(qs_), txt])
    style_table(wq, len(qh), [12, 30, 18, 18, 8, 110])
    for row_ in wq.iter_rows(min_row=2):
        row_[5].alignment = Alignment(wrap_text=True, vertical='top')
    nq = wq.max_row

    E = "'実験データ'!"
    M = "'操作データ'!"

    # グラフ
    wg = wb.create_sheet('グラフ')
    wg['A1'] = '数値の列の分布(実験データ・操作データから式で数えている)'
    wg['A1'].font = Font(name=FONT, bold=True, size=12)

    def hist(top, title, rng, bins, label_fmt, anchor, ytitle='実験の数', note=None):
        """bins: [(label, lo, hi)]、lo <= x < hi。None は端なし。"""
        wg.cell(top, 1, title).font = Font(name=FONT, bold=True)
        wg.cell(top + 1, 1, '区間').font = Font(name=FONT, bold=True)
        wg.cell(top + 1, 2, ytitle).font = Font(name=FONT, bold=True)
        for k, (lab, lo, hi) in enumerate(bins):
            r = top + 2 + k
            wg.cell(r, 1, lab).font = BODY
            conds = []
            if lo is not None:
                conds.append(f'{rng},">={lo}"')
            if hi is not None:
                conds.append(f'{rng},"<{hi}"')
            if lo is not None and hi is not None and lo == hi:
                conds = [f'{rng},{lo}']
            wg.cell(r, 2, f'=COUNTIFS({",".join(conds)})').font = BODY
        last = top + 1 + len(bins)
        r = last + 1
        wg.cell(r, 1, '数値なし(NR など)').font = BODY
        wg.cell(r, 2, f'=COUNTA({rng})-COUNT({rng})').font = BODY
        if note:
            wg.cell(r + 1, 1, note).font = Font(name=FONT, size=9, italic=True)
        bar(wg, title, Reference(wg, min_col=1, min_row=top + 2, max_row=last),
            Reference(wg, min_col=2, min_row=top + 1, max_row=last), anchor, ytitle)
        return r + 3

    t = 3
    t = max(hist(t, '参加者数(除外前)', f'{E}$E$2:$E${ne}',
                      [('<20', None, 20), ('20–29', 20, 30), ('30–39', 30, 40), ('40–59', 40, 60), ('60–99', 60, 100), ('100以上', 100, None)],
                      None, 'D3'), 18)
    t = max(hist(t, '女性の割合', f'{E}$H$2:$H${ne}',
                 [('<30%', None, 0.3), ('30–40%', 0.3, 0.4), ('40–50%', 0.4, 0.5), ('50–60%', 0.5, 0.6), ('60%以上', 0.6, None)],
                 None, f'D{t}', note='女性の人数 ÷ 参加者数(除外前)'), t + 15)
    t = max(hist(t, '平均年齢', f'{E}$I$2:$I${ne}',
                 [('<20', None, 20), ('20–24', 20, 25), ('25–29', 25, 30), ('30–39', 30, 40), ('40以上', 40, None)],
                 None, f'D{t}'), t + 15)
    fb = [('<0.5', None, 0.5), ('0.5–0.8', 0.5, 0.8), ('0.8–1', 0.8, 1), ('1(通常)', 1, 1), ('1–1.25', 1.0000001, 1.25),
          ('1.25–2', 1.25, 2), ('2–4', 2, 4), ('4以上', 4, None)]
    t = max(hist(t, '倍率(最小)', f'{M}$F$2:$F${nm}', fb, None, f'D{t}', '操作の数',
                 note='通常の大きさ = 1。倍率に換算できない操作(長さだけの記載など)は数値なしに入る'), t + 15)
    t = max(hist(t, '倍率(最大)', f'{M}$G$2:$G${nm}', fb, None, f'D{t}', '操作の数'), t + 15)
    t = max(hist(t, '水準の数(1 つの操作で見せた大きさの数)', f'{M}$H$2:$H${nm}',
                 [('1', 1, 1), ('2', 2, 2), ('3', 3, 3), ('4', 4, 4), ('5–6', 5, 7), ('7以上', 7, None)], None, f'D{t}', '操作の数'), t + 15)
    wg.column_dimensions['A'].width = 22
    wg.column_dimensions['B'].width = 10

    # 集計テーブル
    wt = wb.create_sheet('集計テーブル')
    for k, (t, b) in enumerate([
        ('選択肢の列の集計', True),
        ('見方: 1 つの表が実験データの 1 列。「値」はその列に入りうる値、「意味」はその日本語訳、', False),
        ('「実験の数」はその値になった実験がいくつあるか、「割合」は全実験(78)のうちの割合。', False),
        ('例: 年齢層の表で adults が 46 なら、78 実験のうち 46 実験の参加者が全員 18〜64 歳だった、ということ。', False),
        ('方向の表だけは実験ではなく操作(実験 × 変えた量、71)を数えている。最後の表は 17 項目の引用がいくつの論文で見つかったか。', False),
    ], 1):
        wt.cell(k, 1, t).font = Font(name=FONT, bold=b, size=12 if b else 10)
    row = 7

    def table(title, rng, choices, total_rng, contains=False, unit='実験'):
        nonlocal row
        wt.cell(row, 1, title).font = Font(name=FONT, bold=True)
        row += 1
        for j, h in enumerate(['値', '意味', unit + 'の数', '割合']):
            c = wt.cell(row, 1 + j, h)
            c.font = HEAD
            c.fill = HFILL
        row += 1
        for ch, meaning in choices:
            wt.cell(row, 1, ch).font = BODY
            wt.cell(row, 2, meaning).font = BODY
            crit = f'"*{ch}*"' if contains else f'"{ch}"'
            wt.cell(row, 3, f'=COUNTIF({rng},{crit})').font = BODY
            wt.cell(row, 4, f'=IF(COUNTA({total_rng})=0,"",C{row}/COUNTA({total_rng}))').font = BODY
            wt.cell(row, 4).number_format = '0%'
            row += 1
        wt.cell(row, 1, '合計(' + unit + ')').font = Font(name=FONT, bold=True)
        wt.cell(row, 3, f'=COUNTA({total_rng})').font = Font(name=FONT, bold=True)
        if contains:
            wt.cell(row + 1, 1, '1 実験に複数の値が入るので、数の合計は実験の数と一致しない').font = Font(name=FONT, size=9, italic=True)
            row += 1
        row += 2

    SP = [('NR', '論文に書かれていない'), ('NA', '当てはまらない'), ('HOLD', '選択肢のどれにも当てはまらない(保留)'),
          (CHECK, 'AI の 3 回がばらばら(人が確認)')]
    sp = lambda *ks: [x for x in SP if x[0] in ks]
    R = lambda col: f"{E}${col}$2:${col}${ne}"
    table('年齢層', R('J'), [('adults', '全員 18〜64 歳'), ('children', '全員 18 歳未満'), ('older_adults', '全員 65 歳以上'),
                          ('mixed', '複数の年齢層にまたがる')] + sp('NR', 'NA', 'HOLD', CHECK), R('A'))
    table('対象者', R('K'), [('university', '大学の学生・職員'), ('general', '一般(クラウドソーシング・企業など)'),
                          ('clinical', '患者・臨床群')] + sp('NR', 'HOLD', CHECK), R('A'))
    table('HMD', R('L'), [('HTC_Vive', 'HTC Vive(初代)'), ('Vive_Pro', 'Vive Pro / Pro 2 / Pro Eye'), ('Rift_DK', 'Oculus Rift DK1・DK2'),
                       ('Rift_CV1', 'Oculus Rift(製品版 CV1)'), ('Rift_S', 'Oculus Rift S'), ('Quest', 'Quest / Quest 2 / 3 / Pro'),
                       ('Valve_Index', 'Valve Index'), ('nVisor_SX111', 'NVIS nVisor SX111')] + sp('NR', 'HOLD', CHECK), R('A'))
    table('他者のアバター', R('M'), [('present', '仮想環境に他者(アバター・エージェント)がいる'), ('absent', 'いない')] + sp('NR', 'HOLD', CHECK), R('A'))
    table('個人差(分析に使った特性)', R('N'), [('height', '身長'), ('gender', '性別'), ('age', '年齢'), ('bmi_body_shape', 'BMI・体形'),
                                    ('HOLD', 'それ以外の特性(VR 経験など)'), ('none', '分析に使っていない'), (CHECK, 'AI の 3 回がばらばら(人が確認)')],
          R('A'), contains=True)
    table('効果なしの条件', R('O'), [('yes', '少なくとも 1 つの条件・測定で、大きさの操作の効果が有意でなかった'),
                              ('no', '大きさの操作の効果はすべて有意'), ('NR', '統計的な検定の報告がない'), (CHECK, 'AI の 3 回がばらばら(人が確認)')], R('A'))
    table('方向', f"{M}$E$2:$E${nm}", [('enlarged', '大きくした'), ('reduced', '小さくした'), ('both', '大きくも小さくもした')]
          + sp('NR', 'HOLD', CHECK), f"{M}$A$2:$A${nm}", unit='操作')

    # 17 項目の引用がいくつの論文で見つかったか
    Q = "'引用(17項目)'!"
    wt.cell(row, 1, '17 項目の引用(AI が本文から抜き出した文。3 回分を合わせて重複を除いた)').font = Font(name=FONT, bold=True)
    row += 1
    for j, h in enumerate(['項目', '意味', '引用があった論文', '引用の数(合計)']):
        c = wt.cell(row, 1 + j, h)
        c.font = HEAD
        c.fill = HFILL
    row += 1
    for it, ja in ITEMS:
        wt.cell(row, 1, it).font = BODY
        wt.cell(row, 2, ja).font = BODY
        wt.cell(row, 3, f'=COUNTIFS({Q}$C$2:$C${nq},"{it}",{Q}$E$2:$E${nq},">0")').font = BODY
        wt.cell(row, 4, f'=SUMIFS({Q}$E$2:$E${nq},{Q}$C$2:$C${nq},"{it}")').font = BODY
        row += 1
    wt.cell(row, 1, '論文の数').font = Font(name=FONT, bold=True)
    wt.cell(row, 3, len(papers)).font = Font(name=FONT, bold=True)
    wt.column_dimensions['A'].width = 26
    wt.column_dimensions['B'].width = 46
    wt.column_dimensions['C'].width = 14
    wt.column_dimensions['D'].width = 14

    wb._sheets = [wb[n] for n in ['説明', 'グラフ', '集計テーブル', '実験データ', '操作データ', '引用(17項目)']]
    wb.save(dst)
    print('experiments', len(exps), 'manipulations', len(mans))


if __name__ == '__main__':
    main()
