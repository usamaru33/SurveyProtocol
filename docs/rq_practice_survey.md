# サーベイ論文の RQ はどう立てられているか(12/10 MTG の宿題 3)

2026-12-10 作成。目的: 「そもそもサーベイ論文に RQ は要るのか」「RQ は割合を出すものでよいのか」を、
指針と実例から判断する材料をそろえる。参考になる論文は Slack に送って議論する。

## 1. 指針は何と言っているか

| 典拠 | RQ について | 本サーベイへの含意 |
|---|---|---|
| PRISMA 2020 item 4 "Objectives" | 「レビューが扱う目的**または**問いを明示する」。PICO などの枠組みで書くことを勧める。統合で使う群(介入・アウトカム・対象者)を目的と結び付ける | RQ という形式は必須ではない。目的の明示と、結果の群分けとの対応が必須 |
| Kitchenham & Charters 2007(SE の SLR 指針) | 計画段階で RQ を立てることが最重要の活動。検索式・抽出項目は RQ から導く | SLR として出すなら RQ はあるのが標準。抽出列は RQ から逆算して決める |
| Petersen et al. 2008/2015(系統的マッピングの指針) | マッピングの RQ は広く、**研究の動向(年ごとの件数)と掲載媒体を示すのが典型的な目的**。結果はバブルプロットなどで示す | 「割合を出す RQ」はマッピング研究の型としては正統。メタデータの RQ(RQ4 案)も同じ型 |

要点: **割合や分布で答える RQ はマッピング研究の典型的な型で、SLR の「効果を問う RQ」とは種類が違う。**
本サーベイは効果量を統合しない(メタ分析をしない)ので、性格はマッピングに近い。
どちらを名乗るかで、RQ の書き方が決まる。

## 2. 実例(VR・HCI のレビュー)

| 論文 | RQ | RQ の答え方 | メタデータの扱い |
|---|---|---|---|
| Wei et al., Social VR の SLR(CSCW 2025、94 本) | 3 本(VR の機能と役割 / 正負の効果 / 評価の仕方:評価次元・実験環境・**参加者の特徴**) | 分類(タキソノミー)と記述が中心 | 年・媒体・貢献の種別は §4.1 で **RQ に結び付けずに** 報告。参加者数は RQ3 の中 |
| Li et al., Personalized Interaction in VR の SR(arXiv 2025、132 本) | 3 本(技術 / UX 評価 / 実装の課題) | 分類の表、記述、課題の列挙 | RQ にしていない |
| Radiance Fields in XR のサーベイ(arXiv 2508.04326、365 本)※原稿の散文の比較基準にしている Mori らの論文 | 3 本(どう構想されたか / 何が実装されたか / 残る課題) | テーマ分析、文献の深掘り、課題 | — |
| MacArthur et al., VR 研究は性別とサイバー酔いをどう扱うか(CHI 2021、71 本) | **RQ のラベルなし。** 「性別を報告したか」「どう集めたか」「酔いを測ったか」の 3 問 | 件数と割合 | 問いそのものが報告の実態(メタデータ寄り)。**RQ4 案に最も近い型** |
| Zhou et al., Collaborative Embodiment in VR の手法サーベイ(arXiv 2025、137 本) | 冒頭 4 頁に RQ のラベルなし(全文は未確認) | 手法の分類 | 参加者数の範囲・中央値を報告 |
| Stefanidi et al., Literature Reviews in HCI: A Review of Reviews(CHI 2023、189 本) | HCI のレビューを貢献の種別(実証・人工物・方法論・理論・意見)で分類 | — | 本文 PDF の取得が 403 で、RQ の有無の比率は未確認。**手元で読み直す** |

観察:
- VR・HCI の最近の SR は **RQ を 3 本前後立てるのが多数派**。ただし「どの割合か」を問う RQ は少なく、
  多くは「何が / どう」を問い、答えは分類表と記述で、件数は根拠として添える。
- メタデータ(年・媒体・人数)は、**RQ にせずに「研究の概観」節で出す**例(Wei)と、
  **問いそのものにする**例(MacArthur)の両方がある。
- RQ を置かないレビューもある(MacArthur、Zhou は冒頭にラベルなし)。

## 3. 議論したいこと(Slack 用)

1. **SLR とマッピング、どちらを名乗るか。** 効果量を統合しないならマッピングの性格が強く、
   割合で答える RQ は正統。SLR を名乗るなら「何が / どう」の問いにし、割合は根拠として添える。
2. **RQ4(メタデータ)を RQ にするか、「研究の概観」節にするか。** Wei 型(RQ にしない)なら RQ は 3 本のまま、
   MacArthur 型なら RQ4 にする。RQ4 にする場合は「研究の概観を示す」だけでなく、
   人数・HMD・対象者の偏りという**報告の実態**を問うと、RQ として立つ。
3. **RQ の長さ。** 実例の RQ は 1 文・20 語前後。12/01 のスライドの表の粒度と合う。

## 4. Slack に送る候補(優先順)

1. Petersen et al. 2015, "Guidelines for conducting systematic mapping studies in software engineering: An update"(IST)— 割合で答える RQ の根拠
2. MacArthur et al. CHI 2021 — メタデータ型の問い
3. Wei et al. CSCW 2025(arXiv 2410.11869)— RQ 3 本 + 概観節の構成
4. Stefanidi et al. CHI 2023 — HCI のレビューの種別(本文を読んでから)
5. PRISMA 2020 item 4 の解説 — RQ でなく目的でもよいことの根拠

## 出典
- PRISMA 2020 item 4: https://resources.equator-network.org/reporting-guidelines/prisma/items/objectives.html
- Petersen et al. 2008: https://www.cse.chalmers.se/~feldt/publications/petersen_ease08_sysmap_studies_in_se.pdf
- Kitchenham 2007(Keele): https://keele-repository.worktribe.com/OutputFile/453199
- Wei et al.: https://arxiv.org/html/2410.11869v1
- Li et al.: https://arxiv.org/html/2510.13123v1
- MacArthur et al.: https://uwspace.uwaterloo.ca/bitstream/handle/10012/17228/Cybersickness_CHI2021_Author_Version.pdf
- Zhou et al.: https://arxiv.org/pdf/2507.18877
- Stefanidi et al.: https://research.chalmers.se/publication/536032
- Radiance Fields in XR(arXiv 2508.04326): ローカル `SelfScaleSurvey/2508.04326v2 (1).pdf`
