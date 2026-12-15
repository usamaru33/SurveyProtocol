# 抽出列の型と選択肢(案)— 12/10 MTG の宿題 4

2026-12-10 作成。12/10 に決めごと 5 点がすべて決まり、**Rev.35 として記録した**(`docs/log/protocol_changelog.md`)。
2026-12-10 改訂: 操作(D)を「実験 × 操作対象」の別シートに分けた。操作対象が複数ある実験は協議にかける。表記を揃えるため、選択肢は固定し、当てはまらないものは `保留` にする。

## 前提
- 指摘: 抽出が文章で出ていて「何が何だか分からない」。人数は数字、文章が要る列も選択式にして、データとして扱える形にする。最終目標はグラフとテーブル。
- 3 人の判定シート(`screening/phase4/result/`)の抽出 17 列は **3 人とも記入 0 件**(12/10 確認)。形式を変えても書き直しは出ない。
- 判定シートは凍結中なので触らない。**抽出は別のシート(抽出シート)を新しく作る。** 判定と抽出を分ける。
- AI の役割は Rev.31 のまま: 列ごとに原文の引用と頁を出すだけ。人はその引用を見て**選択肢を選ぶ・数字を入れる**。引用は根拠として抽出シートの横に並べる。
- 対象は Include が確定した論文(暫定 53 件 + 体形 14 + AR/MR 2)。
- 抽出シートは 2 枚に分ける。
  - **実験シート**: 1 行 = 1 実験。論文に実験が複数あれば行を分け、`exp_no` を振る(未決 ★3 の提案どおり)。B・C・E・F・G の列を書く。
  - **操作シート**: 1 行 = 1 実験 × 1 変えた量(眼高・IPD・手の大きさ・部屋の大きさなど、実験者が変えたパラメータ 1 つ)。D の列を書く。眼高と IPD を一緒に変えた条件でも 2 行にする(12/14 改訂。v0.9 の試しで、まとめるか分けるかが 3 回で割れたため)。`paper_id` + `exp_no` で実験シートとつなぐ。実験シートの列を操作の行ごとに繰り返さないので、参加者数などが二重に数えられない。

## 誰が値を入れるか(12/10 著者承認)
> **Rev.36(2026-12-15)で改訂:** 事実の列も人が書く。下の「事実の列は AI(3 回)+ 人の確認」と「事実の列の確かめ方」は取り下げ(記録として残す)。AI は引用と頁だけ。分野の `field_suggested` は作らず、媒体名を参照用に出す。
> **Rev.36 追記(2026-12-15): 列を絞った。** 使う列は、実験シートが field・n_total・hmd・nv_touch・nv_audio・nv_proprio・nv_vestibular・synchrony・dv_questionnaire・dv_size_estimate・dv_behavior・dv_other(生理・ドリフト・閾値・身体イメージをまとめる)・attribution_quote・memo、操作シートが target・body_shape・factor_min・factor_max・factor_raw・needs_discussion・resolved_note・memo。下の表のそれ以外の列(task_*、参加者の属性、social、indiv_diff、null_effect、main_finding、body_part、direction、factor_levels、nv_none)は使わない(記録として残す)。
> **Rev.37(2026-12-15):** 値は人が書く(1 論文 1 名)。抽出シートには、書く列の隣に AI の結果を参考として並べる: n_total・hmd・factor_min・factor_max・factor_raw は AI の値(3 回のうち 2 回以上で同じ値)と根拠の引用、それ以外の列は切り抜き(引用と頁)だけ。

方針(12/10 著者): 事実の値は AI に入れさせ、人は一部を見て確かめる。**分類(軸 1〜3)は AI にやらせない**(再現性のため)。

ただし抽出列の一部は分類の材料そのもの(値がそのまま軸の区分を決める)なので、AI に入れさせると分類を AI がやったのと同じになる。列を 2 つに分ける。

| 区分 | 列 | 値を入れるのは |
|---|---|---|
| 事実の列 | year・venue・venue_type(書誌から自動)、n_total・n_analyzed・n_female・age_mean・age_group・sample_source、hmd、direction・factor_min/max・factor_levels・factor_raw、social、indiv_diff、null_effect | **AI**(3 回)+ 人の確認 |
| 分類の材料の列 | target・body_part・body_shape(→ 軸 1 の Global / Local / Perspective、RQ2)、nv_*・synchrony(→ 軸 1 の Uni / Multimodal)、dv_*(→ 軸 2)、attribution_quote(→ 軸 3)、task_*(通過判断と行為による推定の区別など解釈が要るため) | **人**(AI は Rev.31 どおり引用と頁だけ) |
| 自由記述 | main_finding | 人(表の脚注用。AI の要約は使わない) |
| 分野 | field | 人。媒体から自動で付けた `field_suggested` を目安として横に出す(下記 A) |

人が入れる列は、Phase 4 の各論文のペアのうち 1 名が担当する(12/10 著者決定)。

事実の列の確かめ方:
1. AI を 3 回回し、値が食い違ったセルは全部人が見る。
2. 3 回とも一致したセルから無作為に 10% を抜いて人が見る。その誤り率を論文で報告する。
3. 一致したセルの誤り率が 5% を超えた列は、その列を全件人が見る(基準はデータを見る前に Rev に書く)。
4. 操作対象が 2 つ以上ある実験は協議(下記)。

## 書き方の共通ルール
- 選択肢の外の値は書かない。どれにも区分できないものは `保留`(下記)。
- 論文に書かれていない → `NR`(Not reported)。当てはまらない → `NA`。空欄は未記入。
- 選択肢が少なく増えない列(手がかり・課題・測定など)は、選択肢ごとに 0/1 の列に展開する(集計が楽で、シートではチェックボックスになる)。
- **操作対象が 2 つ以上ある実験**(操作シートで同じ実験の行の `target` が 2 種類以上)は、抽出者 1 人で確定させない。本文を読んで各行の `target` と倍率の対応を確かめたうえで `needs_discussion = 1` を付け、協議で確定する。眼高と IPD のように `target` が同じ(視点だけ)行が 2 行あるだけなら協議にしない。

## 選択肢の外のもの: `保留`
選択肢は固定し、抽出中に増やさない(12/10 著者決定)。どの選択肢にも区分できないものは `保留` を選ぶ。人も AI も同じ。
- 何が書かれていたかは、横に並べる AI の引用で分かるので、別に書き写さない。
- 集計では `保留` を「その他」としてまとめる。
- 抽出が終わったら `保留` のセルを一覧にして眺める。同じものが多ければ選択肢に足すかをそのとき決める(足すなら Rev として記録する)。
- 選択肢の一覧は `screening/phase4/extraction/options.csv`(列・値・定義)に置き、抽出シートのプルダウンはここから作る。

## 列の定義

### A. 書誌(抽出しない。書誌データから自動で付ける)
| 列 | 型 | 値 | 使い道 |
|---|---|---|---|
| year | 整数 | 発行年 | 年ごとの件数(RQ4) |
| venue | 文字列 | 正規化済みの媒体名(`venue_aliases.csv`) | 媒体の内訳 |
| venue_type | 単一選択 | 会議 / 論文誌 | 〃 |
| field_suggested | 単一選択(自動) | HCI・CS / 心理・神経科学 / その他 | 媒体 → 分野の対応表から自動で付ける。**目安であり集計には使わない** |
| field | 単一選択(人) | HCI・CS / 心理・神経科学 / その他 | HCI と心理の比較(10/27 の宿題)。担当者が `field_suggested` を見て決める。同じ媒体でも論文の中身で変えてよい |

### B. 参加者
| 列 | 型 | 値 | 旧列 |
|---|---|---|---|
| n_total | 整数 | 除外前の人数 | n_total |
| n_analyzed | 整数 | 分析に使った人数 | n_analyzed |
| n_female | 整数 / NR | | population |
| age_mean | 数値 / NR | 平均年齢 | population |
| age_group | 単一選択 | 成人 / 子ども / 高齢者 / 混在 / NR | population |
| sample_source | 単一選択 | 大学(学生・職員) / 一般 / 臨床群 / NR | population |

### C. 装置
| 列 | 型 | 値 | 旧列 |
|---|---|---|---|
| hmd | 単一選択 | HTC Vive / Vive Pro(Pro 2 含む) / Oculus Rift DK1・DK2 / Rift CV1 / Rift S / Quest・Quest 2・Quest 3 / Valve Index / nVisor SX111 / 保留 / NR | device |

初期値は v0.8 の引用(54 件 × 3 回)に出てきた機種から作った(12/10 集計: Vive 11・CV1 10・Vive Pro 9・Quest 8・nVisor 5・Index 4・DK1/DK2 4・Rift S 3 件)。1 件だけの機種(Varjo・Oculus Go・Sony HMZ-T2・Virtuality Visette Pro)は選択肢に入れず `保留` にする。

### D. 操作(何をどう変えたか)— 操作シート、1 行 = 1 実験 × 1 変えた量
| 列 | 型 | 値 | 旧列 |
|---|---|---|---|
| paper_id / exp_no | キー | 実験シートとつなぐ | — |
| op_no | 整数 | 同じ実験の中での変えた量の番号(1, 2, …) | — |
| scaled_quote | 原文引用 + 頁 | 何を変えたかを示す原文の句(AI が写す。区分は付けない) | — |
| target | 単一選択 | 自己アバターの全身 / 自己アバターの部位 / 視点だけ / 環境・物体 / 他者のアバター | scale_target |
| body_part | 単一選択 | `target` = 部位のときだけ。手 / 腕 / 脚 / 胴・腹部 / 保留。それ以外は `NA` | scale_target |
| body_shape | 0/1 | 体形の変化(太る・痩せる)か | scale_target |
| direction | 単一選択 | 拡大 / 縮小 / 両方 / NR | scale_direction |
| factor_min / factor_max | 数値 | この対象の倍率(基準 = 1.0)。% や cm で書かれていれば倍率に直す | scale_factor |
| factor_levels | 整数 | この対象の倍率の水準の数(基準を含む) | scale_factor |
| factor_raw | 文字列 | 論文の書き方のまま(例「20cm / 40cm 延長」) | scale_factor |
| needs_discussion | 0/1 | 同じ実験の行の `target` が 2 種類以上のとき 1。協議で確定したら 0 に戻し、`resolved_note` に結論を書く | — |

- 部位が 2 つ(手と腕など)なら行を 2 つにする。1 セルに複数の値を書かない。
- `視点だけ` は、体を変えずに眼高・IPD だけを変えた場合に限る。全身をスケールして眼高も変わる場合は `自己アバターの全身` の 1 行だけにする(Rev.26 の Global / Perspective の線引きと揃える)。
- 倍率に直せない(基準が書かれていない)ときは `factor_min/max = NR` にして `factor_raw` だけ書く。

### E. 視覚以外の手がかり
| 列 | 型 | 値 | 旧列 |
|---|---|---|---|
| nv_touch | 0/1 | 触覚(視覚と対応した接触・物体への接触) | non_visual / non_visual_detail |
| nv_audio | 0/1 | 聴覚(操作の一部として変わる音) | 〃 |
| nv_proprio | 0/1 | 固有感覚・運動(歩行、リーチなど自分の動き) | 〃 |
| nv_vestibular | 0/1 | 前庭 | 〃 |
| nv_none | 0/1 | 視覚のみ | 〃 |
| synchrony | 単一選択 | 同期のみ / 同期と非同期を比較 / 非同期のみ / なし・NR | action_contingent |

「全条件で同じ音が鳴るだけ」は数えない(10/27 の確認事項どおり)。

### F. 課題と測定
| 列 | 型 | 値 | 旧列 |
|---|---|---|---|
| task_estimate_verbal | 0/1 | サイズ・距離・身長の言語・数値報告 | task |
| task_estimate_action | 0/1 | 行為による推定(手で幅を示す、ブラインドウォーク、リーチ) | task |
| task_affordance | 0/1 | 通過・到達できるかの判断 | task |
| task_manipulation | 0/1 | 物体の把持・選択・操作 | task |
| task_locomotion | 0/1 | 移動・探索 | task |
| task_exposure | 0/1 | 身体所有感の誘導・観察だけ | task |
| task_matching | 0/1 | 調整・マッチング(比較物の大きさ・位置を動かして合わせる。method of adjustment) | task |
| task_comparison | 0/1 | 比較判断(2 肢強制選択など、2 つを比べて答える) | task |
| task_avatar_rating | 0/1 | アバターの評定・選択(体の違う複数のアバターから自分に近いものを選ぶ・評定する) | task |
| task_hold | 0/1 | 保留: 上のどれにも当たらない課題(形状の識別・空間記憶など、スケールと関係ない主課題を含む) | task |
| dv_questionnaire | 0/1 | 質問紙(所有感・存在感など主観) | outcome_measures |
| dv_size_estimate | 0/1 | サイズ・距離の推定値 | outcome_measures |
| dv_behavior | 0/1 | 行動指標(時間・精度・軌跡) | outcome_measures |
| dv_physio | 0/1 | 生理指標(EDA・心拍など) | outcome_measures |
| dv_drift | 0/1 | 固有感覚ドリフト | outcome_measures |
| dv_threshold | 0/1 | 心理物理の閾値(JND・PSE) | outcome_measures |
| dv_body_image | 0/1 | 身体イメージ・満足度(Figure Rating Scale、Body Image State Scale など) | outcome_measures |

選択肢は v0.8 の引用(54 件 × 3 回)をキーワードで数えて決めた(12/10)。課題: 言語・数値報告 25・行為による推定 11・把持・操作 8・通過・到達 5・誘導・観察 4・移動 3 件、追加した 3 つは各 1〜5 件。測定: 質問紙 40・行動指標 20・サイズ推定 約 19・閾値 3・生理 2・ドリフト 2 件。身体イメージはこの 54 件では 1 件だが、体形の追加分 14 件で主な測定になるので入れた。酔い(SSQ、7 件)はスケールの研究では統制のための測定がほとんどで RQ に効かないので入れない。

### G. その他
| 列 | 型 | 値 | 旧列 |
|---|---|---|---|
| social | 単一選択 | 他者のアバターあり / なし | social_context |
| indiv_diff | 複数選択(0/1 に展開) | 身長 / 性別 / 年齢 / BMI・体形 / 保留 / なし | individual_diff |
| null_effect | 単一選択 | 効果なしの条件あり / なし / NR | null_effect |
| main_finding | 文字列(1 文) | 唯一の自由記述として残す。表の脚注・本文用 | main_finding |
| attribution_quote | 原文引用 + 頁 | 軸 3 の分類の根拠として残す(値は分類で付ける) | attribution_quote |

削る候補: `non_visual_detail`(E の 0/1 で足りる)。`individual_diff`・`social_context` は RQ に直接つながらないが、選択式なら 1 件 数秒なので残す。

## グラフとテーブル(最終形)
| 図表 | 使う列 | RQ |
|---|---|---|
| 年ごとの件数(分野で色分け) | year, field | RQ4 |
| 研究の概要表(1 行 1 実験。操作は同じ実験の行をまとめて 1 セルに) | year, n_total, hmd, target, factor_min/max, nv_*, task_*, dv_* | 全体 |
| 視覚以外の手がかりの内訳 | nv_*, synchrony | RQ1 |
| 操作対象 × 評価対象のヒートマップ | target, 軸 2 | RQ2 |
| 帰属の報告の件数(倍率で並べる) | 軸 3, factor_min/max, direction | RQ3 |
| 倍率の分布(操作対象ごと) | 操作シートの factor_min/max × target | RQ3 の文脈 |
| 参加者数の分布、HMD の年推移、対象者の内訳 | n_total, hmd, year, age_group, sample_source | RQ4 |

## 決めてほしいこと
1. ~~1 行 = 1 実験でよいか(★3)~~ → 12/10 決定: 実験シート(1 行 = 1 実験)+ 操作シート(1 行 = 1 実験 × 1 操作対象)。操作対象が複数の実験は協議。12/14 改訂: 操作シートの 1 行は「1 実験 × 1 変えた量」に細かくした。協議にするのは `target` が 2 種類以上のとき。
2. ~~選択肢の過不足(特に hmd・task・dv)~~ → 12/10 決定: HMD は初期値 8 機種のまま、課題に 3 つ(調整・マッチング / 比較判断 / アバターの評定・選択)、測定に身体イメージ・満足度を追加。酔いは入れない。
3. ~~`field` を媒体から自動で付けてよいか~~ → 12/10 決定: 自動の値は目安(`field_suggested`)。採用する値(`field`)は人が決める。
4. ~~抽出を誰がやるか~~ → 12/10 決定: 人が入れる列はペアの 1 名。
5. ~~語彙表の運用~~ → 12/10 決定: 選択肢は固定。区分できないものは `保留` にし、選択肢を足す手続きは設けない。
