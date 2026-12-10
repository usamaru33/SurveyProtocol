# 抽出列の型と選択肢(案)— 12/10 MTG の宿題 4

2026-12-10 作成。**案であり未承認。** 承認後にプロトコルの Rev として記録する。

## 前提
- 指摘: 抽出が文章で出ていて「何が何だか分からない」。人数は数字、文章が要る列も選択式にして、データとして扱える形にする。最終目標はグラフとテーブル。
- 3 人の判定シート(`screening/phase4/result/`)の抽出 17 列は **3 人とも記入 0 件**(12/10 確認)。形式を変えても書き直しは出ない。
- 判定シートは凍結中なので触らない。**抽出は別のシート(抽出シート)を新しく作る。** 判定と抽出を分ける。
- AI の役割は Rev.31 のまま: 列ごとに原文の引用と頁を出すだけ。人はその引用を見て**選択肢を選ぶ・数字を入れる**。引用は根拠として抽出シートの横に並べる。
- 対象は Include が確定した論文(暫定 53 件 + 体形 14 + AR/MR 2)。
- 単位は**実験**(1 行 = 1 実験)。論文に実験が複数あれば行を分け、`exp_no` を振る(未決 ★3 の提案どおり)。

## 書き方の共通ルール
- 選択肢の外の値は書かない。当てはまる選択肢がないときは「その他」を選び、`*_other` 列に短く書く。
- 論文に書かれていない → `NR`(Not reported)。当てはまらない → `NA`。空欄は未記入。
- 複数選択の列は、選択肢ごとに 0/1 の列に展開する(集計が楽で、シートではチェックボックスになる)。

## 列の定義

### A. 書誌(抽出しない。書誌データから自動で付ける)
| 列 | 型 | 値 | 使い道 |
|---|---|---|---|
| year | 整数 | 発行年 | 年ごとの件数(RQ4) |
| venue | 文字列 | 正規化済みの媒体名(`venue_aliases.csv`) | 媒体の内訳 |
| venue_type | 単一選択 | 会議 / 論文誌 | 〃 |
| field | 単一選択 | HCI・CS / 心理・神経科学 / その他 | HCI と心理の比較(10/27 の宿題)。媒体 → 分野の対応表を作って自動で付ける |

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
| hmd | 単一選択 | HTC Vive / Vive Pro(Pro 2 含む) / Oculus Rift DK1・DK2 / Rift CV1 / Rift S / Quest・Quest 2・Quest 3 / Valve Index / nVisor SX111 / その他 / NR | device |
| hmd_other | 文字列 | 「その他」のときの機種名 | device |

選択肢は v0.8 の引用(53 件)に出てきた機種から作った。足りなければ「その他」が多いものを後で選択肢に昇格させる。

### D. 操作(何をどう変えたか)
| 列 | 型 | 値 | 旧列 |
|---|---|---|---|
| target_self_whole | 0/1 | 自己アバターの全身 | scale_target |
| target_self_part | 0/1 | 自己アバターの部位(手・腕・脚・腹部など) | scale_target |
| target_self_part_which | 複数選択 | 手 / 腕 / 脚 / 胴・腹部 / その他 | scale_target |
| target_viewpoint | 0/1 | 視点だけ(眼高・IPD) | scale_target |
| target_world | 0/1 | 環境・物体 | scale_target |
| target_other_avatar | 0/1 | 他者のアバター | scale_target |
| body_shape | 0/1 | 体形の変化(太る・痩せる)を含む | scale_target |
| direction | 単一選択 | 拡大 / 縮小 / 両方 / NR | scale_direction |
| factor_min / factor_max | 数値 | 倍率(基準 = 1.0)。% や cm で書かれていれば倍率に直す | scale_factor |
| factor_levels | 整数 | 倍率の水準の数(基準を含む) | scale_factor |
| factor_raw | 文字列 | 論文の書き方のまま(例「20cm / 40cm 延長」) | scale_factor |

倍率に直せない(基準が書かれていない)ときは `factor_min/max = NR` にして `factor_raw` だけ書く。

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
| dv_questionnaire | 0/1 | 質問紙(所有感・存在感など主観) | outcome_measures |
| dv_size_estimate | 0/1 | サイズ・距離の推定値 | outcome_measures |
| dv_behavior | 0/1 | 行動指標(時間・精度・軌跡) | outcome_measures |
| dv_physio | 0/1 | 生理指標(EDA・心拍など) | outcome_measures |
| dv_drift | 0/1 | 固有感覚ドリフト | outcome_measures |
| dv_threshold | 0/1 | 心理物理の閾値(JND・PSE) | outcome_measures |

### G. その他
| 列 | 型 | 値 | 旧列 |
|---|---|---|---|
| social | 単一選択 | 他者のアバターあり / なし | social_context |
| indiv_diff | 複数選択 | 身長 / 性別 / 年齢 / BMI・体形 / その他 / なし | individual_diff |
| null_effect | 単一選択 | 効果なしの条件あり / なし / NR | null_effect |
| main_finding | 文字列(1 文) | 唯一の自由記述として残す。表の脚注・本文用 | main_finding |
| attribution_quote | 原文引用 + 頁 | 軸 3 の分類の根拠として残す(値は分類で付ける) | attribution_quote |

削る候補: `non_visual_detail`(E の 0/1 で足りる)。`individual_diff`・`social_context` は RQ に直接つながらないが、選択式なら 1 件 数秒なので残す。

## グラフとテーブル(最終形)
| 図表 | 使う列 | RQ |
|---|---|---|
| 年ごとの件数(分野で色分け) | year, field | RQ4 |
| 研究の概要表(1 行 1 実験) | year, n_total, hmd, target_*, factor_min/max, nv_*, task_*, dv_* | 全体 |
| 視覚以外の手がかりの内訳 | nv_*, synchrony | RQ1 |
| 操作対象 × 評価対象のヒートマップ | target_*, 軸 2 | RQ2 |
| 帰属の報告の件数(倍率で並べる) | 軸 3, factor_min/max, direction | RQ3 |
| 倍率の分布(操作対象ごと) | factor_min/max, target_* | RQ3 の文脈 |
| 参加者数の分布、HMD の年推移、対象者の内訳 | n_total, hmd, year, age_group, sample_source | RQ4 |

## 決めてほしいこと
1. 1 行 = 1 実験でよいか(★3)
2. 選択肢の過不足(特に hmd・task・dv)
3. `field` を媒体から自動で付けてよいか
4. 抽出を誰がやるか(従来どおりペアの 1 名か)
