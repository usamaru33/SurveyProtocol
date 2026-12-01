# screening/rescreen_bodyshape/ — 体形の論文だけで Phase 3b をやり直す

**Phase 3b(Title/Abstract)の再判定。** `rule.md` Rev.33(2026-11-21)で、体形の変化(太る・痩せる)を I のスケール操作に含めた。
Phase 3b で Exclude にした記録のうち、題名か要旨に体形の語を含む **61 件**を、Rev.33 の規則で要旨から判定し直す。

## 手続き(Phase 3b と同じ 2 段、liberal accelerated)

| 段 | 内容 | 件数 |
|---|---|---|
| 第 1 段 | 著者が全件を判定 | 著者 61 |
| 第 2 段 | 著者が Exclude / Unsure にした記録を、第 2 評価者が確認(`--stage2`、著者の記入後) | 著者の判定しだい(割当は `targets.csv` の `second_reviewer`: Kataoka 27 / WATANABE 34 件のうち該当分) |

- Include は 1 人で通す(Phase 4 へ)。2 人とも Exclude で除外。Unsure は第 2 評価者へ回し、決着しなければ協議。
- 第 2 評価者の振り分けは Phase 3b と同じ `second_reviewer_of`(`md5("2nd:"+key)`)。
- **校正セット(κ)は設けない**(2026-11-24、著者の判断。記入前)。理由: 再判定は除外した記録を Phase 4 に戻す方向にしか働かない。誤って戻した記録は Phase 4 の全文評価(2 名が独立に判定し κ を報告)で落ち、戻し損ねは除外に 2 名の Exclude を要する方式で抑える。体形の規則での判定の一致は Phase 4 の κ で確かめる。PRISMA 2020 が報告を求めるのは評価者の人数と独立性で、κ は必須ではない。方法の節では Phase 3b との違いとしてこの点を書き、限界の節で「体形の規則での判定の一致は Phase 4 の κ でしか確かめていない」と書く。
- 経緯: 2026-11-21 に 2 名が全件を読む方式から Phase 3b と同じ 2 段に変更、2026-11-24 に校正セットを外した。どちらも記入前。

## ファイル

| ファイル | 内容 | 追跡 |
|---|---|---|
| `targets.csv` | 対象 61 件の割当(`second_reviewer`)と前回の判定(協議リスト内 17 件は最終判定と両評価者の理由、外 44 件は stage 2 の判定・理由)。**評価者には配らない** | する |
| `rescreen_sheet_author.xlsx` | 第 1 段: 著者(61 件) | しない(独立性) |
| `rescreen_stage2_sheet_<id>.xlsx` | 第 2 段(著者の記入後に `--stage2` で生成)。著者の判定は入れない | しない |
| `result/` | 回収した第 2 段のシート(Kataoka 23 件、WATANABE 34 件。2026-12-01 に確認) | しない(独立性) |
| `bodyshape_phase4_discussion.xlsx` | 結果の集計と Phase 4 協議用のシート(下の節)。`scripts/make_bodyshape_phase4_discussion.py` で作る(入力は読むだけ。何度作り直してもよいが、★ の記入欄に書いた後は上書きしない) | しない(全評価者の判定を並べるため) |

- 生成: `python -X utf8 scripts/make_bodyshape_rescreen.py`(第 1 段)/ `--stage2`(第 2 段)。既存の xlsx は上書きしない。`--force` でも記入済みのセルがあれば止まる。
- 書式は Phase 3b の `make_screening_xlsx.py` をそのまま使う(判定・除外理由のプルダウン、条件付き書式、記入列以外のロック)。前回の判定はシートに入れない。
- 対象の選び方: `scripts/trace_body_shape.py` の語のリスト `SHAPE`(事前に固定)に当たり、Phase 3b で落ちたもの。語が偶然一致しただけの論文も含む。
- 規則: `rule.md` Rev.33。シートの「はじめに」にその文言を載せた。

## 結果(2026-12-01 回収)

著者 61 件、第 2 段は Kataoka 23 件・WATANABE 34 件(著者が Exclude / Unsure にした 57 件すべて。割当どおり、空欄なし)。

| 区分 | 件数 | 行き先 |
|---|---|---|
| 著者 Include | 4 | Phase 4 の全文評価へ(1 人で通す) |
| 著者 Exclude / Unsure → 第 2 評価者も Exclude | 51 | 除外が確定 |
| 著者 Exclude / Unsure → どちらかが Unsure | 6 | 協議(Phase 4 に戻りうる最大 6) |
| 計 | 61 | Phase 4 に戻りうるのは 4〜10 件 |

- **Phase 4 へ**: `R0877910b9`(full body illusion、前回は O で除外)・`R70f315a56`(身体満足度の測定)・`R9b217661f`(過体重アバターの歩行)・`Rd218a66ce`(摂食バイアス)。前回は `R0877910b9`・`R9b217661f` が Phase 3b の協議で最終 Exclude、`R70f315a56`・`Rd218a66ce` は協議リスト外(著者と第 2 評価者がともに Exclude)。
- **要協議 6 件**: `Rb95bd4ffb`(食品ポーションサイズ)・`Rc00ad1392`(群衆の体型判断)・`Rc41cf0d9e`(筋肉質アバター)・`Rd70fe1d6d`(他者アバターへのハグ)・`Rea00bfc8d`(Virtual Caliper)・`Rea2b5d9b3`(ED 女性のシルエット尺度)。第 2 評価者の Unsure 4 件のうち Kataoka の 3 件(`Rc00ad1392`・`Rc41cf0d9e`・`Rd70fe1d6d`)は「HMD を使っているか要旨から分からない」、WATANABE の 1 件(`Rea2b5d9b3`)はメモなし。
- **除外 51 件の理由**: 著者は I(スケール操作なし)14・S(実験なし)10・S(原著でない)9・スコープ外 9・P 5・I(HMD でない)4。第 2 評価者は I(スケール操作なし)21・I(HMD でない)18・P 6・S(原著でない)4 ほか。理由まで一致したのは 20 件(除外の確定には理由の一致は要らない)。多くは体形の語が偶然一致しただけの論文(栄養・運動・臨床)。
- 第 2 評価者が Include にした記録は 0 件。著者の除外理由が空欄の Exclude が 1 件(`Rc41cf0d9e`。要協議)。
- 校正セットを設けていないので、この段の一致(κ)は出していない(上の「手続き」参照)。

### Phase 4 協議用の Excel

`bodyshape_phase4_discussion.xlsx`(2026-12-01 に Phase 3 の協議案件と Phase 4 の未決を足して拡張)。シート「要約」「再判定の結果」(61 件)「Phase4協議」「採択集計」。「Phase4協議」は次の区分で、右の ★ 3 列(協議の結果・除外理由・協議メモ)が記入欄、最終(自動)列が結果を反映する。

- A: 再判定で Include の 4 件(空欄なら「全文評価へ」)
- B: 再判定で要協議の 6 件(論点を要約して付けた)
- E: `6X75UZKY`(Superman vs Giant)。Phase 3a で `mixed reality` / `mr` により除外されたものを戻すか
- C: Phase 4 に元からある体形の 20 件(`body_shape_trace.csv` の「Phase4 対象」14 件 + 保留の 3 件 + 分析メモ §2 の表にある 3 件)。各評価者の 6 基準と暫定判定を並べた。`R52ad50380` は体形ではなく視点の高さ(語の一致で入った)。`R36d0a0077`・`R52ad50380` は AR/MR の扱い待ち
- D: 体形以外の Phase 4 の未決 2 件(`R1738ef812` の arXiv 確認、`Rbe2e9ecd2` の会議録序文)

「採択集計」は最終(自動)から Include / Exclude / 未決を数える。C・D の未決が 0 になれば、Phase 4 の対象 149 件の採択が決まる(暫定確定 Include 53 / Exclude 86 のうち C・D に載せた分は差し引いて数える)。A・B・E で「全文評価へ」とした記録は、全文の判定が済むまで採択が確定しない。
