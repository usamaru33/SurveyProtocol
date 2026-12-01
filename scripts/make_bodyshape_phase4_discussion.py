#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_bodyshape_phase4_discussion.py — 体形の論文の Phase 4 協議用 Excel を作る
================================================================================

【何を】
  体形の Phase 3b 再判定(`screening/rescreen_bodyshape/`)の結果を集計し、Phase 4 の協議にかける
  体形関係の記録を 1 つの Excel(協議用)にまとめる。協議では 3 人が互いの判定を見て決めるので、
  評価者ごとの判定を 1 行に並べる(`make_consensus_sheet.py` と同じ考え方。独立性の原則は判定中のもの)。

【シート】
  要約            再判定の件数の流れ(61 件 → Phase 4 へ戻る/要協議/除外)
  再判定の結果    61 件すべての、著者・第 2 評価者の判定と結果の区分
  Phase4協議      協議にかける記録。A=再判定で Include(4)、B=再判定で要協議(Unsure を含む)、
                  C=Phase 4 に元からある体形の記録(`body_shape_trace.csv` の「Phase4 対象」14 件 +
                  暫定判定で【保留: 体形の扱い】にした記録 + 分析メモ §2 の表にある記録)。右 3 列(★)が記入欄。

【入出力】
  入力: screening/rescreen_bodyshape/rescreen_sheet_author.xlsx
        screening/rescreen_bodyshape/result/rescreen_stage2_sheet_{kataoka,watanabe*}.xlsx
        screening/rescreen_bodyshape/targets.csv
        screening/phase4/result/phase4_sheet_*.xlsx、provisional_decisions_20261121.csv
        screening/stage1/sheet_author.csv(要旨)、outputs/body_shape_trace.csv
  出力: screening/rescreen_bodyshape/bodyshape_phase4_discussion.xlsx(上書き。入力は読むだけ)

実行:
  python -X utf8 scripts/make_bodyshape_phase4_discussion.py
"""

from __future__ import annotations

import csv
import glob
import warnings
from collections import Counter
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

warnings.filterwarnings("ignore")
csv.field_size_limit(10 ** 9)

ROOT = Path(__file__).resolve().parent.parent
RB = ROOT / "screening" / "rescreen_bodyshape"
P4 = ROOT / "screening" / "phase4"
OUT = RB / "bodyshape_phase4_discussion.xlsx"

# body_shape_trace.csv の「Phase4 対象」(語の一致で拾った 14 件)に載らない記録:
#   保留(体形の扱い)の Ra5a5d6c99・Rbf6ceaeaf・Ra25fcb8cd、
#   body_shape_scope_analysis.md §2 の「Phase 4 に残っている 14 件」の表にあって trace に無い R0340e93be・Rd7aadd900・Rf838e7bc8
EXTRA_P4 = ["Ra5a5d6c99", "Rbf6ceaeaf", "Ra25fcb8cd", "R0340e93be", "Rd7aadd900", "Rf838e7bc8"]

# D: 体形ではないが、Phase 4 の採択を確定するのに残っている未決(暫定判定の 149 件の中)
D_STATE = {
    "R1738ef812": "協議では Include。「arXiv 要確認」のメモが残っている(査読版があるか。S 基準: 原著論文か)。",
    "Rbe2e9ecd2": "全文未取得・未配布。fulltext/identification_notes.md では「論文ではない(会議録の序文)。全文取得は不要」。"
                  "Exclude(S: 原著論文でない)にするかを確認。",
}
# AR/MR の扱い待ちの保留(C の中の 2 件)
ARMR = {"R36d0a0077", "R52ad50380"}
# E: Phase 3a のキーワード除外から戻すか(Phase 3 の協議案件)。Phase 4 の 149 件の外
E_ID = "6X75UZKY"
E_STATE = ("Phase 3a で `mixed reality` / `mr` により除外(ルールどおり。スケール操作に関わるのは `mixed reality` / `mr` 除外 19 件中この 1 件)。"
           "著者は戻したい意向(PROGRESS_LOG 2026-10-17〜19)。AR/MR の扱いの決定とセット。戻す場合は Phase 4 の全文評価が要る。")

# 再判定で要協議になった記録の論点(各評価者のメモからの要約)
ISSUE = {
    "Rb95bd4ffb": "著者 Unsure: 食品のポーションサイズ(環境内オブジェクトのサイズ操作)を I とみなすか。WATANABE は Exclude。",
    "Rc00ad1392": "Kataoka Unsure: 実験 1 は身体サイズに関係しうるが HMD 使用が不明。実験 2 は参加者属性が不適合。著者は他者の体型判断(錯視)で Exclude。",
    "Rc41cf0d9e": "Kataoka Unsure: 筋肉質アバターが身体寸法をどれだけ変えているか次第、HMD 使用が不明。著者の除外理由は空欄。",
    "Rd70fe1d6d": "Kataoka Unsure: HMD 使用が不明。著者は他者アバターの体型(自己の寸法は変わらない)で Exclude。",
    "Rea00bfc8d": "著者 Unsure: 自分の身体寸法を測ってアバターを作るツールの評価。自己身体の寸法を反映する操作か。WATANABE は Exclude。",
    "Rea2b5d9b3": "WATANABE Unsure(メモなし)。著者は ED 女性のみ(P 不適合)・体形の操作なしで Exclude。",
}

NAVY = "1F3864"
HEAD = PatternFill("solid", fgColor=NAVY)
INPUT = PatternFill("solid", fgColor="FFF2CC")
GRP = {"A": "E2EFDA", "B": "FCE4D6", "C": "DDEBF7", "D": "EDEDED", "E": "FFF2CC"}
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

REASONS = [
    "P: 対象者が不適合", "I: HMD-VR でない", "I: スケール操作/多感覚刺激が無い",
    "O: スケール知覚の測定が無い", "S: ユーザー実験が無い", "S: 原著論文でない",
    "スコープ外(主題が無関係)", "重複(同一研究の別報告)", "その他",
]


def rows_of(path: Path, sheet: str = "判定"):
    ws = load_workbook(path)[sheet]
    it = ws.iter_rows(values_only=True)
    head = list(next(it))
    return head, [dict(zip(head, r)) for r in it if r[0]]


def col(head: list, prefix: str) -> str:
    for h in head:
        if h and str(h).startswith(prefix):
            return h
    raise KeyError(prefix)


def clean(x) -> str:
    return "" if x is None else str(x).strip()


# ---------------------------------------------------------------- 再判定の読み込み
def load_rescreen():
    h, a = rows_of(RB / "rescreen_sheet_author.xlsx")
    d1, r1, m1, ti, ab, ve, yr = (col(h, p) for p in ("判定", "除外理由", "メモ", "タイトル", "要旨", "掲載先", "年"))
    # 要旨の列は 2 つ(「要旨」と「要旨の出所」)あるので、完全一致で取る
    ab = "要旨"
    stage2 = {}
    for f in [RB / "result" / "rescreen_stage2_sheet_kataoka.xlsx",
              *sorted((RB / "result").glob("rescreen_stage2_sheet_watanabe*.xlsx"))]:
        hh, rr = rows_of(f)
        who = "Kataoka" if "kataoka" in f.name else "WATANABE"
        j, rs, mm = col(hh, "判定"), col(hh, "除外理由"), col(hh, "メモ")
        for r in rr:
            stage2[r["ID"]] = {"who": who, "d": clean(r[j]), "r": clean(r[rs]), "m": clean(r[mm])}
    targets = {r["record_id"]: r for r in csv.DictReader(open(RB / "targets.csv", encoding="utf-8-sig"))}
    recs = []
    for r in a:
        i = r["ID"]
        s2 = stage2.get(i)
        d = clean(r[d1])
        if d == "Include":
            kind = "A"
        elif s2 is None:
            raise SystemExit(f"第 2 段の記入が無い: {i}")
        elif d == "Exclude" and s2["d"] == "Exclude":
            kind = "X"
        else:
            kind = "B"
        recs.append({
            "id": i, "kind": kind, "year": r[yr], "title": clean(r[ti]), "venue": clean(r[ve]),
            "abstract": clean(r.get(ab)), "a": (d, clean(r[r1]), clean(r[m1])), "s2": s2,
            "prev": targets[i]["p3b_previous"], "assigned": targets[i]["second_reviewer"],
        })
    return recs


# ---------------------------------------------------------------- Phase 4 の読み込み
def load_phase4():
    trace = list(csv.DictReader(open(ROOT / "outputs" / "body_shape_trace.csv", encoding="utf-8-sig")))
    ids = [r["rid"] for r in trace if r["stage"].startswith("Phase4")] + EXTRA_P4 + list(D_STATE)
    ids = list(dict.fromkeys(ids))
    prov = {r["record_id"]: r for r in csv.DictReader(open(P4 / "provisional_decisions_20261121.csv", encoding="utf-8-sig"))}
    meta = {}
    for r in csv.DictReader(open(ROOT / "screening" / "stage1" / "sheet_author.csv", encoding="utf-8-sig")):
        meta[r["record_id"]] = r
    who_file = {
        "著者": next(iter(glob.glob(str(P4 / "result" / "phase4_sheet_author*.xlsx")))),
        "Kataoka": next(iter(glob.glob(str(P4 / "result" / "phase4_sheet_kataoka*.xlsx")))),
        "WATANABE": next(iter(glob.glob(str(P4 / "result" / "phase4_sheet_watanabe*.xlsx")))),
    }
    ev = {w: {} for w in who_file}
    for w, f in who_file.items():
        h, rr = rows_of(Path(f))
        keys = [col(h, p) for p in ("P ", "I-1", "I-2", "C ", "O ", "S ")]
        ev_k, memo_k = col(h, "根拠"), col(h, "メモ")
        for r in rr:
            vals = [clean(r[k]) for k in keys]
            d = "Exclude" if "N" in vals else ("Unsure" if "?" in vals else ("Include" if all(v == "Y" for v in vals) else ""))
            ev[w][r["ID"]] = {
                "crit": "P={} I-1={} I-2={} C={} O={} S={}".format(*[v or "-" for v in vals]),
                "d": d, "evid": clean(r[ev_k]), "memo": clean(r[memo_k]),
            }
    out = []
    for i in ids:
        m = meta.get(i, {})
        p = prov.get(i)
        title = clean(m.get("title")) or (p["title"] if p else "")
        out.append({"id": i, "title": title, "year": m.get("year", ""), "venue": clean(m.get("venue")),
                    "abstract": clean(m.get("abstract")), "prov": p, "ev": {w: ev[w].get(i) for w in ev}})
    return out


def load_e():
    for x in csv.DictReader(open(ROOT / "data" / "pipeline" / "step3_kw_excluded.csv", encoding="utf-8-sig")):
        if x["Key"] == E_ID:
            return {"id": E_ID, "year": x["Publication Year"], "title": clean(x["Title"]), "venue": clean(x["Publication Title"]),
                    "abstract": clean(x["Abstract Note"])}
    raise SystemExit("6X75UZKY が step3_kw_excluded.csv に無い")


# ---------------------------------------------------------------- 書式
def header(ws, row, labels, widths):
    for c, (t, w) in enumerate(zip(labels, widths), 1):
        cell = ws.cell(row, c, t)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = BORDER
        ws.column_dimensions[cell.column_letter].width = w
    ws.freeze_panes = ws.cell(row + 1, 4)


def put(ws, row, vals, fill=None, input_cols=()):
    for c, v in enumerate(vals, 1):
        cell = ws.cell(row, c, v)
        cell.alignment = WRAP
        cell.border = BORDER
        if fill:
            cell.fill = PatternFill("solid", fgColor=fill)
        if c in input_cols:
            cell.fill = INPUT


def fmt_a(d):
    dec, reason, memo = d
    return " / ".join(x for x in (dec, reason, memo) if x)


def fmt_s2(s):
    return "" if not s else f"{s['who']}: " + " / ".join(x for x in (s["d"], s["r"], s["m"]) if x)


def fmt_p4(e):
    if not e:
        return "(担当外)"
    return "\n".join(x for x in (f"{e['d']}  [{e['crit']}]", e["memo"], e["evid"][:300]) if x)


def main():
    recs = load_rescreen()
    p4 = load_phase4()
    cnt = Counter(r["kind"] for r in recs)
    a_reason = Counter(r["a"][1] or "(空欄)" for r in recs if r["kind"] == "X")
    s_reason = Counter((r["s2"]["r"] or "(空欄)") for r in recs if r["kind"] == "X")
    same_reason = sum(1 for r in recs if r["kind"] == "X" and r["a"][1] == r["s2"]["r"])

    wb = Workbook()
    # ---- 要約
    ws = wb.active
    ws.title = "要約"
    ws.column_dimensions["A"].width = 46
    ws.column_dimensions["B"].width = 10
    ws.column_dimensions["C"].width = 70
    lines = [
        ("体形の Phase 3b 再判定の結果と、Phase 4 協議の対象", None, None),
        (f"作成: scripts/make_bodyshape_phase4_discussion.py(入力のシートは読むだけ)", None, None),
        (None, None, None),
        ("■ 再判定の流れ(Rev.33、liberal accelerated)", "件数", "備考"),
        ("対象(Phase 3b で Exclude、体形の語を含む)", len(recs), "著者が全件を判定"),
        ("  著者 Include → Phase 4 へ(1 人で通す)", cnt["A"], "第 2 評価者は見ない"),
        ("  著者 Exclude / Unsure → 第 2 評価者が確認", cnt["X"] + cnt["B"], "Kataoka 23 / WATANABE 34"),
        ("    両者 Exclude → 除外が確定", cnt["X"], f"除外理由まで一致したのは {same_reason} 件(理由は集計のみ。結果には影響しない)"),
        ("    どちらかが Unsure → 要協議", cnt["B"], "Phase 4 へ戻るか協議で決める"),
        ("Phase 4 に戻りうる件数", cnt["A"] + cnt["B"], f"確定 {cnt['A']} + 協議しだいで最大 {cnt['B']}"),
        (None, None, None),
        ("■ 除外が確定した 51 件の除外理由", "著者", "第 2 評価者"),
    ]
    for r_i, (a_, b_, c_) in enumerate(lines, 1):
        ws.cell(r_i, 1, a_)
        ws.cell(r_i, 2, b_)
        ws.cell(r_i, 3, c_)
    ws["A1"].font = Font(bold=True, size=14)
    for r_i in (4, 12):
        for c in (1, 2, 3):
            ws.cell(r_i, c).font = Font(bold=True)
    row = 13
    for reason in REASONS + ["(空欄)"]:
        if a_reason.get(reason) or s_reason.get(reason):
            ws.cell(row, 1, reason)
            ws.cell(row, 2, a_reason.get(reason, 0))
            ws.cell(row, 3, s_reason.get(reason, 0))
            ws.cell(row, 3).alignment = Alignment(horizontal="left")
            row += 1
    row += 1
    ws.cell(row, 1, "■ Phase 4 協議の対象(シート「Phase4協議」)").font = Font(bold=True)
    row += 1
    for lab, n in (("A 再判定で Include(Phase 4 の全文評価へ)", cnt["A"]),
                   ("B 再判定で要協議(Unsure を含む)", cnt["B"]),
                   ("C Phase 4 に元からある体形の記録", len(p4))):
        ws.cell(row, 1, lab)
        ws.cell(row, 2, n)
        row += 1
    row += 1
    for t in ("注意:",
              "・第 2 評価者が Include にした記録は 0 件。第 2 段の Unsure 4 件のうち 3 件(Kataoka)は「HMD の使用が要旨から分からない」。",
              "・著者の除外理由が空欄の Exclude が 1 件(Rc41cf0d9e)ある。",
              "・校正セットを設けていないため、体形の規則での判定の一致(κ)はここでは出していない(Phase 4 の κ で確かめる)。"):
        ws.cell(row, 1, t)
        row += 1

    # ---- 再判定の結果
    ws2 = wb.create_sheet("再判定の結果")
    labels = ["ID", "年", "タイトル", "結果", "第2評価者", "著者:判定・理由・メモ", "第2評価者:判定・理由・メモ", "前回(Phase 3b)", "掲載先"]
    header(ws2, 1, labels, [13, 6, 60, 22, 11, 55, 55, 45, 30])
    kind_label = {"A": "Include → Phase 4 へ", "B": "要協議", "X": "両者 Exclude → 除外"}
    order = {"A": 0, "B": 1, "X": 2}
    for n, r in enumerate(sorted(recs, key=lambda r: (order[r["kind"]], r["id"])), 2):
        put(ws2, n, [r["id"], r["year"], r["title"], kind_label[r["kind"]], r["assigned"] if r["kind"] != "A" else "",
                     fmt_a(r["a"]), fmt_s2(r["s2"]), r["prev"], r["venue"]],
            fill={"A": GRP["A"], "B": GRP["B"]}.get(r["kind"]))
    ws2.auto_filter.ref = ws2.dimensions

    # ---- Phase 4 協議
    ws3 = wb.create_sheet("Phase4協議")
    labels = ["区分", "ID", "年", "タイトル", "現在の状態 / 論点", "著者", "Kataoka", "WATANABE", "要旨",
              "協議の結果 ★", "除外理由 ★", "協議メモ ★", "最終(自動)"]
    header(ws3, 1, labels, [7, 13, 6, 52, 50, 48, 48, 48, 70, 14, 28, 36, 13])
    n = 2
    in149_dec = Counter()

    def final_formula(kind, prov_dec):
        if kind == "A":
            return f'=IF(J{n}<>"",J{n},"全文評価へ")'
        if prov_dec in ("Include", "Exclude"):
            return f'=IF(J{n}<>"",J{n},"{prov_dec}")'
        return f'=IF(J{n}<>"",J{n},"")'

    for kind in ("A", "B"):
        for r in sorted([r for r in recs if r["kind"] == kind], key=lambda r: r["id"]):
            if kind == "A":
                state = "著者 Include(Phase 4 の全文評価へ進む)。前回: " + r["prev"]
            else:
                state = ISSUE.get(r["id"], "") + "\n前回: " + r["prev"]
            cells = {"著者": fmt_a(r["a"]), "Kataoka": "", "WATANABE": ""}
            if r["s2"]:
                cells[r["s2"]["who"]] = fmt_s2(r["s2"]).split(": ", 1)[1]
            for w in ("Kataoka", "WATANABE"):
                if not cells[w]:
                    cells[w] = "(担当外)" if kind == "B" else "(見ていない)"
            put(ws3, n, [kind, r["id"], r["year"], r["title"], state, cells["著者"], cells["Kataoka"], cells["WATANABE"],
                         r["abstract"], None, None, None, final_formula(kind, "")], fill=GRP[kind], input_cols=(10, 11, 12))
            n += 1
    e = load_e()
    put(ws3, n, ["E", e["id"], e["year"], e["title"], E_STATE, "", "", "", e["abstract"], None, None, None,
                 final_formula("E", "")], fill=GRP["E"], input_cols=(10, 11, 12))
    n += 1
    for grp in ("C", "D"):
        for r in sorted([r for r in p4 if (r["id"] in D_STATE) == (grp == "D")], key=lambda r: r["id"]):
            p = r["prov"]
            head = "【AR/MR の扱い待ち】" if r["id"] in ARMR else ""
            state = (head + (D_STATE[r["id"]] + "\n" if r["id"] in D_STATE else "") +
                     (f"{p['status']} / 暫定判定: {p['decision'] or '(空)'} {p['reason']}\n{p['note'][:300]}" if p else "(暫定判定に無い)"))
            dec = p["decision"] if p else ""
            in149_dec[dec] += 1
            put(ws3, n, [grp, r["id"], r["year"], r["title"], state, fmt_p4(r["ev"]["著者"]), fmt_p4(r["ev"]["Kataoka"]),
                         fmt_p4(r["ev"]["WATANABE"]), r["abstract"], None, None, None, final_formula(grp, dec)],
                fill=GRP[grp], input_cols=(10, 11, 12))
            n += 1
    last = n - 1
    dv1 = DataValidation(type="list", formula1='"Include,Exclude,保留,全文評価へ"', allow_blank=True)
    dv2 = DataValidation(type="list", formula1='"' + ",".join(REASONS) + '"', allow_blank=True)
    ws3.add_data_validation(dv1)
    ws3.add_data_validation(dv2)
    dv1.add(f"J2:J{last}")
    dv2.add(f"K2:K{last}")
    ws3.auto_filter.ref = f"A1:M{last}"
    for rr in range(2, last + 1):
        ws3.row_dimensions[rr].height = 150
    ws3.cell(last + 2, 1, "区分: A=再判定で Include / B=再判定で要協議 / E=Phase 3a の除外から戻すか / "
                          "C=Phase 4 に元からある体形の記録 / D=体形以外の Phase 4 の未決。")
    ws3.cell(last + 3, 1, "協議の結果: Include / Exclude / 保留(決まらない)/ 全文評価へ(A・B・E だけ。Phase 4 の全文評価に回す)。"
                          "空欄のままなら最終(自動)は暫定判定(A は「全文評価へ」)。")

    # ---- 採択集計
    ws4 = wb.create_sheet("採択集計")
    ws4.column_dimensions["A"].width = 58
    ws4.column_dimensions["B"].width = 12
    ws4.column_dimensions["C"].width = 64
    base_inc_out = 53 - in149_dec["Include"]
    base_exc_out = 86 - in149_dec["Exclude"]
    A_ = f"Phase4協議!$A$2:$A${last}"
    M_ = f"Phase4協議!$M$2:$M${last}"

    def cnt_f(kinds, val):
        return "=" + "+".join(f'COUNTIFS({A_},"{k}",{M_},"{val}")' for k in kinds)

    def undecided(kinds):
        return "=" + "+".join(f'COUNTIFS({A_},"{k}",{M_},"{v}")' for k in kinds for v in ("", "保留"))

    ws4["A1"] = "Phase 4 採択の集計(「Phase4協議」の最終(自動)から自動計算)"
    ws4["A1"].font = Font(bold=True, size=14)
    rows = [
        ("■ Phase 4 の対象 149 件", None, None),
        ("このシートの外で暫定確定済み: Include", base_inc_out, f"暫定確定 Include 53 − このシートの C・D にある {in149_dec['Include']}"),
        ("このシートの外で暫定確定済み: Exclude", base_exc_out, f"暫定確定 Exclude 86 − このシートの C・D にある {in149_dec['Exclude']}"),
        ("C・D の最終: Include", cnt_f("CD", "Include"), None),
        ("C・D の最終: Exclude", cnt_f("CD", "Exclude"), None),
        ("C・D の未決(保留・空欄)", undecided("CD"), "0 になれば 149 件がすべて決まる"),
        ("採択(Include)", "=B3+B5", None),
        ("除外(Exclude)", "=B4+B6", None),
        ("確認: 合計(149 になる)", "=B8+B9+B7", "暫定確定 139 の外の 保留 9・未配布 1 を含めて 149"),
        (None, None, None),
        ("■ 全文評価がまだ要る記録(A・B・E。149 件の外)", None, None),
        ("全文評価へ", cnt_f("ABE", "全文評価へ"), "2 名が全文を読んで 6 基準で判定する(ここでは採択できない)"),
        ("Exclude", cnt_f("ABE", "Exclude"), None),
        ("未決(保留・空欄)", undecided("ABE"), None),
        (None, None, None),
        ("注意", None, None),
        ("・A・B・E は Phase 4 の対象 149 件の外。全文評価に回すと決めた記録は、全文の判定が済むまで採択が確定しない。", None, None),
        ("・C の「暫定確定」の記録も、Rev.33 に照らして見直す対象として載せている(空欄のままなら暫定のまま)。", None, None),
    ]
    for r_i, (a_, b_, c_) in enumerate(rows, 2):
        ws4.cell(r_i, 1, a_)
        ws4.cell(r_i, 2, b_)
        ws4.cell(r_i, 3, c_)
        if a_ and a_.startswith(("■", "注意")):
            ws4.cell(r_i, 1).font = Font(bold=True)

    wb.save(OUT)
    print(f"保存: {OUT}")
    print("再判定:", dict(cnt), "| Phase 4 体形:", len(p4), "| 理由一致:", same_reason)


if __name__ == "__main__":
    main()
