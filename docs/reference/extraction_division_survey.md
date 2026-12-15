# レビュー論文で、抽出を誰がどう分担しているか(調査メモ)

> 作成: 2026-12-15。`ai_use_in_reviews_survey.md`(AI の使い方)の続き。こちらは **人の分担**(誰が抽出し、誰が確かめるか)を調べた。
> **状態: 暫定。** 方法の節を原文で読めたのは、ガイドライン 4 つと論文 5 本だけ(下の §4)。ACM DL・IEEE Xplore・ResearchGate は自動取得を 403 で拒否した。

## 1. ガイドライン(原文で確認済み)

| 出典 | 推奨 | 原文 |
|---|---|---|
| Cochrane Handbook v6.5, §5.5.2 | 全論文を 2 人以上で抽出する。少なくとも解釈の要る情報は 2 人が独立に | "it is recommended that more than one person extract data from every report to minimize errors"; "As a minimum, information that involves subjective interpretation … should be extracted independently by at least two people" |
| Cochrane MECIR C45 / C46 | 研究の特徴(C45)は 2 人が独立に: **強く望ましい**。結果のデータ(C46)は 2 人が独立に: **必須** | "Dual data extraction may be less important for study characteristics than it is for outcome data, so it is not a mandatory standard for the former." |
| Nussbaumer-Streit et al. 2023(迅速レビュー、BMJ EBM、Table 1) | 1 人が抽出し、**2 人目が正しさと漏れを確かめる**。確認せずに 1 人だけで抽出するのは勧めない。確認の割合(抜き取り)は書いていない | "Have one person extract the data, with a second person verifying the data for accuracy and completeness."; "single-data extraction … without verification by a second person is discouraged"; "tools that automatically extract reliable data do not exist" |
| Kitchenham & Charters 2007(SE の SLR)§6.4.3 | 可能なら 2 人以上が独立に。分担するなら **一部(無作為抽出)を全員で抽出して一致を確かめる**。1 人なら指導者が無作為の一部を抽出して照合する、または自分で 2 回目を抽出する | "Whenever feasible, data extraction should be performed independently by two or more researchers."; "some papers should be reviewed by all researchers (e.g. a random sample of primary studies), so that inter-researcher consistency can be assessed." 例として「抽出者と確認者」の分担(Kitchenham et al.)も挙げる(§6.4.6 も同旨) |

Cochrane が根拠に挙げる実証: Buscemi et al. 2006(1 人抽出は 2 人独立より誤りが多い)、Jones et al. 2005(34 本中 20 本のレビューに抽出の誤り)。Nussbaumer-Streit は、2 人独立は「抽出+確認」より時間がかかり、結果は有意に変わらないと引く(Buscemi 2006)。数値は原典で未確認。

## 2. HCI のレビューの実態(原文で確認済み)

**Stefanidi et al., *Literature Reviews in HCI: A Review of Reviews*, CHI 2023**(SIGCHI 会議と TOCHI のレビュー 189 本を分析)
- 評価者間の一致(IRR)を報告したのは **189 本中 23 本(13%)**。直近 3 年でも 16%。報告したものの多くは、抽出ではなく**採否の判定**の一致。
- PRISMA などのフロー図を使ったのは 43 本(23%)。直近 3 年では約 40%。
- 著者ら自身のやり方: **4 人が同じ 10% を全員でコーディングして基準を作り、残りは分担して 1 人ずつ**。迷ったら全員で協議。IRR は計算せず、「合意に基づく方法」をとった。これが HCI の質的研究の多数派のやり方だと書いている。
- 「より厳密な方法とそうでない方法のどちらを選ぶかは貢献の種類による。誤った選択はない」とも書いている。

## 3. VR・身体所有感のレビュー(原文で確認済み)

| 論文 | 掲載先 | 抽出の分担 | 一致の確認 |
|---|---|---|---|
| Mottelson, Muresan, Hornbæk, *A Systematic Review and Meta-analysis of the Effectiveness of Body Ownership Illusions in VR* | **ACM TOCHI 2023**(111 本) | **3 人が重複なしで分担**。"Due to the triviality of the task, three individuals collectively sourced data without overlap." 抽出項目は参加者数・性別・HMD・身体の範囲・視点・鏡・操作など(本サーベイの事実の列とほぼ同じ) | なし |
| Deng et al., *How Avatar User Visual Incongruities Impact the Sense of Embodiment in VR* | ACM VRST 2025(43 研究) | 書いていない。採否は「複数の著者が独立に」 | なし("no formal evaluation tool was applied" と限界に書く) |
| *Systematic Literature Review of Using VR as a Social Platform in HCI Community*(arXiv 2410.11869) | CSCW 2025(ページの表記。未確認) | 全文判定は 2 人で半分ずつ。コーディングは **2 人が同じ 10 本を独立にコーディングして基準を作り、残りは各自** | κ なし。週 1 の協議で合意 |
| Wei et al., *Towards Enhanced Learning through Presence*(arXiv 2504.13845) | 未確認(arXiv) | 第 1 著者が 10 本で項目を試作 → 全員で改訂 → **第 1・第 2 著者が全論文を独立に抽出** | κ なし。食い違いは協議 |

### 森さんのサーベイ(原文で確認済み、2026-12-15 追記)

**Li, Masuda, Schmidt, Mori, *Radiance Fields in XR: A Survey*, IEEE TVCG 31(11), 2025**(`SelfScaleSurvey/2508.04326v2 (1).pdf` §3)

| 段階 | やり方 |
|---|---|
| 1 次の絞り込み(1,305 → 459 本) | Python のスクリプトで、本文(参考文献を除く)に XR のキーワードがあるかを機械的に判定 |
| XR を扱っているかの判定(459 本) | 著者が手で判定。境界の論文は "separately discussed by all the authors altogether" |
| 分類の軸を作る(365 本) | "each author was assigned a set of papers for full-text screening"。1 本に 2〜3 個のキーワードを付け、議論でテーマにまとめ、最後は著者 1 人が 9 テーマに整理 |
| 分類する:XR に触れているだけの 299 本 | "each paper was allocated to one of the co-authors for tagging"(1 人で)。迷うものは全員の会議で投票 |
| 分類する:XR を実際に扱った 66 本(本論の中心) | "two authors independently tagged each paper to ensure coherence and accuracy"。食い違いは全員で議論して合意 |

- κ などの一致度は報告していない。
- 方法の節に AI は出てこない。謝辞に、原稿の英語の言い換えに GPT-4o と Copilot を使ったとあるだけ。
- 付録の表(GPU・評価方法など)の抽出を誰がどう行ったかは書いていない。
- **周辺の大量の論文は 1 人、本論の中心は 2 人が独立に**、という 2 段構え。上の表の型でいうと、中心の 66 本の分類は ①、周辺は ④(迷うものだけ協議)。

## 4. まとめ

| 型 | 中身 | 見つかった例 |
|---|---|---|
| ① 2 人が全件を独立に | 医療の標準(Cochrane)。SE でも「可能なら」 | Wei et al.(arXiv) |
| ② 1 人が抽出、1 人が全件を確認 | 迅速レビューの標準(Nussbaumer-Streit 2023) | Kitchenham et al.(SE) |
| ③ 分担して 1 人ずつ、一部を全員で | Kitchenham の「時間が足りないとき」。HCI で多い | Stefanidi CHI'23(10%)、VR social(10 本) |
| ④ 分担して 1 人ずつ、確認なし | ガイドラインは勧めない | **Mottelson TOCHI'23**(身体所有感のメタ分析) |

- HCI・VR のトップ会議・論文誌では ③ か ④ が普通。IRR を報告するレビューは 13% しかない。
- 医療・SE のガイドラインは ① か ②。少なくとも「誰かが確かめる」ことを求める。
- **AI の値を人が確かめる形**は、② の「1 人目」を AI に置き換えたものと説明できる。ただし Nussbaumer-Streit 2023 は「信頼できる自動抽出のツールはない」と書いている(2023 年時点)。

## 5. 本サーベイ(Rev.35)との比較

| 列 | 本サーベイ | 当てはまる型 |
|---|---|---|
| 事実の列(人数・HMD・倍率など) | AI が 3 回書く → 食い違いは全件、一致は 10% を抽出担当が確認 | ② の変形(1 人目が AI、確認は一部) |
| 分類の材料の 8 項目 | 抽出担当 1 人が書く。操作対象が食い違えば協議 | ④(一部を全員で、がない) |

- 事実の列は、Mottelson TOCHI'23(同じ分野・同じ項目を 3 人で重複なし、確認なし)より厳しい。森さんの TVCG'25 は事実の抽出の手順自体を書いていない。
- 8 項目を森さんの水準に合わせるなら、**本論の中心(Include の 53 本)の 8 項目をペアの 2 人が独立に書き、食い違いを協議する**形になる。量は、森さんが 2 人で独立に分類した 66 本と同程度。
- 8 項目は ④ で、HCI の多数派の ③ にも届いていない。Kitchenham §6.4.3 に沿うなら、**一部(例えば 10%)を全員(またはペアの 2 人)で抽出して一致を確かめる**のが最小の追加。軸 1〜3 の分類の材料になる列なので、査読で突かれるならここ。

## 6. 確かめていないこと

- ACM CSUR / IEEE TVCG / IEEE VR のレビューの方法の節(DL が 403。ログイン済みのブラウザなら読める)。HCI 全体の傾向は Stefanidi CHI'23 で代える。
- Buscemi 2006・Jones 2005 の数値(Cochrane の記述からの孫引き)。

## 出典

- Cochrane Handbook v6.5, Chapter 5: https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-05
- Cochrane MECIR C43–C51: https://www.cochrane.org/authors/handbooks-and-manuals/mecir-manual/standards-conduct-new-cochrane-intervention-reviews-c1-c75/performing-review-c24-c75/collecting-data-included-studies-c43-c51
- Nussbaumer-Streit et al. 2023, BMJ EBM 28(6):418–423: https://pmc.ncbi.nlm.nih.gov/articles/PMC10715469/
- Kitchenham & Charters 2007, EBSE-2007-01 v2.3: https://legacyfileshare.elsevier.com/promis_misc/525444systematicreviewsguide.pdf
- Stefanidi et al. CHI 2023 (DOI 10.1145/3544548.3581332): https://research.chalmers.se/publication/536032/file/536032_Fulltext.pdf
- Mottelson et al. TOCHI 2023 (DOI 10.1145/3590767): https://researcher.itu.dk/ws/files/98268520/3590767.pdf
- Deng et al. VRST 2025 (DOI 10.1145/3756884.3766029): https://cris.tuni.fi/ws/portalfiles/portal/164840942/How_Avatar_User_Visual_Incongruities_Impact_the_Sense_of_Embodiment_in_Virtual_Reality.pdf
- VR as a Social Platform: https://arxiv.org/html/2410.11869v1
- Wei et al.: https://arxiv.org/html/2504.13845v1
- Li, Masuda, Schmidt, Mori, TVCG 2025: arXiv 2508.04326(リポジトリ内 `SelfScaleSurvey/2508.04326v2 (1).pdf`)
