# Japan Ferry KB — 西日本発・国際フェリー RAG ナレッジベース

**Dify Cloud** で作った「大阪・神戸・博多・下関発の国際フェリー」案内チャットボットです。目的はチャットボットを作ることそのものではなく、**情報をどう調べ・整理・テストするか、そして情報が矛盾したり古くなったりしたときにボットに誤答させない方法**を示すことです。

<p align="center"><a href="https://cdn.jsdelivr.net/gh/atsushigo/japan-ferry-kb@03bad4fcd0ae70e3b109cebe25c3490e8f80a2d4/docs/assets/video/ferry-kb-intro-ja.mp4"><img src="docs/assets/video/poster.jpg" alt="解説動画（日本語・約 3 分半）。クリックすると再生ページが開きます" width="480"></a></p>

**▶ 解説動画**（日本語音声・字幕つき・約 3 分半。サムネイルをクリックすると再生ページが開きます。キャラクターと音声は自動生成（AI）です。動画ファイル 3.3MB は [`docs/assets/video/`](docs/assets/video/) にあります。）

<details>
<summary>動画の章立て（時間つき）</summary>

| 時間 | 内容 | 時間 | 内容 |
|---|---|---|---|
| 0:00 | はじめに | 2:06 | 回答のしくみ |
| 0:14 | 目的 | 2:31 | テストと結果 |
| 0:37 | なぜ AI にそのまま答えさせないのか | 3:09 | 使っているもの |
| 1:51 | 対象航路 | 3:21 | まとめ |

</details>

> 中文版：[README.md](README.md)

<details>
<summary><b>現在の状況（2026-12-25）</b>：Phase 1 完了、国際 4 航路を公開中（プロンプト v5.7.2）</summary>

- **西日本展開**：博多–釜山（Camellia Line）を 2026-12-08 に、下関–釜山（関釜フェリー）を 2026-12-25 に公開。
- **完了したもの**：ナレッジベース、検索（リトリーバル）の調整、Dify のチャットボット（Chatflow）、回答レベルの自動テスト、金額の出力検証。
- **環境**：開発と公開は STG／PROD の 2 環境（[`docs/environments.md`](docs/environments.md)）。
- **制限**：下の「回答ルールと既知の制限」を参照。

</details>

## 目次

[対象航路](#対象航路) · [回答フロー](#1-枚の図で分かる回答フロー) · [モデルとベクトル検索](#使っているモデルとベクトル検索) · [データ処理の流れ](#データ処理の流れ) · [分かったこと](#このプロジェクトで分かったこと) · [ルールと制限](#回答ルールと既知の制限) · [問題の対応状況](#問題の対応状況) · [プロジェクト構成](#プロジェクト構成) · [再現手順](#再現手順) · [ロードマップ](#ロードマップ) · [注意とライセンス](#データに関する注意とライセンス)

詳細な分析：**[第 1 フェーズ RAG データ監査・検索調整レポート](docs/phase1-rag-audit-report.md)**（中国語）。

## 対象航路

| 航路 | 運航会社 | 状況（2026-11〜12 確認） | ナレッジ文書 |
|---|---|---|---|
| 大阪 ⇄ 釜山 | PANSTAR Cruise Ferry（日本代理店 サンスターライン） | 運休告知なし。最新の時刻表は確認できず | [`osaka-busan-panstar.md`](knowledge/osaka-busan-panstar.md) |
| 大阪／神戸 ⇄ 上海 | 日中国際フェリー「鑑真号」 | **旅客輸送を中断中**（公式告知）。公式の運航表は矛盾 | [`kansai-shanghai-shinganjin.md`](knowledge/kansai-shanghai-shinganjin.md) |
| 博多 ⇄ 釜山 | カメリアライン「ニューかめりあ」 | 運航中。2026-12-08 公開 | [`hakata-busan-camellia.md`](knowledge/hakata-busan-camellia.md) |
| 下関 ⇄ 釜山 | 関釜フェリー「はまゆう」「星希」 | 運航中。2026-12-25 公開。12/30〜1/3 は全便運休 | [`shimonoseki-busan-kampu.md`](knowledge/shimonoseki-busan-kampu.md) |

<details>
<summary>航路ラベル・通貨・概要文書のルール</summary>

- ほかに航路の概要をまとめた [`knowledge/overview-routes.md`](knowledge/overview-routes.md) があり、「どんな航路があるか」といった概括的な質問でも検索にヒットします。
- 3 つの「釜山」航路のラベルは「大阪–釜山」「博多–釜山」「下関–釜山」。質問が「釜山」だけのときは 3 つすべてを示します。
- 博多・下関航路の運賃は円（¥）、大阪–釜山はウォン（₩）で、為替換算はしません。
- 国内航路（神戸〜高松など）は今後のフェーズで扱います。

</details>

## 1 枚の図で分かる回答フロー

[![Dify の回答フロー：開始、ナレッジ検索、条件分岐、LLM、コード実行（金額チェック）、条件分岐 2、返信](docs/assets/dify-flow.png)](docs/assets/dify-flow.png)

*Dify の編集画面（公開済みバージョン、2026-11-22。ノード構成はその後変わらず、変更したのはプロンプトとナレッジベース）。赤い番号 1〜8 は説明用に追記したもの。画面は Dify の中国語 UI なので、下の表に日本語名を併記します。**クリックで拡大**（元画像 4300×1545）。*

<details>
<summary>8 つのノードが何をするか・なぜそうしたか</summary>

| # | ノード | 何をするか | なぜこうしたか |
|---|---|---|---|
| 1 | 開始 → **知識検索**（画面：知識檢索） | 質問でベクトル検索し、関連度の高い 4 チャンクを取得。スコアが **0.71** 未満は捨てる | 閾値は 24 問の実測で調整。安全に使える範囲はとても狭い（[発見 4](#このプロジェクトで分かったこと)） |
| 2 | **条件分岐**（画面：條件分支） | 検索結果があるか？ あり → 3、なし → 4 | 範囲外の質問を LLM の自由な回答に任せない |
| 3 | **LLM** | Gemini 3.5 Flash-Lite + システムプロンプト（v5.7.2）。検索結果だけで回答。「失敗時の再試行」はオフ | ルールは [`chatbot/system-prompt.md`](chatbot/system-prompt.md)。再試行が 2 回分の出力が連結される原因だった（[FKB-008](docs/issues/FKB-008-glued-two-generations.md)） |
| 4 | **回答**（画面：直接回覆 2） | 「ナレッジベースに情報がありません」の固定メッセージ（3 言語）と質問例 3 つ | このルートは **LLM を呼ばない**ので作り話が生成されない。質問例は閾値が概括的な質問を弾く問題への対策（[FKB-012](docs/issues/FKB-012-overview-questions-miss-threshold.md)） |
| 5 | **コード実行**（画面：程式碼執行） | 金額チェック：回答中の通貨記号付きの金額をすべて取り出し、検索結果と照合 | プロンプトで下げられるのは誤りの確率まで。モデルに頼らない最後の関門（[FKB-007](docs/issues/FKB-007-nondeterministic-price-hallucination.md)、[FKB-013](docs/issues/FKB-013-output-amount-guardrail.md)） |
| 6 | **条件分岐 2**（画面：條件分支 2） | 判定結果 `verdict` が `pass` か？ はい → 7、いいえ → 8 | |
| 7 | **回答**（画面：直接回覆） | LLM の回答を表示（出典と確認日つき） | |
| 8 | **回答**（画面：直接回覆 3） | その回答は出さず、3 言語の固定メッセージ：「金額をナレッジベースで確認できないため表示を中止しました。もう一度質問するか、公式サイトをご確認ください」 | 根拠のない運賃を出すより、答えないほうがよい |

</details>

<details>
<summary>金額チェックの効果と限界（詳細は <a href="docs/issues/FKB-013-output-amount-guardrail.md">FKB-013</a>）</summary>

- **オフライン**：過去の回答 230 件のうち遮断は 3 件で、既知の誤った運賃 3 件と一致。人工的に作った誤金額 524 件はすべて遮断。
- **公開版**：正しい回答 43 件で誤遮断は 0 件。ただし**「遮断」ルートは公開版でまだ一度も作動していない**ため、ステータスは Done ではなく Mitigated。
- **検出できないもの**：金額自体は正しいが客室タイプが違うケース、通貨記号のない数字。

</details>

## 使っているモデルとベクトル検索

| 用途 | モデル | 選んだ理由 |
|---|---|---|
| 回答（LLM） | Gemini 3.5 Flash-Lite | 無料枠が 1 日 500 回（3.8 Flash は 20 回）で回帰テストを繰り返せる。有料でも安い。モデルが小さいので、「作り話をしない」ことは検索のしきい値・プロンプト・金額チェックの 3 段で守る |
| 検索（Embedding） | gemini-embedding-2 | 多言語対応で、日本語・英語の質問でも中国語の段落を見つけられる。しきい値 0.71 はこのモデルで調整したため、変えるとインデックスの再作成と再調整が必要 |
| 次の質問の提案 | Gemini 3.1 Flash-Lite（PROD） | 回答のたびにモデル呼び出しが 1 回増える。別モデルなら 1 日の枠が独立する（2026-12-01 の枠切れ後に変更） |

<details>
<summary>ベクトル検索の設定と選定の補足</summary>

- **ベクトル検索**：Dify 標準のナレッジベース（ベクトル検索、リランクなし）を使い、別のデータベースは立てていません。設定と調整方法は [`docs/dify-setup.md`](docs/dify-setup.md)。
- **分割**：資料は空行で段落に区切り、1 段落 1 トピック・1,000 字未満、出典 URL と確認日つき（現在 5 ファイル・63 段落）。既定の 1 行区切りだと運賃表が行ごとに切れるため、区切りを空行にしています。
- **検索**：質問ごとに近い上位 4 段落を取り、類似度 0.71 未満は捨てます。基準を満たす段落がなければ LLM を呼ばず、定型メッセージを返します。
- **選定の補足**：当初は Lite を避ける方針でしたが、無料枠の都合で採用しました（[FKB-001](docs/issues/FKB-001-gemini-free-tier-quota.md)）。3.8 Flash との並べた比較は**未実施**です（[FKB-006](docs/issues/FKB-006-llm-model-comparison-and-billing.md) は Open）。「次の質問の提案」には航路名を必ず入れます（検索は直近の 1 文しか見ないため）。

</details>

## データ処理の流れ

```mermaid
flowchart LR
  A["公式サイトと PDF<br/>調査・整理・人手で確認"] --> C["knowledge/*.md<br/>1 チャンク 1 トピック<br/>出典と確認日つき"]
  C --> D["Dify ナレッジベース<br/>gemini-embedding-2"]
  D --> E["ベクトル検索<br/>Top K 4 · 閾値 0.71"]
  E --> F["チャットボット<br/>Gemini 3.5 Flash-Lite"]
  F --> G["ユーザー"]
  F -.-> H["Phase 2<br/>FastAPI + PostgreSQL"]
```

## このプロジェクトで分かったこと

見出しをクリックすると詳細が開きます。

<details>
<summary><b>1. 公式情報どうしが矛盾しており、そのままモデルに渡せない</b></summary>

上海航路：公式は 2025-12-08 に「旅客輸送中断」を告知し、再開は未定ですが、公式サイトの運航表には 2027 年 6 月までの便が載ったままで、旅客か貨物かの区別もありません。釜山航路：日本語サイトと韓国語サイトで、取消（払い戻し）規定の数字が一致しません。

</details>

<details>
<summary><b>2. 重要な情報が PDF・画像・ページのソースの中に埋もれている</b></summary>

運賃表の PDF はテキスト層が文字化けしていたため、画像に変換して目視で確認しました。釜山の公式 FAQ は、取得ツールには「見出しだけ」と判定されましたが、HTML を直接解析して 62 問の回答の全文を得ました。

</details>

<details>
<summary><b>3. ベクトル検索のスコアでは、答えのない「ヘッダー／見出し」チャンクを見分けられない</b></summary>

こうしたチャンクは最大 0.80 まで上がり、答えのあるチャンクと同じ高さです。解決策は文書構造の変更でした。一方、閾値は「ナレッジベースにない質問」を弾くのに有効です。

</details>

<details>
<summary><b>4. 検索の閾値は実測で調整が必要で、安全に使える範囲は非常に狭い（0.6975〜0.7147、幅 0.017）</b></summary>

この埋め込みモデルのスコアは 0.61〜0.83 に集中するため、閾値なしでは何でも通り、よくある中間値（0.5 など）では何も弾けません。24 問（範囲外 9 問を含む）で調整した結果、「答えを落とさず、範囲外を弾ける」範囲は 0.6975〜0.7147 しかなく、閾値は 0.71 としました。意味が近い範囲外の質問（例：福岡〜釜山）でも 0.70 が出るため、閾値だけでは守りきれません。図は下にあります。

</details>

<details>
<summary><b>5. パラメータ調整より文書構造の見直しが効く</b></summary>

「1 チャンク 1 トピック、見出しに航路ラベル、出典はチャンク内に記載」という構造にした結果、期待回答のある 15 問すべてで関連チャンクが 1 位になり、期待チャンク 21/21 を取得でき、見出しなど答えのないチャンクの混入は 7/26 から 0 になりました。

</details>

<details>
<summary><b>6. 回答の品質は検索とは別に、繰り返しテストする</b></summary>

同じ質問・同じ設定でも毎回回答が変わります。スクリプト（`evaluation/run_chat.py`）でチャットアプリ API を繰り返し呼び、ルールで検査します（金額が検索結果に存在するか、禁止表現、出典、運休の状態が冒頭にあるか、など）。例：運賃の回答で「バルコニースイート」の金額が、ナレッジベースにない値になることが時々ありました（約 4/33 回、[FKB-007](docs/issues/FKB-007-nondeterministic-price-hallucination.md)）。出力形式を変えると（客室タイプごとに 1 行、人数は金額の後ろ）20/20 で正しくなりました（サンプルは小さく、証明ではなく裏付けの段階です）。

</details>

<details>
<summary><b>7. 「テスト設定が本当に有効か」自体を検証する</b></summary>

回答に 2 回分の出力が連結されて表示されることがあり、Dify のログを追うと、Google 側の一時的な過負荷 → ノードの再試行 → 途中で切れた前半が残る、という流れでした（[FKB-008](docs/issues/FKB-008-glued-two-generations.md)）。再試行を切ったつもりが、実際には下書きを変えただけで公開していませんでした。Dify の API が実行するのは公開済みのバージョンです。

</details>

<details>
<summary><b>8. 閾値には副作用があり、パラメータをいじらずデータで補う</b></summary>

閾値 0.71 は「大阪からどこまで行けますか」のような概括的な質問も弾いてしまいます（[FKB-012](docs/issues/FKB-012-overview-questions-miss-threshold.md)）。対策として航路の概要チャンクを追加し、26 問の調整用セットを再実行して、安全な範囲（範囲外の最高 0.6975、関連チャンクの最低 0.7147）が変わっていないことを確認しました。

</details>

<details>
<summary><b>9. 2 つ目の「釜山」航路を足すと、名称と通貨が衝突する</b></summary>

博多–釜山を加えると、どちらも「釜山」で、運賃の通貨も違います（博多は円、大阪はウォン）。対応は、既存のラベルを「大阪–釜山」「博多–釜山」に改め、「釜山」だけの質問には両方を示し、為替換算はせず、`score_chat.py` に通貨の検査を追加することでした（[FKB-015](docs/issues/FKB-015-west-japan-expansion-hakata-busan.md)）。教訓：ラベルと通貨のルールは、2 つ目の航路を足す「前」に決めておく。

</details>

<details>
<summary><b>10. プロンプトはデータファイルから生成し、航路追加の手順を固定する</b></summary>

`chatbot/prompt/routes.yaml`（航路ごとのデータ項目）と `template.txt` から `system.txt` を生成し、CI で `build_prompt.py --check` により手書きの修正が混ざっていないことを確認します。航路の追加は [`docs/adding-a-route.md`](docs/adding-a-route.md) の手順に沿って行います。

</details>

<details>
<summary><b>11. 本番とテストで無料枠を共有してはいけない</b></summary>

2026-12-01 の全件回帰テスト（約 220 リクエスト）で、Gemini 3.5 Flash-Lite の無料枠（1 日 500 回）を使い切り、本番が一時的により軽いモデルに切り替わりました（12/8 までに戻しました）。対策として、テストは STG で行い、普段は軽量なスモークテスト（`run_chat.py --smoke`、約 23 リクエスト）だけを実行します。Dify の API キーの選択はワークスペース全体の設定で、STG だけ別のキーにはできないため、枠は共有のままです（[FKB-015](docs/issues/FKB-015-west-japan-expansion-hakata-busan.md)）。

</details>

<table>
<tr>
<td width="64%"><a href="docs/assets/threshold-calibration.png"><img src="docs/assets/threshold-calibration.png" alt="閾値の調整図：青い点が関連チャンク、灰色の丸が無関係なチャンク、薄青の帯が 0.6975〜0.7147 の安全な範囲、破線が推奨閾値 0.71" width="560"></a></td>
<td valign="top">
<b>図の見方（発見 4）</b>
<ul>
<li>青い点：答えを含む関連チャンク。灰色の丸：無関係なチャンク。</li>
<li>薄青の帯：安全な範囲。範囲外の質問の最高点より上、関連チャンクの最低点より下。</li>
<li>破線：推奨閾値 0.71。</li>
<li>クリックで拡大（図のラベルは中国語）。第 1 回（手動・旧版文書）のスコア分布は <a href="docs/phase1-rag-audit-report.md">レポート 4.3</a>。</li>
</ul>
</td>
</tr>
</table>

## 回答ルールと既知の制限

LLM の段階では、システムプロンプトのルールが回答の仕方を決めます（全ルールと根拠は [`chatbot/system-prompt.md`](chatbot/system-prompt.md) を参照）：

| 状況 | 回答の仕方 |
|---|---|
| 旅客輸送が中断している航路（上海） | 最初の一文で中断と再開未定を述べ、この情報は「今購入・乗船できる」ことを意味しないと明記する |
| 公式情報どうしが矛盾（取消料、受付時刻） | 両方を出典つきで並べ、船会社への確認を促す |
| 運賃の質問 | 客室タイプごとに 1 行。金額は検索結果から一字一句そのまま写す。通貨は元のまま、換算しない |
| 検索結果に書かれていない | 「記載がない」と答え、推測しない（例：「繁忙期は割引不可」を「繁忙期は値上げ」と言い換えない） |
| 予約・リアルタイム空席・範囲外 | できないと伝え、公式の窓口を案内する |

### 既知の制限

<details>
<summary><b>日本語・英語の質問への回答言語</b>：単一言語の質問は改善（20/20）、3 言語ボタンには少数の不具合</summary>

以前はほぼ中国語で返っていました（0/15）。言語ルールをプロンプトの先頭に置き、検索結果の後にもう一度置き、3 か所の中国語の例文を 3 言語併記に直した結果（プロンプト v5.4）、日英の単一言語の質問で本文の言語が正しかったのは 20/20（簡易チェック・サンプル小）、3 言語を 1 つにしたボタンでは 14/15 でした。残る不具合：3 言語ボタンで上海航路の状況を聞くと、日本語の状況文の後に中国語版が 1 文重複して出ることがあります（[FKB-009](docs/issues/FKB-009-answer-language-mismatch.md)。設計の選択肢は [`docs/multilingual-design-options.md`](docs/multilingual-design-options.md)）。

</details>

<details>
<summary><b>船名・客室名・固定ラベルと、前の会話の混入</b>：大幅に改善（名称の誤り 19/27 → 0/27）</summary>

船名・客室名・固定ラベル（出典・確認日）が回答言語にならず、前の会話が今回の回答に混ざる問題（例：釜山の質問なのに上海休止の説明が先頭に出る）がありました。名称対照表と「最新の 1 通だけで判断する」ルールを入れた結果（プロンプト v5.5.1）、名称の誤りは 19/27 → 0/27、言語の不一致は 16/27 → 0/27（中国語の回帰テストは 15/15）になりました。3 言語ボタンには少数の不具合が残ります（出典 URL の欠落 3/15、言語 1/15）。中国語の船名「PanStar Miracle號」「鑑真號」と上海航路の日本発運賃表の客室名の訳は、公式の表記が見つからなかったため本プロジェクトで仮に決めた表記です（[FKB-014](docs/issues/FKB-014-names-labels-and-cross-turn-language.md)）。

</details>

<details>
<summary><b>「次の質問の提案」</b>：16 回の抜き取りで、言語一致・範囲内・重複なし</summary>

Dify の「次の質問の提案」を有効にし、カスタムプロンプトで知識ベースが扱う話題に限定し、言語を回答に合わせました。`evaluation/run_suggest.py` で抜き取り確認（サンプル小）。

</details>

<details>
<summary><b>博多–釜山のデータは定期的な更新が必要</b></summary>

運航カレンダーは 2026-11〜2027-01 分だけです。公式サイトの記載どうしが矛盾する項目（釜山発の取消期限、受付締切、自転車など）は、不一致をそのまま示して「会社に確認」と案内し、こちらで推測しません。

</details>

<details>
<summary><b>回答には小さな不具合が残る</b></summary>

概要の質問で中断の一文が先頭に来ないことがある、複数ターンで直前の上海の中断の文が混ざることがある、日本語の回答に中国語が混ざることがある（個別の内容は [FKB-015](docs/issues/FKB-015-west-japan-expansion-hakata-busan.md) の Known issues）。

</details>

<details>
<summary><b>無料枠の上限と一時的な過負荷がテストに影響する</b></summary>

Gemini の無料枠を使っているため、利用上限や一時的な過負荷がテストに影響します。STG と本番は同じキーを共有しています（[FKB-001](docs/issues/FKB-001-gemini-free-tier-quota.md)）。

</details>

## 問題の対応状況

| ステータス | 件数 | 項目 |
|---|---|---|
| Done | 5 | FKB-002、003、004、012、015 |
| Mitigated（暫定対処済み・サンプル小） | 7 | FKB-001、007、008、009、010、013、014 |
| Open | 2 | FKB-006（モデル比較）、011（テストツールの制限） |
| In Progress | 1 | FKB-005（回答レベルのテスト） |

問題と対応の経過は、Jira 形式で [`docs/issues/`](docs/issues/README.md) に 1 件ずつ記録しています（各ファイルは中国語、一覧には日本語の概要つき）。数値の誤り（ハルシネーション）への対処レベルと実例は [`docs/hallucination-mitigation-options.md`](docs/hallucination-mitigation-options.md) にあります。

## プロジェクト構成

<details>
<summary>ディレクトリツリーを開く</summary>

```text
japan-ferry-kb/
├── README.md / README.ja.md
├── LICENSE（コード：MIT）/ LICENSE-DOCS.md（文書・データ：CC BY 4.0）
├── knowledge/                      ナレッジベースの元文書（随時更新）
│   ├── osaka-busan-panstar.md
│   ├── kansai-shanghai-shinganjin.md
│   ├── hakata-busan-camellia.md
│   ├── shimonoseki-busan-kampu.md
│   ├── overview-routes.md          航路の概要（概括的な質問用）
│   └── history/                    過去にアップロード・テストした旧版（テスト記録に対応）
├── chatbot/                        Dify の設定、システムプロンプト（版管理）、開始時の質問例ボタン、回答テスト用の質問
│   ├── prompt/                     routes.yaml（航路ごとのデータ項目）＋ template.txt → system.txt
│   └── guardrail/                  金額の出力検証（コードノードの元）
├── tools/                          build_prompt.py（プロンプト生成）、dsl.py（検査・貼り付け）、deploy_stg.py（STG へインポート）、check_repo.py
├── evaluation/
│   ├── questions.csv          検索テスト用の質問、期待動作、期待チャンク
│   ├── run_recall.py          Dify ナレッジ API で検索テストを実行
│   ├── score_run.py           自動採点と閾値スイープ
│   ├── run_chat.py            チャットアプリ API で回答テストを実行（繰り返し・レート制限対応。--smoke は軽量版）
│   ├── smoke.txt              スモークテストの質問 ID
│   ├── score_chat.py          回答のルール検査（金額の裏付け・禁止表現・出典など）
│   ├── chat_runs/             回答テストの実行ごとのフォルダ
│   └── runs/                  検索テストの実行ごとのフォルダ（run-001 は手動、run-002 以降は自動）
└── docs/
    ├── phase1-rag-audit-report.md  監査・調整レポート（中国語）
    ├── dify-setup.md               Dify の設定と再現手順
    ├── sources.md                  情報源と調査記録
    ├── coverage-matrix.md          航路 × トピックの情報カバレッジ
    ├── hallucination-mitigation-options.md  数値ハルシネーションへの対処レベル
    ├── multilingual-design-options.md       多言語設計の選択肢
    ├── environments.md / ci-cd.md  STG／PROD とブランチ、CI とデプロイの運用
    ├── adding-a-route.md           航路を追加する手順
    ├── expansion/                  西日本展開の調査メモと公開手順書
    ├── issues/                     問題・改善の記録（Jira 形式、FKB-001〜）
    └── assets/                     図（dify-flow.png は番号つきの回答フロー画面）とグラフ生成スクリプト
```

</details>

## 再現手順

<details>
<summary>6 つのステップを開く</summary>

1. [`docs/dify-setup.md`](docs/dify-setup.md) に従い、モデルプロバイダとナレッジベースを設定します（Gemini API キーは各自で用意。**キーをコミットしないこと**）。
2. `knowledge/` の文書（4 航路＋概要の計 5 本）をアップロードします。
3. [`evaluation/questions.csv`](evaluation/questions.csv) を使い、Dify の「検索テスト」で 1 問ずつ確認するか、`evaluation/run_recall.py` で自動実行します。
4. [`chatbot/app-config.md`](chatbot/app-config.md) に従ってチャットフローを作成します（システムプロンプトは [`chatbot/system-prompt.md`](chatbot/system-prompt.md)）。変更後は**必ず**「更新を公開」してください。API が実行するのは公開済みのバージョンです。
5. `.env` に `DIFY_APP_API_KEY` を設定し（`.env.example` を参照）、`python evaluation/run_chat.py` と `score_chat.py` で回答テストを実行します（普段は `--smoke`）。
6. 日常の開発と公開の流れ（STG でテスト → 本番を手動更新）は [`docs/environments.md`](docs/environments.md)、航路の追加は [`docs/adding-a-route.md`](docs/adding-a-route.md) を参照してください。

</details>

## ロードマップ

| フェーズ | 内容 | 状況 |
|---|---|---|
| Phase 1 | ナレッジベース、検索の調整、チャットボットとシステムプロンプト、基本的な評価 | **完了** |
| 西日本展開 フェーズ 1 | 博多–釜山（Camellia Line） | **完了**（2026-12-08 公開、[FKB-015](docs/issues/FKB-015-west-japan-expansion-hakata-busan.md)） |
| 西日本展開 フェーズ 2 | 下関–釜山（関釜フェリー） | **完了**（2026-12-25 公開、[FKB-016](docs/issues/FKB-016-west-japan-expansion-kampu-and-maintenance.md)。データの期限切れへの保守方法も同じ文書に記載） |
| Phase 2 | FastAPI で Dify API と連携、PostgreSQL、国内航路のデータ | 未着手 |
| Phase 3 以降 | ワークフロー自動化、人手による確認、品質評価、デプロイ | 詳細未定 |

## データに関する注意とライセンス

`knowledge/` の内容は、運航会社の公式サイトと告知から本プロジェクトが**整理した要約**で、確認日は各チャンクの末尾に記載しています。運賃・時刻表・規定は変更されるため、**古くなっている可能性があり、予約や乗船の助言ではありません**。運航会社の公式情報を確認してください。公式の根拠がない項目は一律「未取得」と明記し、推測で補っていません。

ライセンス：コードは [MIT](LICENSE)、文書・ナレッジ文書・テストデータは [CC BY 4.0](LICENSE-DOCS.md)。`knowledge/` は公式情報を整理した要約であり、元の内容の権利は各運航会社に帰属します（ライセンス説明を参照）。
