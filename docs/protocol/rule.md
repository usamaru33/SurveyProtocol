## 1. 概要

本研究では、VR・HCI分野における主要な文献データベースである ACM Digital Library および IEEE Xplore、学際的カバレッジと心理・認知科学分野の捕捉を担う Scopus の**計3データベース**から抽出された合計 **26,434件**（第1波13,901件 + 第2波12,533件、DB間重複を含む）の文献候補に対し、多段階のスクリーニング及び分類を実施し、その後結果から多角的な視点で考察を行う。

> **確定した各段の件数（Rev.14、2026-08-15 実行）:**
>
> ```
> 26,434 → 18,342（P1 重複削除）→ 6,317（P1.5 フィルタ層）→ 1,179（P2 Venue）→ 795（P3a キーワード）
> ```
>
> 795件が Phase 3b（人手二重スクリーニング）の対象（引用探索分257件を加えた判定対象は1,052件）。2026-10-15 時点で Phase 3b は stage 1・stage 2 とも判定を回収済みで、協議による最終判定を確定する段階。Phase 4 は全文 PDF の取得に着手（評価は未着手）。 <!-- [2026-10-15 12:13 更新] 旧: > 795件が Phase 3b（人手二重スクリーニング）の対象。Phase 3b・Phase 4 は未実施。 -->

## 2. 本調査の目的とRQ

### 2.1 調査の目的

本システマティック・レビューの主たる目的は、VR空間における自己スケール感覚（Self-scale perception）の形成に関わる諸要因を網羅的に体系化し、スケール操作がどの感覚の手がかりで行われ、何を対象に操作・評価され、その結果がどう帰属されてきたかを、定量的な事実として提示することである。（Rev.30 で改訂。旧文は「視覚情報の支配的影響」と「非視覚的情報の構造的欠落」を示す、であった。対象は HMD を用いた VR 研究で、すべて視覚を含むため、「視覚 vs 非視覚」の対比は目的に置かない。）

具体的には、既存の実証研究を「介入モダリティ」「評価対象（自己対環境）」「帰属の報告」の三軸で構造化し、軸ごとの件数と組み合わせを示す。この整理にもとづき、身体運動に随伴する聴覚・触覚フィードバック（接地音や足裏振動）が自己スケールの確定に果たしうる役割を、考察で理論的貢献として提示する（RQ ではなく、著者が導出する主張。Rev.25）。（Rev.32 で改訂。旧文の第 3 軸は「理論的枠組み」で、「視覚主導のスケーリング操作が抱える『尺度の曖昧性』を特定する」を含んでいた。第 3 軸は Rev.25 以降「帰属の報告」であり、「視覚偏重」の主張は Rev.30 で目的から外している。）

### 2.2 RQ

本調査では、VR空間設計における多感覚統合による新たな身体表象モデルを探求するため、以下の**3つ**のリサーチクエスチョン（RQ）を設定する。**RQ は分類の三軸と1対1に対応する**（RQ1=介入モダリティ、RQ2=評価対象、RQ3=帰属の報告）。初版（2026-05-19）で「仮決め」としていた RQ3・RQ4 の扱いは Rev.25 で確定した。

RQ は文献に対して「何が・どれだけ・どう研究されてきたか」を問う記述的な問いとし、分類の列と集計表で答えられる形にする（Rev.30）。英文は HCI のレビュー論文で使われる言い回し（What … have been investigated / How have … been … / What do studies report about …）に合わせた。

- **RQ1（軸 1）: HMD を用いた VR で、視覚によるスケール操作と並べて、どの感覚の手がかりが検討されてきたか。その研究の割合は。**
    - *What sensory cues have been investigated alongside visual scale manipulation in HMD-based VR, and in what proportion of studies?*
    - 対象はすべて視覚を含む。したがって「視覚 vs 非視覚」ではなく、「視覚のみ」か「視覚 + 多感覚」か、後者では何と組み合わされたか（聴覚・触覚・運動の同期）を数える。
    - HCI と心理の違い・収束は、問いには含めず、結果で年代と掲載媒体別に示す。
- **RQ2（軸 2 × 抽出列 `scale_target`）: スケールの操作対象（自己アバタ／環境）と、評価対象（自己／世界）は、これまでどう組み合わされてきたか。**
    - *How have the manipulated target (self-avatar or environment scale) and the evaluated referent (self or world) been paired in the literature?*
    - 操作対象×評価対象のクロス集計で答える。操作対象は抽出列 `scale_target` から、評価対象は軸 2 から得る。「対応しない組み合わせでは、報告された効果の解釈が難しくなる」は RQ ではなく、考察で述べる。
- **RQ3（軸 3）: 研究は、知覚されたスケール変化を、自己と世界のどちらに帰属すると報告してきたか。帰属を判定できる研究は何件か。**
    - *What do studies report about the attribution of the perceived scale change, to the self or to the world, and for how many studies can this be determined?*
    - 判定できる報告の件数を、第 3 軸（arbitration outcome）で数える。
    - 「どの倍率・文脈で『世界の縮小』と報告されるか」は、件数があるときだけ結果で記述する。件数が少なければ RQ としては立てない。

> **旧 RQ4 は RQ ではなく理論的貢献として扱う（Rev.25）。**
> 「多感覚統合モデルは、自己スケール感覚の確定においてどのように機能し得ると理論づけられるか？」は、
> 文献を調べれば答えが出る問いではなく、著者が導出して提示する主張である。最尤推定（MLE）モデルに
> 基づく考察（視覚情報の不確実性が高まる条件下で、行動随伴的な聴覚・触覚情報が「絶対的尺度」として
> 信頼性加重を高め、知覚を自己側へ定着させるという予測）は、RQ への回答ではなく本レビューの貢献として
> 原稿 §7 で提示する。RQ 一覧から外したのは主張を取り下げたためではない。

---

## 3. 調査手法 (Search and Analysis Methodology)

本研究では、VR空間における自己スケール感覚の形成要因を網羅的に特定し、そのトレンドと未開拓領域を解明するため、**PRISMA 2020声明 (Preferred Reporting Items for Systematic Reviews and Meta-Analyses)** に厳密に準拠したシステマティック・レビューを実施する。

### 3.1 データベースおよび検索戦略

情報の網羅性とHCI分野・心理・認知科学分野における権威性を担保するため、以下の主要学術データベースを対象とする。

- **ACM Digital Library** — HCI・VR研究の中核会場
- **IEEE Xplore** — HCI・VR研究の中核会場
- **Scopus** — 学際的カバレッジ。心理系文献の実質的な捕捉源

> **不使用としたDB（Rev.8 で確定、2026-07-22）:**
> - ~~**PubMed**~~ — 医学・治療目的の文献が中心で本サーベイのスコープ外。主題適合性が低く
>   選定基準を満たさない。初回検索は実施済み（781件、`raw/PubMed.csv` に経緯として保存）だが
>   **PRISMA の "records identified" には含めない**。
> - ~~**PsycInfo**~~ — アクセス制約により利用不可（Rev.5 で未実行が確定）。心理系文献の捕捉は
>   Scopus に依拠し、その妥当性は Known-Item Test で実証済み。残余リスクはスノーボーリングで緩和する。
>
> 正当化の全文は `docs/reference/methodology_decision_Rev7.md` §Rev.8追記（Threats to Validity へ転用可）。

検索クエリは、「没入環境」「身体表象」「知覚評価」の3つのコンセプトをAND条件で結合し、
**Title および Abstract（TA scope）**を対象に実行する。

> **scope の確定（Rev.10/Rev.11、2026-08-10〜11）:** 実効 scope は **TA（Title-Abstract）**で最終確定し、
> Keyword を含む TAK への格上げは行わない。TAK は Scopus 実測で +87%（2,533→4,727件）となり
> 人手2名/件の Phase 3b の工数をほぼ倍にする一方、Known-Item Test では TA と全体で
> recall が同値であり、**recall 上のコストが実測でゼロ**だったため（当時の in-scope 12件で
> いずれも 8/12 = 66.7%。gold を17件に拡充した Rev.14 以降の値は `protocol_changelog.md` を参照）。
>
> **ただし第1波は scope が異なる:** 第1波 Scopus は `TITLE-ABS-KEY`、第1波 IEEE は
> より広いフィールド指定（All Metadata 等と推定）で実行されていたことが実測で判明している
> （Rev.11）。この非均質性は Threats to Validity に明記する。

> **Unified Search Query（現行・Rev.6, 2026-07-17 著者確定。再検索は実施待ち）:**
`("Virtual Reality" OR "VR" OR "HMD" OR "head-mounted display" OR "head mounted display"
 OR "Virtual Environment*" OR "immersive virtual") AND
("Avatar" OR "Body" OR "Embodiment") AND
("Size" OR "Scale" OR "Height" OR "Distance")`

> **G1 拡張の理由（Rev.6、スコープは不変）:**
> - "head-mounted display": VRの装置的定義であり心理学系文献の慣用表現。同義語追加でありスコープ拡大ではない
> - ハイフン無し表記の併記: DB間のトークン正規化差異への対応
> - "Virtual Environment*": 再現率優先。非HMD系（CAVE等）の混入は Phase 3b の人手スクリーニングで除外可能
> - "immersive" 単独は不採用: "immersive learning" 等の非VR文献を大量に拾い precision を損なうため "immersive virtual" に限定

> **履歴:** 初回検索（2025-12〜2026-05 実行）で使われたのは G1 = ("Virtual Reality" OR "VR" OR "HMD")
> の旧版である（Rev.5 で記録訂正）。G1 の狭さによる既知文献の取りこぼし（例: Being Barbie）が
> Known-Item Test で確認されたため Rev.6 で拡張した。旧版と Rev.6 の差分ヒットは再検索の第2波
> として PRISMA に報告する。

### 3.2 文献選定プロセス (Screening Process)

> **プロトコル改訂 (2026-07-16):** 本サーベイでは包含/除外判定に LLM を一切使用しない。理由: (a) モデルバージョン依存で第三者再現が不可能、(b) プロンプト感度の報告方法が確立していない、(c) PRISMA/Kitchenham 系ガイドラインに標準手続きが存在しない。全ての自動判定は決定論的基準に限定し、意味的判断は人手ダブルスクリーニング（Cohen's κ 報告）で行う。旧版の「AI支援による要旨判定」（HCI/心理の分岐フロー）は本改訂で廃止した。変更履歴は `protocol_changelog.md` を参照。

> **プロトコル改訂 (2026-11-18, Rev.31):** Phase 4 の事実抽出(17 列)で、論文中の該当箇所を探して抜き出す作業に限り、LLM を使ってよい。LLM が返すのは原文の引用と頁だけで、値は書かない。値の記入、包含/除外の判定(PICOS 6 基準)、分類(軸 1〜3)は、引き続きすべて人が行う。
> 2026-07-16 の改訂で挙げた理由 (a)〜(c) との関係: LLM の出力は原文の引用だけなので、全文テキストとの文字列照合で、決定論的に検査できる。照合に通らない引用は捨てる。記録に残る値はすべて人が書くので、結果は LLM の判断に依存しない。LLM の出力そのもの(引用の選び方)は実行のたびに変わるため、再現性は「同じ出力が出ること」ではなく、「出力を全件保存して公開し、第三者が引用の実在を機械的に照合できること」で担保する。

> **プロトコル改訂 (2026-12-10, Rev.35):** 事実抽出の列のうち、**事実の列**(参加者数・年齢・性別・対象者、HMD、操作の方向と倍率、他者のアバターの有無、個人差、効果なしの条件)は、LLM に値まで書かせ、人が一部を確かめる。**分類の材料になる列**(操作対象・部位・体形、視覚以外の手がかり・同期、課題、測定、帰属の引用)、自由記述(main_finding)、分野、および包含/除外の判定と分類(軸 1〜3)は、引き続きすべて人が行う。分類の材料になる列は値がそのまま軸 1〜3 の区分を決めるので、LLM に書かせると分類を LLM が行ったのと同じになり、再現性が LLM に依存するため。手続きは §Phase 4 の Rev.35 の項。

> **プロトコル改訂 (2026-12-15, Rev.36):** Rev.35 の「事実の列は LLM が値を書く」を取り下げ、**抽出の列はすべて人が書く**。LLM は Rev.31 どおり、該当箇所の引用と頁だけを参考として出し、値はシートに載せない。理由: Include が 53 本で人手で抽出できる件数であり、HCI・VR の先行レビューも人手で抽出している(`docs/reference/extraction_division_survey.md`)。手続きは §Phase 4 の Rev.36 の項。
>
> **プロトコル改訂 (2026-12-15, Rev.37):** 抽出は Rev.36 どおり人が書く(1 論文 1 名)。そのうえで、AI の結果(事実の列は値と根拠の引用、分類の材料になる列は切り抜きだけ)を書く列の隣に参考として並べる。手続きは §Phase 4 の Rev.37 の項。

選定フローは全データベース共通の単一フローとする（旧版の HCI / 心理分野の分岐は AI 判定戦略の違いに由来したため、廃止に伴い統合）。

- **Phase 1: 重複削除（決定論的・実装済み）**
    - DOI 完全一致 → Zotero Key 完全一致 → 正規化タイトル完全一致の優先順位で検出し、先出レコードを正とする。
    - **フィールドのマージ（Rev.13）:** 重複を捨てる前に、残す側が欠いているフィールドを別コピーから補う。
      旧実装は先出コピーをそのまま採用していたため、「ACM（要旨なし）が Scopus（要旨あり）より先に並んでいる」
      というだけの理由で要旨を捨てていた（実測: 欠落7,375件中3,439件が別コピーに要旨を保持）。
      要旨は最長を採り、DOI/ISSN は空のときだけ埋める。**Venue 名はマージしない**
      （DB ごとに表記が違い「長い方が良い」わけではなく、実測で照合を壊したため）。
- **Phase 1.5: フィルタ層 — 正規化クエリの再適用（決定論的・実装済み、Rev.13）**
    - **なぜ必要か:** DB ごとに検索の当たり方が違う（第1波 Scopus は TITLE-ABS-KEY／第2波は TITLE-ABS、
      第1波 IEEE はより広いフィールド指定、ACM 第2波は Title 検索と Abstract 検索の和集合）。
      このまま統合すると「**どの DB で拾われたか**」によって適格性が変わってしまう。
      取得後に統合クエリの3概念群（G1∧G2∧G3）を Title+Abstract へ**一律に1回だけ**再適用して、この差を吸収する。
    - **配置:** 選定基準（Phase 2・3a）**より前**、重複削除**より後**。
      これは「取得の差を均す処理」であって「適格性で落とす処理」ではないため、PRISMA でも別の段として報告する。
      重複削除より後に置くのは、同じ論文の複数コピーで判定が割れるのを避けるため。
    - **フェイルセーフ（必須）:** 要旨が無いレコードは**判定不能であって不適格ではない**。
      `hold` として保留し、除外せず人手スクリーニングへ送る。タイトルのみで判定すると
      メタデータ品質による除外になり正当化できない。
    - **既知の限界（Rev.14）:** 3概念群すべてを必須とするため、**主題は適合するが語彙が
      1つ足りない文献を落とす**。gold set 17件のうち2件が該当（`virtual self-touch` は G1 の
      語彙に当たらない / `scaled-down users` は body・avatar を使っていない）。
      語彙を広げれば救えるが、G2 に `user` を入れるような拡張は概念群の定義を壊すため採らない
      （実測比較は `protocol_changelog.md` Rev.14）。これは**フィルタ層の欠陥ではなく
      検索クエリ自体の語彙的限界**であり、Threats to Validity で報告しスノーボーリングで回収する。
- **Phase 2: 学会ランクスクリーニング（決定論的・実装済み）**
    - **照合手順（Rev.6）:** ① 著者確認済み **Venue エイリアス表**（`data/reference/venue_aliases.csv`）を最優先で参照
      → ② CORE 正規化完全一致 → ③ SJR ISSN/完全一致 → ④ ファジー照合（最後の手段）。
      エイリアス表は誤照合（例: Presence誌→同名ワークショップ、TAP誌→SAPシンポジウムの
      正規化同名衝突）の防止が目的であり、**照合漏れによる除外とランク基準による除外を
      PRISMA 上で区別して記録**する（除外理由コード `via author-verified alias`）。
    - **【位置づけ（Rev.15 で明記）】この venue 制限は「検索スコープの定義」であって
      「適格性基準（PICOS）」ではない。** すなわち *どこを探したか* を定めるものであり、
      *何が資格を持つか* を定めるものではない。この区別により、引用探索（PRISMA 右カラム）で
      同定した文献には venue 制限を適用しない（`snowballing_protocol.md` §4.3/§4.3b）。
      **この非対称な運用に明確な前例は確認できていない**ため、PRISMA-S に逸脱として記載し、
      本文では最終的に採択された文献が2つの異なる品質レジームから来ることを明示する。
    - **カンファレンス:** 学会ランク（CORE Ranking）**A* または A** のみ採用
    - **ジャーナル:** 分野別ランク（SJR 2025）**Q1（上位25%）のみ採用**（2026-07-17 確定, Rev.4）。
      Q2以下の除外により主題関連誌の一部（IEEE Trans. on Haptics, Cognitive Processing,
      Multisensory Research 等、計826件/332誌）が対象外となることは認識のうえでの決定であり、
      その影響は Threats to Validity 節で報告する（証拠: `outputs/sjr_q2_excluded_venues.csv`、
      Known-Item での実例: Gulliver's virtual travels = Cognitive Processing Q2 脱落）。
- **Phase 3a: 決定論的キーワード除外（実装済み・`pipeline.py`）**
    - Title + Abstract に対する正規表現マッチング（大文字小文字区別なし・単語境界 `\b` 適用）。マッチした文献を除外する。全パターンと追加理由は下表の通り（適格性基準 PICOS との対応を明記）。

    | カテゴリ | 除外パターン | 追加理由（適格性基準との対応） |
    | --- | --- | --- |
    | Cat1 非没入・スコープ外 | `desktop display` `desktop monitor` `computer monitor` `flat-screen` `flat panel` `2d display` | 非没入型ディスプレイ研究の除外（I基準: HMDを用いたVR環境が介入の前提） |
    | Cat1 | `augmented reality` `ar` `mixed reality` `mr` | AR/MRでは実環境が視野に残り、完全な視覚的置換を前提とする自己スケール操作が成立しないため（I基準） |
    | Cat1 | `360[-]video` `spherical video` `panoramic video` `omnidirectional video` | 実写全天球映像の受動視聴は身体表象の操作を伴わないため（I基準） |
    | Cat1 | `smartphone` `mobile phone` `tablet` | モバイル画面提示＝非没入のため（I基準） |
    | Cat1 | `projection mapping` `projected display` `cave automatic virtual` `cave system` `cave display` | HMD以外の投影型提示（自己身体が実視野に残る）のため（I基準） |
    | Cat2 技術論文・非実証 | `rendering algorithm/engine/pipeline/technique/performance` `real-time rendering` `shader` `gpu` | 描画技術の提案・性能評価でありユーザー実験を伴わないため（S基準: 実証研究） |
    | Cat2 | `point cloud` `depth camera` `stereo reconstruction` | 3D再構成・センシング技術の提案のため（S基準） |
    | Cat2 | `motion-to-photon` `frame rate` `refresh rate` `tracking algorithm` `segmentation algorithm` `optimization algorithm` | 表示遅延・アルゴリズム性能の評価であり知覚実験でないため（S基準） |
    | Cat2 | `technical report` `system architecture` `software framework/architecture/library` | 非実証的な技術文書のため（S基準） |
    | Cat3 臨床・医療 | `rehabilitation` `physical therapy` `occupational therapy` | リハビリテーション研究の除外（P基準: 健常成人） |
    | Cat3 | `cognitive behavio(u)ral therapy` `exposure therapy` `therapeutic intervention` | 治療目的の介入研究のため（P/I基準） |
    | Cat3 | `surgical training/simulation/procedure/planning` `surgery` `laparoscop*` `minimally invasive` | 外科手技・手術支援研究のため（スコープ外） |
    | Cat3 | `patient(s)` `clinical trial/study/outcome/setting/population` `stroke ...` | 患者対象・臨床研究のため（P基準・S基準） |
    | Cat3 | `phobia` `ptsd` `post-traumatic stress` `autism spectrum` `dementia` `alzheimer` `psychosis` `schizophrenia` `neurological disorder...` `psychiatric ...` | 特定疾患集団を対象とするため（P基準: 健常成人） |
    | Cat3 | `chronic pain` `pain management` `pain relief` | 疼痛治療への応用研究のため（スコープ外） |

    - 正確な正規表現の全文は `pipeline.py`（EXCLUSION_CATEGORIES）を正とし、パターン別ヒット件数は `data/pipeline/pipeline_log.txt` に記録される。パターンを追加・削除した場合は本表・`protocol_changelog.md`・README を同時に更新する。
- **Phase 3b: Title/Abstract 二重スクリーニング（人手）**
    - **評価者3名**（著者 / Yuta Kataoka / Ryoichi WATANABE）。判定対象の全件について
      Title/Abstract を読み、適格性基準（§Phase 4 の PICOS を Title/Abstract レベルに
      緩和したもの）で Include / Exclude / Unsure を判定する。
    - **方式: liberal accelerated（Rev.17 で Rev.9 のペア分担から変更）**
      — **1人が Include にすれば通す。Exclude するには2人必要。**

      | 段 | 内容 |
      |---|---|
      | stage 1 | 著者が全件を判定。**校正セット（20%・223件）は3名全員が判定** |
      | stage 2 | 著者が Exclude / Unsure にしたものだけ第2評価者が確認 |

      **根拠:** Phase 3b のエラーは非対称で、誤 Exclude は回復不能（全文を読む機会が
      永久に失われる）だが、誤 Include は Phase 4 の手間が増えるだけである。
      単独スクリーニングは関連文献の **13%** を見落とす（感度 86.6%）のに対し2名体制は
      **3%**（感度 97.5%）という RCT の実測がある（→ §5 [R1]）ため、
      **除外の方向にだけ2名を要求**して工数を抑えつつ感度を保つ。
      本節が既に定める「除外できると確信できないものは残す」「解決しなければ Include に倒す」
      という再現率優先の方針とも一致する。
    - **2026-08-19 に判定シートを配布し、Phase 3b の設計を凍結した。** 以降、判定基準・
      除外理由の語彙・割当・シート構成は変更しない。配布後に基準を変えると評価者ごとに
      適用された基準が異なることになり、κ も除外理由の集計も意味を失うため。
      変更が必要になった場合はシートを作り直さず、`protocol_changelog.md` に逸脱として
      記録し Threats to Validity で報告する。
    - **第2評価者には著者の判定を見せない**（独立性の担保）。割当（校正セットの抽出・
      第2評価者の振り分け）はいずれも文献キーのハッシュで決定論的に行い、記録する。
    - **評価者間一致度は、校正セットについてペアごとに Cohen's κ を算出し、その平均を報告する**
      （3名が全件を評価する設計ではないため Fleiss' κ は用いない）。

    - **κ が基準を下回った場合の対応は下表のとおり事前に定める（2026-08-20 確定、Rev.21）。**

      > **本方針は判定結果を見る前に確定した。** 締切（当時 2026-08-26。Rev.24 で 2026-08-31 へ延長）より前に定めることで、
      > 「低い値が出たので基準を後から変えた」という疑いを構造的に排除する。

      **判断に用いる値（事前確定）:** **3カテゴリ版（Include/Exclude/Unsure）の
      ペア平均**を用いる。2カテゴリ版（Unsure→Include）は参考として併記するが、
      **閾値判断には使わない**（都合のよい方を選んだように見えるため）。

      | κ（ペア平均） | Landis & Koch | 対応 |
      |---|---|---|
      | **≥ 0.61** | substantial 以上 | 予定どおり続行。κ を報告する |
      | **0.41 – 0.60** | moderate | ① 不一致・Unsure を**全件協議**（通常運用）<br>② **不一致文献の除外理由の分布を検査**し、特定の基準に集中していないか調べる<br>③ 集中していれば、**その基準に該当する判定対象の全件を3名で再判定**する |
      | **< 0.41** | fair 以下 | stage 2 の範囲を拡大し、**著者が Include にしたものも第2評価者が確認する**（実質的な全件二重化）。工数増は受け入れる |

      **個別ペアが著しく低い場合:** 平均が基準を満たしていても、**いずれかのペアが 0.41 未満**なら、
      そのペアが担当する stage 2 分について、上表の下位段の対応を適用する。

      > **② の診断が可能なのは Rev.18 の統制語彙のおかげである。** 除外理由が9択で
      > 記録されているため、「どの基準の解釈で割れたか」を集計できる。
      > 自由記述のままなら原因の特定はできなかった。

      **κ の値によらず必ず行うこと:**

      - κ の実測値・Landis & Koch の解釈・発動した対応の有無を**すべて本文に記載する**
      - 再判定を行った場合は、**再判定前と後の両方の κ を報告する**
      - 本方針の**確定日（2026-08-20）**を明記し、結果を見る前に定めたことを示す

      **してはならないこと（明示的に禁ずる）:**

      - 閾値に届かないからといって、**校正セットの一部を除外して κ を計算し直す**こと
      - **2カテゴリ版に切り替えて**基準を満たしたことにすること
      - **κ を報告しない**こと。低い値が出た場合も、対応とあわせて必ず報告する

      > **★ 校正セットが必須である理由:** 除外プールだけで κ を計算すると、著者側の判定が
      > 定義上すべて Exclude で分散が無いため **Pe = Po となり、実際の一致率によらず
      > κ が常に 0** になる。したがって κ の算出には3名全員が全判定を行う集合が別に要る。
      > 副次的に、本作業前の判断基準のすり合わせ（calibration exercise）にもなる。

    - 判定の不一致および Unsure は**協議（consensus meeting）**で解決し、
      解決できない場合は Include 側に倒して Phase 4（全文評価）へ送る（再現率優先）。
      決着しない場合は3人目を加えて多数決とする。
    - 判定シート（文献ID・**担当ペア**・両評価者の判定・最終判定・協議メモ・除外理由（任意・実施している場合））を成果物として保存し、監査可能性を担保する。
      Phase 4 と異なり除外理由の記録は必須ではないが、記録している場合はそのまま保存する
      （κ 算出時の不一致解釈や Phase 4 への引き継ぎに有用なため）。
    - **補助（採否基準ではない）:** 読む順序のトリアージとして `scripts/simulate_screening.py` のキーワードスコア
      （3カテゴリ 0〜3点）を用いてよい。**スコアによる自動除外は行わない**
      （Abstract 欠損の影響を受けるため、低スコアが内容起因かデータ欠損起因かを区別できない）。

### Phase 4: 全文適格性評価 (Full-Text Eligibility)

最終候補の全文を精査し、以下の**PICOS基準**を満たす実証研究を最終的な分析対象として採択

- **P (対象者):** 健常成人（小児、高齢者、疾患患者は除外）
- **I (介入):** HMDを用いたVR環境下での身体・空間スケール操作、および多感覚刺激の提示
- **C (比較対象):** スケール操作の有無、異なる倍率間の比較、または視覚単独vs多感覚刺激の比較
- **O (評価指標):** 自己・環境のスケール変容を測る定量的データ（主観的サイズ推定、距離知覚、アフォーダンス判断、身体所有感、客観的運動出力）
- **S (研究デザイン):** 客観的なユーザー実験に基づく実証研究

**評価体制（決定経緯は `protocol_changelog.md` Rev.9 / Rev.17）**

- **評価者3名**（著者 / Yuta Kataoka / Ryoichi WATANABE）。各文献を3名のうち**2名が独立に**全文評価し、
  ブロック分担（著者×Kataoka / 著者×WATANABE / Kataoka×WATANABE）で割り当てる。
- **Phase 4 は Phase 3b と異なり、通常の二重評価とする。** Phase 3b で liberal accelerated を
  採ったのは「誤 Exclude が回復不能」という非対称性が Title/Abstract 段に固有だからで、
  全文評価は最終判断であり、Include / Exclude の双方に同等の慎重さを要する。
  対象件数も Phase 3b より大幅に少ないため、工数上の制約も緩い。
- 評価者間一致度は**ペアごとの Cohen's κ とその平均**を報告する。
- 不一致は担当ペアの協議で解決し、決着しない場合は3人目を加えて多数決とする。
- **基準の運用（Rev.29、2026-10-19）:** I は自己または環境のスケールに関係するものだけ。混合サンプルは分けて報告していれば健常成人の部分で判断。身体所有感だけでも O は Y。学位論文も実験を報告していれば S は Y。AR/MR の扱いは MTG で決定。詳細は `docs/reference/phase4_reviewer_guide.md`。
- **体形の変化も I のスケール操作に含める（Rev.33、2026-11-21）:** レンダリングされた**自己**身体の寸法（長さ・幅・周径）のどれかが変わる操作は、I のスケール操作に当たる。全身が一様に拡大・縮小するものに限らず、方向によって倍率が違う変化（太る・痩せる・腹部だけ大きくなる、など）も含む。他人のアバターの体形を見るだけのもの、寸法が変わらない外見の変更（肌の色・性別・年齢・服装）、操作がなく質問紙で身体満足度などを測るだけのものは含めない。Phase 3b（凍結済み）で体形の語を含んで除外した 61 件は、この規則で要旨から再判定する（`screening/rescreen_bodyshape/`）。
- **除外文献は除外理由（PICOS のどの基準に抵触したか）を1件ずつ記録する**（PRISMA 2020 の要求事項）。
- **同一論文の重複記録は、DB 由来で DOI が正しい側を代表に決めて 1 件に統合し、統合した記録は評価しない**（Rev.28、2026-10-19。記録は `fulltext/duplicates_merged.csv`）。
- **全文の元になる論文を同定できない記録は、全文を判定できないため Exclude とする**（Rev.28。例: 参考文献リストの断片。PRISMA 上は除外理由「同定不能」）。
- **該当箇所の抜き出し(Rev.31、2026-11-18):** 両評価者が Include とした論文について、17 列それぞれの該当箇所を LLM に抜き出させてよい。条件は次のとおり。
  - LLM に渡すのは全文テキストと record_id だけ。人の判定結果は渡さない。
  - LLM の出力は、原文そのままの引用と頁だけとする。値、要約、翻訳、判定、分類を出力させない。
  - 引用が全文テキストに文字列として存在するかをスクリプトで検査し(空白・PDF の合字・行末ハイフン・ソフトハイフン・引用符の形・大文字小文字の違いは無視する)、存在しない引用は捨てる。PDF から取り出した本文の途中に、頁の境目・ヘッダー・表の見出しなどが挟まって照合に通らない引用は、捨てずに担当者が原文で確かめる。
  - 同じ論文を 3 回処理し、3 回分の引用を重ねて(同じ箇所は 1 つにまとめて)担当者に見せる。1 回だけでは見落としが出るため。列ごとに、3 回の一致の状況を記録する。
  - 抽出担当者(`assignment.csv` の `extractor`)が引用を読んで、17 列の値を書く。数字は、引用ではなく原文で確かめる(LLM が数字を写し間違えた例がある)。引用が 0 件の列は、担当者が本文を自分で確かめてから `記載なし` と書く。
  - モデル ID、実行日、プロンプトの版、LLM の出力を保存し、公開する(`screening/phase4/ai_extraction/`)。
- **抽出の形式と分担(Rev.35、2026-12-10):** 上の Rev.31 の「担当者が 17 列の値を書く」を次のように改める。列の定義と選択肢は `docs/extraction_codebook_draft.md`。
  - 抽出は判定シート(凍結)とは別の抽出シートに書く。実験シート(1 行 = 1 実験)と操作シート(1 行 = 1 実験 × 1 変えた量。眼高・IPD・手の大きさなど、変えたパラメータごとに 1 行。2026-12-14 改訂)の 2 枚。
  - 人数・倍率は数値、それ以外は選択肢から選ぶ(単一選択か、選択肢ごとの 0/1)。自由記述は main_finding だけ。書かれていない → `NR`、当てはまらない → `NA`。
  - **事実の列は LLM が値を書く。** 同じ論文を 3 回処理し、3 回で値が食い違ったセルは全件を人が確かめる。3 回とも一致したセルから無作為に 10% を抜いて人が確かめ、列ごとの誤り率を報告する。誤り率が 5% を超えた列は、その列の全件を人が確かめる。この基準はデータを見る前に定めたものとして固定する。
  - **分類の材料になる列・課題・測定・main_finding は人が書く**(LLM は Rev.31 どおり引用と頁だけ)。担当は Phase 4 の各論文のペアのうち 1 名。
  - 分野(HCI・CS / 心理・神経科学 / その他)は、媒体から自動で付けた値を目安として示し、担当者が決める。自動の値は集計に使わない。
  - 操作対象(`target`)が 2 種類以上ある実験は担当者 1 人で確定させず、協議で決める。
  - 選択肢は固定し、抽出中に増やさない。どの選択肢にも区分できないものは人も LLM も `保留` を選び、集計では「その他」にまとめる。
- **抽出の分担の改訂(Rev.36、2026-12-15):** 上の Rev.35 の「事実の列は LLM が値を書く」を取り下げる。
  - 抽出の列はすべて(事実の列も)、抽出担当者が論文を読んで書く。LLM の値の確認(食い違いの全件と一致の 10%)は行わない。
  - LLM の値は抽出シートに載せない。LLM の引用と頁(17 項目)だけを参考として引用シートに出す。数字は引用ではなく原文で確かめる。
  - 実験・操作の行の枠は LLM の抽出から作る(値は入れない)。過不足は担当者が直す。
  - 分野は担当者が決める。目安として書誌データの媒体名を参照用に出す(自動の分野の値は作らない)。
  - 列は RQ と図表に使うものに絞る(同日追記)。実験シート: field・n_total・hmd・視覚以外の手がかり 4 列・synchrony・測定 4 列・attribution_quote。操作シート: target・body_shape・factor_min・factor_max・factor_raw。削った列(task_*・参加者の属性・個人差・main_finding など)と理由は `protocol_changelog.md` の Rev.36。
  - 選択肢・`保留`・協議の条件・担当は Rev.35 のまま。
- **AI の結果を参考に並べる(Rev.37、2026-12-15):** 上の Rev.36 の「LLM の値は抽出シートに載せない」を変更する。
  - 抽出の列はすべて人が書く。1 論文を 1 名(`extractor`)が書き、担当者どうしは互いのシートを見ない。
  - 書く列のすぐ右に、AI(v0.9.1、3 回)の結果を参考の列として並べる。事実の列(n_total・hmd・factor_min・factor_max・factor_raw)は 3 回のうち 2 回以上で同じ値と根拠の引用。分類の材料になる列は切り抜き(引用と頁)だけで、値は出さない。
  - 担当者は値を必ず論文本文で確かめて書く。AI の値に引っ張られうることは限界として報告する。
  - 対象は Phase 4 本体の Include 53 本と、体形の追加分で 2 人とも Include の 9 本(同日追記。協議中の 3 件は Include なら加える)。担当は判定したペアの 1 名で、論文数・実験数・操作数がそろうように割り当てる(`screening/phase4/extraction/extraction_assignment.csv`)。
- 判定シート（文献ID・担当ペア・両評価者の判定・除外理由・最終判定・協議メモ）を成果物として保存する。

### 3.3 分類体系

採択された文献を構造化するため、多層的なTaxonomyを定義

### (1) 介入モダリティの階層化 (Stimulus Modality)

- **Unimodal:** 視覚情報のみを操作する古典的アプローチ（Visual-Global / Local / Perspective）
  - 下位区分の判定（Rev.33。コーディングの手順は `docs/reference/taxonomy_coding_definition.md` §1）: 第一の判定は「レンダリングされた自己身体のジオメトリが変わるか」。
    - **Visual-Global:** 全身のジオメトリを変える（身長・体格のスケーリング、全身の体形の変化）。眼高と IPD は変わった身体に追従して動くが、別の区分にはしない。全身と部位の両方を変えた研究も Global。
    - **Visual-Local:** 身体の一部のジオメトリだけを変える（手・腕の拡大、腹部や背中だけの変化）。
    - **Visual-Perspective:** 身体のジオメトリは変えず、視点のパラメータ（眼高・IPD など）だけをアバターと独立に動かす。
    - 「変える」は一様な拡大・縮小に限らない。方向によって倍率が違う変化（体形の変化）も含む。
- **Multimodal (two-way):** 視覚を含む2つの感覚情報の同期（Visual-Tactile / Motor / Auditory）
- **Multimodal (three-way or more):** 視覚を含む3つ以上の感覚情報の同期・操作による高度な身体化アプローチ（例: Visual-Tactile-Auditory）

### (2) 評価指標の志向性

- **Self-scale Dominant (S):** 自己の身体サイズの変容を測定。
- **World-scale Dominant (W):** 外界の環境、物体、距離の変容を測定。
- **Ambiguous/Mixed (A):** 自己と世界の尺度が未分離・混在している。

### (3) 認知プロセスの基盤（パワーバランスの決着）

知覚形成の背後にある「ベイズ的な重み付け（最尤推定）」に着目し、現在の感覚刺激（Stimulus/Likelihood）と、過去の記憶・文脈（Context/Prior）のどちらが最終的に知覚を支配したかという「結果の着地点」で分類する。

| 分類項目 | 定義（その研究はどう結論づけたか？） | 意義 |
| --- | --- | --- |
| **Stimulus-Overriding
(**感覚入力が文脈を上書きした) | 足音や振動、強い視覚同期などの**物理的刺激**が、環境の事前知識を打ち破り、身体図式の更新（自己サイズの変容）に成功したと報告する研究。 | 「どのような刺激を与えれば、文脈の呪縛を解けるのか」を明らかにする。 |
| **Context-Dominant
(**文脈が感覚入力を抑え込んだ) | 刺激を与えたが、「ビルが縮むはずがない」等の**トップダウンの事前知識**や文脈手がかりが勝り、ミニチュア効果などの環境変容・エラーが生じたと報告する研究。 | 「視覚単独や不十分な刺激では、なぜ脳が自己拡大を拒否するのか（限界）」を証明する。 |
| **Conflict / Threshold
(**両者の拮抗・閾値を探った) | 刺激と文脈を意図的に衝突させ、「どの倍率・どの条件下で知覚が反転するか」の境界線（パワーバランスの逆転ポイント）を調査した研究。 | 本研究（実験）の「〇倍まではStimulusが勝つが、それ以上はContextが勝つ」という議論に直結する。 |

*(※理論的背景: なぜ多感覚（Multimodal）がStimulus-Overridingに寄与しやすいのかについては、情報の信頼性に基づく最尤推定（MLE）モデルをレンズとして考察で論じる)*

---

## 4. 期待される知見と貢献 (わかったらいいなぁ)

本分類データを用いた分析を通じて、以下の点が明らかになれば、貢献になりそう.

- 年代ごとのTaxonomy・分野の変遷
    - 何年ごろから多感覚刺激を用いる研究が頻繁にされるようになったのか？
    - HMDの普及・今普及しているHMDの発表年度との関係は？
    - 心理学と関連の深い研究はいつごろから？何きっかけ？
    - カテゴリーは年々増えてる？それとも減ってる？
    →もし減ってないとしたら、いまだに視覚のみで研究が続けられているのはなぜ？
- Venueごとの流行り
    - どこの学会・論文誌でよく扱われている？通りやすい？
    - 多感覚を扱いだすのが早かったところは？
    → その学会・論文誌の特徴と結びつけて、こういう傾向があるかも？を検討
- タスクの有効性検討:
    - 研究で用いられているタスク（把持、歩行、距離推定など）と、有効だった感覚モダリティのクロス集計してみる
    - 「静的な距離推定には視覚が強いが、動的なインタラクション（歩行など）には行動随伴的な聴覚・触覚が必須である」といった傾向を見つける
- 自己スケールを操作するための非視覚的パラメータを体系化する。
    - *聴覚なら「ピッチ（重さの表現）」「残響（高さ・空間の表現）」「遅延（スケールの表現）」*
    - *触覚なら「周波数」「振幅」など*
- ソーシャルVR・メタバース設計への示唆
    - VRChatなどの実社会への応用を見据え、「他者アバタが存在する環境（Social Context）」と「単独環境（Solo Context）」でスケール感覚の研究がどう分かれているか, 未開拓なのはどちらかを指摘？
- ユーザー多様性と個人差
    - 既存研究の被験者の「現実の身長」「VR経験値」「性別」などが結果にどう影響しているかを分析する。（例：「高身長の人と低身長の人で、巨大化アバタへの順応速度は違うのか？」といった個人差を考慮した研究はある？

---

## 5. 方法論の参考文献

> **本プロトコルが方法論上の主張を行う際の出典はこの節に集約する。**
> 他の文書（`screening_protocol.md`・`protocol_changelog.md`・`screening/README.md`）は
> 数値や主張を再掲せず、この節の記号（[R1] など）を参照すること。
> 数値が複数箇所に散ると、更新時に食い違う。

### [R1] 単独スクリーニングの見落とし率

Gartlehner G, Affengruber L, Titscher V, Noel-Storr A, Dooley G, Ballarini N, König F.
**Single-reviewer abstract screening missed 13 percent of relevant studies: a crowd-based,
randomized controlled trial.** *Journal of Clinical Epidemiology*, 121, 20–28 (2020).
DOI: [10.1016/j.jclinepi.2020.01.005](https://doi.org/10.1016/j.jclinepi.2020.01.005)

Cochrane Crowd 上で実施された並行群間 RCT。参加者280名が2,000件の抄録に対し
24,942件の判定を行った。

| 方式 | 見落とし | 感度 | 95% CI |
|---|---|---|---|
| 1名で Title/Abstract 判定 | 13% | 86.6% | 80.6–91.2 |
| 2名で判定 | 3% | 97.5% | 95.1–98.8 |

**引用時の注意（過剰主張の防止）:**

- この論文が検証したのは **1名 vs 2名** であり、**liberal accelerated ではない**。
  「1名だと13%見落とす」までが本論文から引用できる範囲で、
  「ゆえに liberal accelerated なら十分」は本プロトコルの論証であって
  本論文の結論ではない。本文でもこの切り分けを明示すること。
- 本論文の結論は「単独スクリーニングは systematic review に期待される方法論的水準を
  満たさないが、**意図的に水準を下げる rapid review では有効な選択肢**」である。
  本サーベイは rapid review ではないため、この結論をそのまま援用することはできない。
  Phase 3b が採る liberal accelerated は**除外側を二重化することでこの差を埋める**という
  構成であり、その旨を Threats to Validity に記述する。

> **【2026-08-20 解決】** `liberal accelerated` の一次出典は **[R2] Khangura et al. (2012)** で確定した。
> 本節 [R2]〜[R8] を参照。

### [R2] `liberal accelerated` の一次出典

Khangura S, Konnyu K, Cushman R, Grimshaw J, Moher D.
**Evidence summaries: the evolution of a rapid review approach.**
*Systematic Reviews*, 1:10 (2012). DOI: [10.1186/2046-4053-1-10](https://doi.org/10.1186/2046-4053-1-10)

「**1名が Include にすれば全文評価へ進め、Exclude には2名を要する**」という手続きを記述する。
Nama et al. [R6] が本用語をこの文献に帰属させている。

### [R3] Cochrane による公式ガイダンス（本方式の推奨）

Garritty C, Gartlehner G, Nussbaumer-Streit B, King VJ, Hamel C, Kamel C, Affengruber L, Stevens A.
**Cochrane Rapid Reviews Methods Group offers evidence-informed guidance to conduct rapid reviews.**
*Journal of Clinical Epidemiology*, 130, 13–22 (2021).
DOI: [10.1016/j.jclinepi.2020.10.007](https://doi.org/10.1016/j.jclinepi.2020.10.007)

Cochrane Rapid Reviews Methods Group のガイダンス。一部を二重スクリーニングし、
残りを1名で判定し、**除外された抄録はすべて第2評価者が確認する**という手続きを推奨する。
**本プロジェクトの Phase 3b はこの形に該当する。**

### [R4] 更新ガイダンス（推奨割合と、本方式への留保）

Nussbaumer-Streit B, Sommer I, Hamel C, et al.
**Rapid reviews methods series: Guidance on team considerations, study selection,
data extraction and risk of bias assessment.**
*BMJ Evidence-Based Medicine*, 28(6), 418–423 (2023).
DOI: [10.1136/bmjebm-2022-112185](https://doi.org/10.1136/bmjebm-2022-112185)

- 「We recommend dual assessment on a proportion of records, **for example, 20%**」
- 単独判定へ移行してよいのは「reviewer agreement is high（**at least 80% agreement**）」のとき
- 二重判定の段の後、「reviewers must **discuss and resolve conflicting decisions**」

> **⚠️ 本プロジェクトへの留保（引用時に必ず併記すること）:**
> 1. ~~本研究の校正セットは 15%（164件）で、[R4] が例示する20%を下回る~~
>    → **2026-08-20 に Rev.22 で 20%（223件）へ引き上げ、解消した**
> 2. ~~本研究には 80%一致のゲートに相当する規定が無い~~
>    → **Rev.21 の κ 閾値方針で対応した**
> 3. [R4] は除外確認方式について「**does not save much time and is often difficult to
>    implement in SR software**」と述べている。**工数削減を主根拠にすると崩される**
>
> 反論の骨子と扱いは `screening_method_alternatives.md` §2-D を参照。

### [R5] liberal accelerated 方式の実証

Gates A, Gates M, DaRosa D, Elliott SA, Pillay J, Rahman S, Vandermeer B, Hartling L.
**Decoding semi-automated title-abstract screening: findings from a convenience sample of reviews.**
*Systematic Reviews*, 9:272 (2020). DOI: [10.1186/s13643-020-01528-x](https://doi.org/10.1186/s13643-020-01528-x)

ML併用の liberal-accelerated 方式をシミュレートし、**誤除外 0〜3件（0〜14%）**、
節約 **中央値26時間（IQR 9–42）**と報告。**本方式を直接検証したほぼ唯一の実証。**

> **注意:** ML併用条件下の数字であり、本プロジェクト（ML不使用）にそのまま当てはまらない。
> また誤除外は**ゼロではない**。

### [R6] 基準限定の単独除外

Nama N, Hennawy M, Barrowman N, O'Hearn K, Sampson M, McNally JD.
**Successful incorporation of single reviewer assessments during systematic review screening:
development and validation of sensitivity and work-saved of an algorithm that considers
exclusion criteria and count.**
*Systematic Reviews*, 10:98 (2021). DOI: [10.1186/s13643-021-01632-6](https://doi.org/10.1186/s13643-021-01632-6)

24件のレビューで検証し、**感度低下0%だった除外基準**を特定
（conference abstract / ineligible age group / case report・series）。

> **⚠️ 流用時の注意:** 検証領域は小児医療。**本サーベイは実験を報告するポスター/
> ショートペーパーを Include する**（Rev.14 / Rev.20）ため、
> **「conference abstract」基準はそのまま援用できない。**

### [R7] 能動学習による優先順位付け

Teijema JJ, et al.（ASReview 関連の評価研究群）
能動学習モデルは **WSS@95 で 63.9〜91.7%**（関連文献の95%を発見した時点で
読まずに済む割合）を達成すると報告されている。

> **⚠️ 本プロジェクトでは適格性判定に用いない**（`rule.md` Rev.2）。
> WSS は**早期停止を前提とした指標**であり、停止した時点以降は機械が除外を決めたことになる。
> **書誌情報は未確定。引用する場合は一次資料を特定すること。**

### [R8] 早期停止基準の未解決性

自動スクリーニングの停止基準については、**信頼度の較正（confidence が実際に当たっているか）が
未解決の課題**であるとする系統的な検討がある（`Systematic Reviews` 誌ほか）。
本プロジェクトが早期停止を採らない根拠のひとつ。

> **書誌情報は未確定。引用する場合は一次資料を特定すること。**

### [R9] レビュー論文の貢献類型を明示せよという勧告

Stefanidi E, Bentvelzen M, Woźniak PW, et al.
**Literature Reviews in HCI: A Review of Reviews.** CHI '23.
<https://doi.org/10.1145/3544548.3581332>

SIGCHI 会議 + TOCHI のレビュー論文 189本を分析し、貢献を5類型
（Empirical / Artefact / Methodological / Theoretical / Opinion）に分けたうえで、
**自分のレビューがどの型でどこに位置するかを本文で明示すること**を勧告している。
同時に「構造のための構造」を戒めている。

> **Rev.25 の根拠。** 本サーベイは Empirical + Theoretical の multi-part であり、
> Theoretical の部分（多感覚統合モデル）は**貢献として主張するもの**であって RQ ではない。
> RQ を「コーパスの集計で答えが出る問い」にそろえた判断はこの勧告に依る。
> 同論文が報告する実施率（IRR 算出 13%、PRISMA 等のフロー図 23%、DB 明記 69%）は
> 本サーベイの方法論的厳密さを位置づける材料としても使える。

