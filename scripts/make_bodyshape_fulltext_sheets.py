#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_bodyshape_fulltext_sheets.py — 体形の追加分(Phase 3b 再判定 → Phase 4 へ)の全文評価シートを作る
=====================================================================================

【何を】 `make_fulltext_sheets.py`(Phase 4 本体の判定シート)と同じ書式・同じ割当規則で、
  体形の再判定から Phase 4 の全文評価に回す記録だけのシートを作る。本体のシートと割当表には触らない。

【対象】 協議用 Excel(Drive `判定/体形の話/bodyshape_phase4_discussion.xlsx`)の「再判定の結果」で
  - 結果が「Include → Phase 4 へ」の記録(A)
  - 結果が「要協議」で、協議の記入(J 列)が in の記録(B)
  - 「Phase4協議」で区分 C・【保留: 体形の扱い】の記録(Phase 4 本体で判定済み。Rev.33 の規則で判定し直す)
  を読む(Excel は読むだけ)。

【割当】 再判定から来た記録は本体と同じ `assign()`(record_id 昇順に 3 ペアへ順に、抽出担当はペア内で交互)。
  保留の記録は、全文を読んだ本体のペア・抽出担当のまま(`screening/phase4/assignment.csv`)。
【PDF】 `--pdf-dir/<record_id>.pdf` があれば `<who>/pdf/<論文名>.pdf` にコピーしてリンクする。
  無い記録も行には載せ、PDF 欄に「未取得(追って配布)」と書く(本体と違い、未取得でも割当表どおり載せる)。

実行:
  python -X utf8 scripts/make_bodyshape_fulltext_sheets.py --discussion <xlsx> --pdf-dir <dir> [--out <dir>] [--force]
"""
from __future__ import annotations

import argparse
import csv
import shutil
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parent
sys.path.insert(0, str(_HERE))

import openpyxl  # noqa: E402
from openpyxl import Workbook  # noqa: E402

import make_fulltext_sheets as M  # noqa: E402
from make_screening_sheets import REVIEWERS  # noqa: E402

M.INTRO[0] = ("Phase 4  全文評価  判定シート(体形の追加分)", "title")
M.INTRO.insert(5, ("体形の Phase 3b 再判定(Rev.33)で Phase 4 へ進んだ記録です。基準・記入方法は Phase 4 本体のシートと同じです。", "lead"))
M.INTRO.insert(6, ("Phase 4 本体で判定済みの体形の論文(保留していたもの)も含みます。体形の規則(Rev.33)に照らして判定し直してください。", "lead"))
M.INTRO.insert(7, ("体形の規則(I-2): 自己身体の寸法(長さ・幅・周径)のどれかが変わる操作は Y(太る・痩せる・腹部だけ大きくなる も Y)。他人のアバターの体形を見るだけ・寸法が変わらない外見の変更・操作なしで質問紙だけ は N。", "lead"))
M.INTRO.insert(8, ("「全文 PDF」が「未取得(追って配布)」の行は、PDF が届いてから判定してください。", "lead"))
M.INTRO.insert(9, ("", ""))


def load_hold(xlsx: Path) -> list[str]:
    """「Phase4協議」で区分 C かつ体形の扱いで保留の記録。"""
    ws = openpyxl.load_workbook(xlsx, data_only=True)["Phase4協議"]
    return [r[1] for r in ws.iter_rows(min_row=2, values_only=True)
            if r[0] == "C" and "保留: 体形の扱い" in str(r[4] or "")]


def load_targets(xlsx: Path) -> list[str]:
    ws = openpyxl.load_workbook(xlsx, data_only=True)["再判定の結果"]
    hdr = [c for c in next(ws.iter_rows(max_row=1, values_only=True))]
    i_id, i_res = hdr.index("ID"), hdr.index("結果")
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        res, j = str(r[i_res] or ""), str(r[9] or "").strip().lower()
        if res.startswith("Include") or (res == "要協議" and j == "in"):
            out.append(r[i_id])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--discussion", type=Path, required=True)
    ap.add_argument("--targets", type=Path, default=ROOT / "screening" / "rescreen_bodyshape" / "targets.csv")
    ap.add_argument("--pdf-dir", type=Path, required=True)
    ap.add_argument("--phase4-pdf-dir", type=Path, default=ROOT / "fulltext" / "pdf")
    ap.add_argument("--phase4-assignment", type=Path, default=ROOT / "screening" / "phase4" / "assignment.csv")
    ap.add_argument("--out", type=Path, default=ROOT / "screening" / "phase4_bodyshape")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    ids = load_targets(a.discussion)
    meta = {r["record_id"]: r for r in M.read_csv(a.targets)}
    missing = [i for i in ids if i not in meta]
    if missing:
        sys.exit(f"[ERROR] targets.csv に無い: {missing}")
    plan = M.assign(ids)
    src = {rid: a.pdf_dir for rid in ids}

    hold = load_hold(a.discussion)
    p4 = {r["record_id"]: r for r in M.read_csv(a.phase4_assignment)}
    by_doi, by_title = M.load_meta(ROOT / "data" / "merged" / "ResearchVR4.csv")
    by_rid = M.load_screening_meta(ROOT / "screening")
    for rid in hold:
        r = p4[rid]
        plan[rid] = {k: r[k] for k in ("pair", "reviewer_a", "reviewer_b", "extractor")}
        venue, year = (by_doi.get(r["doi"].lower()) or by_title.get(M.norm_title(r["title"]))
                       or by_rid.get(rid) or ("", ""))
        meta[rid] = {"title": r["title"], "doi": r["doi"], "venue": venue, "year": year}
        src[rid] = a.phase4_pdf_dir
    ids = ids + hold

    info, used = {}, set()
    for rid in sorted(ids):
        m = meta[rid]
        has_pdf = (src[rid] / f"{rid}.pdf").exists()
        info[rid] = {"record_id": rid, "title": m["title"], "doi": m["doi"], "venue": m["venue"],
                     "year": m["year"], "has_pdf": has_pdf,
                     "pdf": M.pdf_filename(m["title"], rid, used) if has_pdf else ""}

    a.out.mkdir(parents=True, exist_ok=True)
    with (a.out / "assignment.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["record_id", "pair", "reviewer_a", "reviewer_b", "extractor", "distributed", "doi", "title"])
        for rid in sorted(ids):
            p = plan[rid]
            w.writerow([rid, p["pair"], p["reviewer_a"], p["reviewer_b"], p["extractor"],
                        "Y" if info[rid]["has_pdf"] else "N", info[rid]["doi"], info[rid]["title"]])
    print(f"[INFO] 保留から {len(hold)} 件: {hold}")
    print(f"[INFO] 対象 {len(ids)} 件  PDF あり {sum(v['has_pdf'] for v in info.values())} 件")

    for who in REVIEWERS:
        mine = [rid for rid in sorted(ids) if who in (plan[rid]["reviewer_a"], plan[rid]["reviewer_b"])]
        rows = []
        for rid in mine:
            p = plan[rid]
            partner = p["reviewer_b"] if p["reviewer_a"] == who else p["reviewer_a"]
            rows.append({**info[rid], "extractor": "Y" if p["extractor"] == who else "N",
                         "partner": REVIEWERS[partner]})
        d = a.out / who
        d.mkdir(parents=True, exist_ok=True)
        dst = d / f"phase4_bodyshape_sheet_{who}.xlsx"
        if dst.exists() and not a.force:
            print(f"[SKIP] {dst} は既にある")
            continue
        wb = Workbook()
        intro = wb.active
        intro.title = "はじめに"
        M.build_intro(intro, REVIEWERS[who], len(rows), sum(r["extractor"] == "Y" for r in rows))
        ws = wb.create_sheet("判定")
        refs = M.build_list_sheet(wb)
        M.build_sheet(ws, rows, refs)
        pcol = M.COL_INDEX["pdf"]
        for i, r in enumerate(rows, start=2):
            if not r["has_pdf"]:
                ws.cell(row=i, column=pcol).value = "未取得(追って配布)"
        wb.active = 1
        wb.save(dst)
        pdir = d / "pdf"
        pdir.mkdir(exist_ok=True)
        for r in rows:
            if r["has_pdf"]:
                shutil.copyfile(src[r["record_id"]] / f"{r['record_id']}.pdf", pdir / r["pdf"])
        print(f"[INFO] {dst}  {len(rows)} 行  抽出担当 {sum(r['extractor'] == 'Y' for r in rows)} 件"
              f"  PDF {sum(r['has_pdf'] for r in rows)} 件")


if __name__ == "__main__":
    main()
