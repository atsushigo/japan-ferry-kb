# Japan Ferry KB — 西日本出發國際渡輪 RAG 知識庫

以 **Dify Cloud** 建立的「大阪／神戶／博多／下關出發的國際渡輪」知識庫聊天機器人。重點不只是做出聊天機器人，而是示範：**資料怎麼查證、整理、測試，以及資料矛盾或過期時怎麼不讓機器人亂答**。

<p align="center"><a href="https://cdn.jsdelivr.net/gh/atsushigo/japan-ferry-kb@03bad4fcd0ae70e3b109cebe25c3490e8f80a2d4/docs/assets/video/ferry-kb-intro-ja.mp4"><img src="docs/assets/video/poster.jpg" alt="解說影片（日語，約 3 分半）。點擊開啟播放頁" width="480"></a></p>

**▶ 解說影片**（日語旁白、日文字幕，約 3 分半；點封面開啟播放頁。講解角色與語音皆為 AI 自動生成。影片檔 3.3MB，放在 [`docs/assets/video/`](docs/assets/video/)。）

<details>
<summary>影片章節（含時間）</summary>

| 時間 | 內容 | 時間 | 內容 |
|---|---|---|---|
| 0:00 | 開場 | 2:06 | 回答流程 |
| 0:14 | 專案目的 | 2:31 | 測試與結果 |
| 0:37 | 為什麼不讓 AI 直接回答 | 3:09 | 使用的工具 |
| 1:51 | 涵蓋的航線 | 3:21 | 總結 |

</details>

> 日本語版：[README.ja.md](README.ja.md)

<details>
<summary><b>目前狀態（2026-12-25）</b>：Phase 1 完成，已上線 4 條國際航線（提示詞 v5.7.2）</summary>

- **西日本擴充**：博多–釜山（Camellia Line）2026-12-08 上線；下關–釜山（關釜渡輪）2026-12-25 上線。
- **已完成**：知識庫、召回調校、Dify 聊天機器人（Chatflow）、回答層自動測試、金額輸出驗證。
- **環境**：開發與上線分成 STG／PROD 兩個環境（見 [`docs/environments.md`](docs/environments.md)）。
- **限制**：見下方「回答規則與已知限制」。

</details>

## 目錄

[涵蓋的航線](#涵蓋的航線) · [回答流程](#一張圖看懂回答流程) · [模型與向量庫](#使用的模型與向量庫) · [資料處理架構](#資料處理架構) · [發現了什麼](#這個專案發現了什麼) · [規則與限制](#回答規則與已知限制) · [問題處理狀態](#問題處理狀態) · [專案結構](#專案結構) · [重現步驟](#重現步驟) · [Roadmap](#roadmap) · [資料聲明與授權](#資料聲明與授權)

完整分析報告：**[第一階段 RAG 資料稽核與檢索調校報告](docs/phase1-rag-audit-report.md)**。

## 涵蓋的航線

| 航線 | 營運公司 | 狀態（2026-11～12 確認） | 知識文件 |
|---|---|---|---|
| 大阪 ⇄ 釜山 | PANSTAR Cruise Ferry（日本代理 Sunstar Line） | 官網未見停航公告；最新班表無法確認 | [`osaka-busan-panstar.md`](knowledge/osaka-busan-panstar.md) |
| 大阪／神戶 ⇄ 上海 | 日中国際フェリー「鑑真号」 | **旅客運送暫停中**（官方公告）；官網班表矛盾 | [`kansai-shanghai-shinganjin.md`](knowledge/kansai-shanghai-shinganjin.md) |
| 博多 ⇄ 釜山 | カメリアライン「ニューかめりあ」 | 運航中；2026-12-08 上線 | [`hakata-busan-camellia.md`](knowledge/hakata-busan-camellia.md) |
| 下關 ⇄ 釜山 | 関釜フェリー「はまゆう」「星希」 | 運航中；2026-12-25 上線；12/30～1/3 全部停航 | [`shimonoseki-busan-kampu.md`](knowledge/shimonoseki-busan-kampu.md) |

<details>
<summary>航線標籤、幣別與總覽文件的規則</summary>

- 另有 [`knowledge/overview-routes.md`](knowledge/overview-routes.md) 航線總覽，讓「有哪些航線」這類概括問題能命中。
- 三條「釜山」航線的標籤分別是「大阪–釜山」「博多–釜山」「下關–釜山」；問題只寫「釜山」時，三條都列出。
- 博多與下關航線的票價是日圓（¥），大阪–釜山是韓元（₩），回答不做匯率換算。
- 國內航線（神戶–高松等）留到之後的階段。

</details>

## 一張圖看懂回答流程

[![Dify 回答流程：開始、知識檢索、條件分支、LLM、程式碼執行（金額檢查）、條件分支 2、回覆](docs/assets/dify-flow.png)](docs/assets/dify-flow.png)

*Dify 編排畫面（已發布版本，2026-11-22；節點結構至今未變，改的是提示詞與知識庫）。紅色編號 1～8 是本文加註，節點名稱是 Dify 預設名稱。**點圖可放大**（原圖 4300×1545）。*

<details>
<summary>8 個節點各做什麼、為什麼這樣設計</summary>

| # | 節點 | 做什麼 | 為什麼這樣設計 |
|---|---|---|---|
| 1 | 開始 → **知識檢索** | 用問題做向量檢索，取最相關的 4 段；分數低於 **0.71** 的丟掉 | 閾值用 24 題實測校準，安全區間很窄（[發現 4](#這個專案發現了什麼)） |
| 2 | **條件分支** | 有沒有檢索到段落？有 → 3；沒有 → 4 | 庫外問題不要交給 LLM 自由發揮 |
| 3 | **LLM** | Gemini 3.5 Flash-Lite + 系統提示詞（v5.7.2），只准依檢索結果回答；「失敗時重試」關閉 | 規則見 [`chatbot/system-prompt.md`](chatbot/system-prompt.md)；重試會造成兩段輸出拼接（[FKB-008](docs/issues/FKB-008-glued-two-generations.md)） |
| 4 | **直接回覆 2** | 固定的三語「知識庫沒有這項資料」訊息，附 3 個可以問的範例 | 這條路**不呼叫 LLM**，不可能編造；範例問題補救閾值擋掉概括題（[FKB-012](docs/issues/FKB-012-overview-questions-miss-threshold.md)） |
| 5 | **程式碼執行** | 金額檢查：找出回答中每個帶貨幣符號的金額，逐一比對檢索結果 | 提示詞只能降低錯價機率，這是不靠模型的把關（[FKB-007](docs/issues/FKB-007-nondeterministic-price-hallucination.md)、[FKB-013](docs/issues/FKB-013-output-amount-guardrail.md)） |
| 6 | **條件分支 2** | `verdict` 是 `pass` 嗎？是 → 7；否 → 8 | |
| 7 | **直接回覆** | 顯示 LLM 的回答（含來源與確認日期） | |
| 8 | **直接回覆 3** | 不顯示該回答，改顯示三語固定訊息：「金額無法與知識庫核對，請再問一次或查官網」 | 寧可不答，也不要給出沒有依據的價格 |

</details>

<details>
<summary>金額檢查的效果與限制（詳見 <a href="docs/issues/FKB-013-output-amount-guardrail.md">FKB-013</a>）</summary>

- **離線**：過去 230 則回答只擋下 3 則，正好是已知的 3 個錯價；人造的 524 個錯價全擋。
- **線上**：43 次正確回答 0 誤擋。**「擋下」這條路還沒在線上真的觸發過**，所以狀態是 Mitigated，不是 Done。
- **抓不到**：金額是真的但配錯艙等；沒有貨幣符號的數字。

</details>

## 使用的模型與向量庫

| 用途 | 模型 | 為什麼用它 |
|---|---|---|
| 回答（LLM） | Gemini 3.5 Flash-Lite | 免費層每天 500 次（3.8 Flash 只有 20 次），可反覆跑回歸測試；付費價也低。模型小，所以「不編造」靠三道把關：檢索閾值、提示詞、金額檢查 |
| 檢索（Embedding） | gemini-embedding-2 | 支援多語言，用日文、英文問也能找到中文段落。閾值 0.71 是依這個模型校準的，換模型要重建索引並重新校準 |
| 下一步問題建議 | Gemini 3.1 Flash-Lite（PROD） | 這個功能每個回答多一次呼叫；用另一個模型才有獨立的日額度（2026-12-01 額度用完事件後改的） |

<details>
<summary>向量庫設定與選型補充</summary>

- **向量庫**：用 Dify 內建知識庫（向量檢索，不用重排序），沒有另外架設資料庫。設定與校準方法見 [`docs/dify-setup.md`](docs/dify-setup.md)。
- **切段**：知識文件依空行切成段，一段一個主題、少於 1000 字、附來源網址與確認日期；目前 5 份文件共 63 段。預設的單行切法會把票價表逐行切碎，所以分段識別符號改成空行。
- **檢索**：每題取最相關的 4 段，相似度低於 0.71 的丟掉；沒有任何一段達標就不交給 LLM，直接回固定訊息。
- **選型補充**：最初的原則其實是避開 Lite，改用它主要是額度（[FKB-001](docs/issues/FKB-001-gemini-free-tier-quota.md)）；和 3.8 Flash 並排比較**還沒做**（[FKB-006](docs/issues/FKB-006-llm-model-comparison-and-billing.md) 仍是 Open）。「下一步問題建議」必須寫出航線名，因為檢索只看最新一句。

</details>

## 資料處理架構

```mermaid
flowchart LR
  A["官方網站與 PDF<br/>查證、整理、人工核對"] --> C["knowledge/*.md<br/>一段一個主題<br/>附來源與確認日期"]
  C --> D["Dify 知識庫<br/>gemini-embedding-2"]
  D --> E["向量檢索<br/>Top K 4 · 閾值 0.71"]
  E --> F["聊天機器人<br/>Gemini 3.5 Flash-Lite"]
  F --> G["使用者"]
  F -.-> H["Phase 2<br/>FastAPI + PostgreSQL"]
```

## 這個專案發現了什麼

點標題展開細節。

<details>
<summary><b>1. 官方資料互相矛盾，不能直接餵給模型</b></summary>

上海航線：官方 2025-12-08 公告旅客運送暫停、再開未定，但官網船班表仍列出到 2027 年 6 月的班次，且不區分載客或貨運。釜山航線：日文與韓文兩個官方網站的退票規定數字不一致。

</details>

<details>
<summary><b>2. 有價值的資訊藏在 PDF、圖片，甚至頁面原始碼裡</b></summary>

票價表的文字層是亂碼，必須轉成圖片目視核對；釜山官網 FAQ 的答案被抓取工具判定為「只有標題」，直接解析原始 HTML 才拿到 62 題完整答案。

</details>

<details>
<summary><b>3. 向量分數分不出「檔頭／標題」這類沒有答案的段落</b></summary>

這類段落最高可達 0.80，和答案段落一樣高，只能靠改文件結構解決；但閾值可以擋住「知識庫沒有的題目」。

</details>

<details>
<summary><b>4. 檢索閾值要靠實測校準，而且安全區間很窄（0.6975–0.7147，寬 0.017）</b></summary>

這個嵌入模型的分數集中在 0.61–0.83，未啟用閾值時所有結果都會通過，常見的中間值（例如 0.5）也擋不住任何東西。用 24 題（含 9 題庫外題）校準後，能同時「不漏掉答案」與「擋住庫外題」的區間只有 0.6975–0.7147，建議閾值 0.71。語意相近但不在範圍內的問題（例如福岡到釜山）也能拿到 0.70，所以閾值不能是唯一的防線。圖見下方。

</details>

<details>
<summary><b>5. 改文件結構比調參數有效</b></summary>

把文件改成「一段一個主題、標題帶航線標籤、來源寫在段落內」後，15 題有預期答案的題目，相關段落全數排第 1、預期段落 21/21 全部找回，結構性段落從 7/26 降到 0。

</details>

<details>
<summary><b>6. 回答層要另外測，而且要重複測</b></summary>

同一題、同一設定，答案每次都可能不同。用腳本（`evaluation/run_chat.py`）重複呼叫聊天應用 API，再用規則檢查（金額必須出現在檢索結果、禁用語、來源、暫停狀態位置等）。例如票價回答偶爾把「陽台套房」寫成知識庫沒有的金額（約 4/33 次，[FKB-007](docs/issues/FKB-007-nondeterministic-price-hallucination.md)）；改輸出格式（每艙等一行、人數放價格後面）後 20/20 正確（樣本小，是支持證據而非證明）。

</details>

<details>
<summary><b>7. 「測試設定有沒有真的生效」本身要驗證</b></summary>

回答偶爾出現兩段拼接的文字，追蹤 Dify 日誌後發現是 Google 暫時過載 → 節點重試 → 殘缺的前半段被保留（[FKB-008](docs/issues/FKB-008-glued-two-generations.md)）。我們以為已關閉重試，其實只改了草稿、沒有發布；Dify 的 API 跑的是已發布版本。

</details>

<details>
<summary><b>8. 閾值有代價，用資料補救而不是亂調</b></summary>

0.71 的閾值也會擋掉「大阪可以去哪裡」這類概括性問題（[FKB-012](docs/issues/FKB-012-overview-questions-miss-threshold.md)）。解法是新增一個航線總覽段落，並重跑 26 題校準集，確認安全區間（庫外題最高 0.6975、相關段落最低 0.7147）沒有改變。

</details>

<details>
<summary><b>9. 加第二條「釜山」航線時，名稱與幣別會衝突</b></summary>

博多–釜山加入後，兩條航線都叫「釜山」，票價幣別也不同（博多 ¥、大阪 ₩）。處理方式：把既有標籤改成「大阪–釜山」「博多–釜山」；只寫「釜山」的問題兩條都列出；不做匯率換算，並在 `score_chat.py` 加幣別檢查（[FKB-015](docs/issues/FKB-015-west-japan-expansion-hakata-busan.md)）。教訓：標籤與幣別規則要在加第二條航線「之前」決定。

</details>

<details>
<summary><b>10. 提示詞由資料檔產生，新增航線有固定步驟</b></summary>

`chatbot/prompt/routes.yaml`（每條航線的資料項）加 `template.txt` 產生 `system.txt`，CI 用 `build_prompt.py --check` 確認產物沒被手改；新增航線照 [`docs/adding-a-route.md`](docs/adding-a-route.md) 的步驟做。

</details>

<details>
<summary><b>11. 正式站與測試站不能共用免費額度</b></summary>

2026-12-01 的完整回歸測試（約 220 次請求）用完 Gemini 3.5 Flash-Lite 免費層一天 500 次的額度，正式站被迫暫時降到較輕的模型（12/8 前已換回）。處置：測試改在 STG 做，日常只跑精簡的冒煙測試（`run_chat.py --smoke`，約 23 次請求）。Dify 的 API key 是整個工作區的全域設定，STG 無法單獨用另一把 key，所以額度仍然共用（[FKB-015](docs/issues/FKB-015-west-japan-expansion-hakata-busan.md)）。

</details>

<table>
<tr>
<td width="64%"><a href="docs/assets/threshold-calibration.png"><img src="docs/assets/threshold-calibration.png" alt="閾值校準圖：藍點是相關段落，灰圈是不相關段落，淺藍色帶是 0.6975 到 0.7147 的安全區間，虛線是建議閾值 0.71" width="560"></a></td>
<td valign="top">
<b>怎麼看這張圖（發現 4）</b>
<ul>
<li>藍點：含答案的相關段落；灰圈：不相關段落。</li>
<li>淺藍色帶：安全區間，高於所有庫外題、低於所有相關段落。</li>
<li>虛線：建議閾值 0.71。</li>
<li>點圖可放大。第一輪（手動、舊版文件）的分數分佈見 <a href="docs/phase1-rag-audit-report.md">報告 4.3</a>。</li>
</ul>
</td>
</tr>
</table>

## 回答規則與已知限制

LLM 這一步由系統提示詞的規則決定怎麼回答（完整規則與每條的依據見 [`chatbot/system-prompt.md`](chatbot/system-prompt.md)）：

| 情境 | 回答怎麼做 |
|---|---|
| 航線旅客運送暫停（上海） | 第一句先說明暫停與再開未定，並說明這項資料不代表現在可以購買或搭乘 |
| 兩個官方來源互相矛盾（取消費、報到時間） | 兩套都列出並標明來源，提醒向船公司確認 |
| 問票價 | 每個艙等一行，金額逐字抄自檢索結果，保留原幣別、不換算 |
| 檢索結果沒有寫 | 說沒有，不推測（例如「旺季不能用折扣」不能說成「旺季加價」） |
| 訂票、即時座位、超出範圍 | 說明做不到，並指向官方管道 |

### 已知限制

<details>
<summary><b>日文、英文提問的回答語言</b>：日英單語題已改善（20/20），三語合一按鈕仍有零星瑕疵</summary>

原本幾乎都得到中文（0/15）。把語言規則放到提示詞最前面，並在檢索結果之後再放一次，三處中文範例改成三語各一句後（提示詞 v5.4），日英單語題的正文語言正確率為 20/20（啟發式檢查，樣本小），三語合一按鈕為 14/15。仍有的瑕疵：三語按鈕問上海航線狀態時，會在日文狀態句後多印一句中文版（[FKB-009](docs/issues/FKB-009-answer-language-mismatch.md)；設計選項見 [`docs/multilingual-design-options.md`](docs/multilingual-design-options.md)）。

</details>

<details>
<summary><b>船名、艙等名稱、固定標籤與跨輪汙染</b>：已大幅改善（名稱錯誤 19/27 → 0/27）</summary>

船名、艙等名稱與固定標籤（來源、確認日期）原本不是回答語言，且前一輪對話會汙染本輪回答（例如問釜山卻先講上海暫停）。加入名稱對照與「只看最新一則」規則後（提示詞 v5.5.1），名稱錯誤由 19/27 降到 0/27，語言不一致由 16/27 降到 0/27（中文回歸 15/15）。三語合一按鈕仍有零星問題（缺來源網址 3/15、語言 1/15）。中文船名「PanStar Miracle號」「鑑真號」與上海日圓表的艙等譯名是本專案自擬的參考寫法，官方沒有公布（[FKB-014](docs/issues/FKB-014-names-labels-and-cross-turn-language.md)）。

</details>

<details>
<summary><b>「下一步問題建議」</b>：抽測 16 次，語言一致、全在範圍內、不重複</summary>

已在 Dify 開啟並使用自訂提示詞（限定知識庫涵蓋的主題、語言與回答一致）。用 `evaluation/run_suggest.py` 抽測；樣本小，詞彙偶有「航班」「船班」混用。

</details>

<details>
<summary><b>博多–釜山的資料需要定期更新</b></summary>

運航月曆只涵蓋 2026-11～2027-01。官網自相矛盾的項目（釜山出發的取消截止、報到截止、腳踏車等）寫出不一致並標示「請向公司確認」，不自行推算。

</details>

<details>
<summary><b>回答偶爾仍有小瑕疵</b></summary>

總覽題的暫停句不一定放第一句、多輪對話偶爾帶出上一輪的上海暫停句、日文答案偶發混入中文（逐項見 [FKB-015](docs/issues/FKB-015-west-japan-expansion-hakata-busan.md) 的 Known issues）。

</details>

<details>
<summary><b>免費層額度與暫時過載會影響測試</b></summary>

使用 Gemini 免費層，額度與暫時過載會影響測試；STG 與正式站共用同一把 key（[FKB-001](docs/issues/FKB-001-gemini-free-tier-quota.md)）。

</details>

## 問題處理狀態

| 狀態 | 數量 | 項目 |
|---|---|---|
| Done | 5 | FKB-002、003、004、012、015 |
| Mitigated（已有處置，樣本小） | 7 | FKB-001、007、008、009、010、013、014 |
| Open | 2 | FKB-006（模型比較）、011（測試工具限制） |
| In Progress | 1 | FKB-005（回答層測試） |

逐條紀錄見 [`docs/issues/README.md`](docs/issues/README.md)；數字幻覺的處理層級與實例見 [`docs/hallucination-mitigation-options.md`](docs/hallucination-mitigation-options.md)。

## 專案結構

<details>
<summary>展開目錄樹</summary>

```text
japan-ferry-kb/
├── README.md / README.ja.md
├── LICENSE（程式碼：MIT）、LICENSE-DOCS.md（文件與資料：CC BY 4.0）
├── knowledge/                      知識庫來源文件（持續更新）
│   ├── osaka-busan-panstar.md
│   ├── kansai-shanghai-shinganjin.md
│   ├── hakata-busan-camellia.md
│   ├── shimonoseki-busan-kampu.md
│   ├── overview-routes.md          航線總覽（讓「有哪些航線」這類問題能命中）
│   └── history/                    曾上傳並測試過的舊版本（對應測試紀錄）
├── chatbot/                        Dify 聊天流設定、系統提示詞（含版本）、開場問題、回答層測試題
│   ├── prompt/                     routes.yaml（各航線資料項）＋ template.txt → system.txt
│   └── guardrail/                  金額輸出驗證（程式碼節點的來源）
├── tools/                          build_prompt.py（產生提示詞）、dsl.py（檢查／貼上）、deploy_stg.py（匯入 STG）、check_repo.py
├── evaluation/
│   ├── questions.csv          測試題、預期行為與預期段落
│   ├── run_recall.py          呼叫 Dify 知識庫 API 跑召回測試
│   ├── score_run.py           自動評分與閾值掃描
│   ├── run_chat.py            呼叫聊天應用 API 跑回答層測試（可重複、限速；--smoke 為精簡版）
│   ├── smoke.txt              冒煙測試的題目編號
│   ├── score_chat.py          回答層規則檢查（金額溯源、禁用語、來源）
│   ├── chat_runs/             回答層每次測試一個資料夾
│   └── runs/                  每次測試一個資料夾（run-001 手動；run-002 起自動）
│       └── run-00X_日期/      config.json、results.csv、labeled_results.csv、summary.md
└── docs/
    ├── phase1-rag-audit-report.md  稽核與調校報告
    ├── dify-setup.md               Dify 設定與重現步驟
    ├── sources.md                  資料來源與查證紀錄
    ├── coverage-matrix.md          航線 × 主題的資料覆蓋盤點
    ├── hallucination-mitigation-options.md  數字幻覺的處理選項（含本專案實例）
    ├── multilingual-design-options.md       多語言設計選項
    ├── environments.md / ci-cd.md  STG／PROD 與分支、CI 與部署的運作方式
    ├── adding-a-route.md           新增航線的步驟
    ├── expansion/                  西日本擴充的調查筆記與上線操作單
    ├── issues/                     問題與改善紀錄（Jira 格式，FKB-001～）
    └── assets/
        ├── dify-flow.png              Dify 回答流程圖（一張完整圖，已標註編號）
        ├── threshold-calibration.png  閾值校準圖
        ├── retrieval-scores.png       第一輪（舊版文件）分數分佈
        ├── make_calibration_chart.py  由 run-002／003 產生校準圖
        └── make_retrieval_chart.py    由 run-001 產生第一輪圖
```

</details>

## 重現步驟

<details>
<summary>展開 7 個步驟</summary>

1. 依 [`docs/dify-setup.md`](docs/dify-setup.md) 設定模型供應商與知識庫（需自備 Gemini API key，**不要提交 key**）。
2. 上傳 `knowledge/` 底下的文件（四條航線加總覽，共 5 份）。
3. 用 [`evaluation/questions.csv`](evaluation/questions.csv) 在 Dify「召回測試」逐題檢查，或用 `evaluation/run_recall.py` 自動跑。
4. 依 [`chatbot/app-config.md`](chatbot/app-config.md) 建立聊天流，系統提示詞見 [`chatbot/system-prompt.md`](chatbot/system-prompt.md)；修改後要**按「發布更新」**，API 跑的是已發布版本。
5. 在 `.env` 設定 `DIFY_APP_API_KEY`（參考 `.env.example`），用 `python evaluation/run_chat.py` 與 `score_chat.py` 跑回答層測試（日常用 `--smoke`）。
6. 日常開發與上線流程（STG 測試 → 手動更新正式站）見 [`docs/environments.md`](docs/environments.md)；新增航線見 [`docs/adding-a-route.md`](docs/adding-a-route.md)。
7. 重畫圖表：`pip install matplotlib && python docs/assets/make_retrieval_chart.py`

</details>

## Roadmap

| 階段 | 內容 | 狀態 |
|---|---|---|
| Phase 1 | 知識庫、召回調校、聊天機器人與系統提示、基本評測 | **完成** |
| 西日本擴充 第 1 階段 | 博多–釜山（Camellia Line） | **完成**（2026-12-08 上線，[FKB-015](docs/issues/FKB-015-west-japan-expansion-hakata-busan.md)） |
| 西日本擴充 第 2 階段 | 下關–釜山（關釜渡輪） | **完成**（2026-12-25 上線，[FKB-016](docs/issues/FKB-016-west-japan-expansion-kampu-and-maintenance.md)；同一份文件記錄資料過期的維護方式） |
| Phase 2 | FastAPI 串接 Dify API、PostgreSQL、國內航線資料 | 未開始 |
| Phase 3 以後 | 工作流程自動化、人工審核、品質評測、部署 | 未規劃細節 |

## 資料聲明與授權

`knowledge/` 的內容是本專案從營運公司官方網站與公告**整理的摘要**，確認日期見各段落結尾。票價、班次與規定會變動，**可能已過期，不構成訂票或搭乘建議**，請以營運公司官方資訊為準。沒有官方依據的項目一律標示「未取得」，不補編。

授權：程式碼為 [MIT](LICENSE)；文件、知識文件與測試資料為 [CC BY 4.0](LICENSE-DOCS.md)（`knowledge/` 是官方資訊的整理摘要，原始內容的權利屬於各營運公司，見授權說明）。
