# 西日本擴充 第 1 階段（博多–釜山）上線檢查清單

建立：2026-12-01 JST。**本檔不提交**（`docs/expansion/` 等 CI/CD 完成、使用者說可以之後才提交）。
範圍：第 1 階段只含 博多–釜山（Camellia Line／New Camellia）。下關–釜山（關釜渡輪）與名門大洋之後另做。
原則：**PROD 只由使用者手動更新**；自動化只寫 STG；提交時只列指定路徑，不用 `git add -A`；使用者說提交才提交。

---

## 0. 目前狀態

**2026-12-08：已上線 PROD**（提示詞 v5.6.0、知識庫 4 份、第 6 個按鈕；PROD 抽問 9 題結果見 `docs/issues/FKB-015-west-japan-expansion-hakata-busan.md`）。下方是 2026-12-01 夜的紀錄，保留作歷史。

### （歷史）2026-12-01 夜

| 項目 | 狀態 |
|---|---|
| PROD | 提示詞 v5.5.1，**LLM 暫時降級為 Gemini 3.1 Flash Lite**（Gemini 3.5 Flash Lite 日額度 500 次用爆，STG 與 PROD 共用金鑰）。抽問 4 題正常 |
| STG | 已部署新提示詞／DSL（開場白、描述、直接回覆 2）。STG 知識庫已有 博多、改名後的大阪–釜山、總覽（標題已改，內文含博多）。**博多文件之後又改了兩處（長網址、ターミナル→碼頭），STG 上是舊版** |
| 檢索測試（STG 知識庫，閾值關閉） | 47 題：Hit rate 1.0、MRR 0.917；0.71 下應為空的題都為空；唯一損失是 Q27（0.6866，加入博多前就是 0.6983，FKB-012 已接受） |
| 回答層回歸 | **未完成**：stg-010-full 跑到 H8 #1（130／174）因 Gemini 日額度停止；stg-011-multiturn 只有 2 列。需補跑 |
| 程式／文件 | 全部在工作區，**未提交**（見 §2） |

---

## 1. 上線前條件（全部打勾才可上 PROD）

### 1.1 額度與環境
- [ ] STG 有獨立的 Gemini 額度（另開 AI Studio 專案＋Dify 新增授權，或等額度重置）。測試不得再吃 PROD 的額度。
- [ ] PROD 已換回 Gemini 3.5 Flash Lite，且在換回後抽問確認正常。
- [ ] 本次測試前確認當日剩餘額度：完整回歸約 220 次以上請求（主題庫 58 題×3 ＋ 多輪 15 題×3 含前置輪），分批跑。

### 1.2 STG 知識庫與資料
- [ ] **STG 的對話開場白要手動改**：`deploy_stg.py` 匯入不會更新 `features.opening_statement`（2026-12-01 實測：描述、直接回覆 2、提示詞有更新，開場白仍是舊文字）。在 STG 的「功能」→「對話開場白」貼上 DSL 裡的新文字（PROD 上線時同樣手動）。
- [ ] 把最新版 `hakata-busan-camellia.md` 再上傳 STG（含長網址移除、ターミナル→碼頭）；上傳前先刪舊版、重設分段（`\n\n`／1500／重疊 50／高品質／gemini-embedding-2）。
- [ ] 重跑檢索測試（`run_recall.py --runs-filter ""`，STG 預設）：Hit rate 仍 1.0，0.71 下應為空的題仍為空（Q47 最高分 0.7085，只差 0.0015，需確認）。
- [ ] 博多資料的未解決項目已決定如何呈現：釜山出發取消截止時間、報到截止衝突、腳踏車衝突、寵物現況、電動車／法人車輛限制，全部維持「請向公司確認」，不自行推算（見 `routes/international/camellia-data-cleaning.md`）。
- [ ] 博多月曆（`運航月曆與臨時便`）只涵蓋 2026-11～2027-01；**上線日若已超過該範圍，先更新**。

### 1.3 回答層回歸（STG）
- [ ] 補跑 stg-010（H8 之後）與 stg-011（多輪全部），3 次重複。
- [ ] 重測總覽題 A30–A34：上海暫停狀態在前 120 字的比例（目前 3/15→12/15，要確認是否真的退步；對照基準是 11-22 舊版，不同版本）。若退步，調整 `overview-routes.md` 開頭或規則 3 的措辭，再重測。
- [ ] 舊題不退步：A1–A29、N1–N3、M1–M6 的違規次數不高於 v5.5.1 基準（語言不一致約 1–4／16、船名約 0–1／16 為舊水準）。
- [ ] 博多：H1–H22、M7–M12 無 `₩`、無憑空金額（numeric_grounding）、艙等譯名正確、`currency_ok` 全 ok。
- [ ] 兩條釜山航線的歧義問法（A4、H20–H22「釜山…」）：回答兩條都標明（`list_both_busan_routes_with_labels`，人工讀）。
- [ ] 日文回答的字形混用（「幼兒」「團體」）：決定是否在提示詞或文件處理（現列為觀察項）。

### 1.4 文件與版本
- [ ] `chatbot/prompt/VERSION` 升版（建議 v5.6.0）；`chatbot/system-prompt.md` 變更表新增一列；新增快照 `chatbot/system-prompt-v5.6.0.md`（比照 `system-prompt-v5.5.1.md`）。
- [ ] 已刪除或重新命名的舊快照（`system-prompt-v5.5.1.md`）的連結一併更新。
- [ ] 公開文件的範圍文字：`README.md`（標題「關西出發國際渡輪」、第 33 行「只做這兩條國際航線」）、`docs/coverage-matrix.md`、`chatbot/app-config.md`、`chatbot/opening-questions.md`（開場白與開場問題）。
- [ ] 開場問題新增博多的按鈕：問題必須是 `test-conversations.csv` 裡已測過、字句完全一致的題目（規則見 `chatbot/opening-questions.md`）。
- [ ] 新增一份 issue 或變更紀錄（例如 FKB-0xx：西日本擴充、名稱衝突、閾值、額度），含 STG 測試結果。
- [ ] `python3 tools/build_prompt.py --check`、`python3 tools/dsl.py check`、`python3 tools/check_repo.py` 全過（CI 同樣會跑）。

---

## 2. 變更檔案與建議提交分組（只列路徑；不要 `git add -A`）

目前工作區的變更（`git status`，已排除測試結果資料夾與原始頁面）：

**A. 提示詞與路線登錄（建議 commit 1）**
- `chatbot/prompt/routes.yaml`（改名、新增 hakata-busan、規則 3-2、`operator_order: 3`）
- `chatbot/prompt/template.txt`（助理名稱「西日本出發國際渡輪」）
- `chatbot/prompt/system.txt`（產生物）
- `chatbot/prompt/VERSION`、`chatbot/system-prompt.md`、`chatbot/system-prompt-v5.6.0.md`（升版時新增／修改）
- `chatbot/kansai-ferry-guide.app.yaml`（`dsl.py build` 後；開場白、描述、直接回覆 2 已手動改過）

**B. 知識庫（建議 commit 2）**
- `knowledge/hakata-busan-camellia.md`（新）
- `knowledge/osaka-busan-panstar.md`（16 個段落標題「釜山航線｜」→「大阪–釜山航線｜」）
- `knowledge/overview-routes.md`（三條航線、新增博多列）

**C. 測試與評分（建議 commit 3）**
- `chatbot/test-conversations.csv`（A4 預期改；新增 A36、H1–H22）
- `chatbot/test-multiturn.csv`（新增 M7–M12）
- `evaluation/questions.csv`（Q20 改為應命中博多；Q27–Q32 預期改「總覽｜」；新增 Q33–Q47）
- `evaluation/score_chat.py`（博多名稱／艙等、`currency_ok`、`LIST_ROUTES`）
- `evaluation/run_recall.py`（預設查 STG 知識庫）
- `.env.example`（`DIFY_STG_KB_API_KEY`、`DIFY_STG_DATASET_ID`；**只放空白欄位，不放值**）

**D. 文件（建議 commit 4，在 CI/CD 完成、使用者同意後）**
- `docs/adding-a-route.md`（地名衝突時先改名的步驟）
- `docs/expansion/**`（調查資料、清洗紀錄、本檢查清單；`raw/`（未驗證的原始資料）**不放**，使用者 2026-12-01 決定：等 CI/CD 做完再決定）
- 公開文件的範圍文字（見 §1.4）

**E. 測試結果（只收有代表性的；建議最後一個 commit）**
- `evaluation/runs/stg-recall-002_2026-12-01/`（總覽標題修改後的檢索）；`stg-recall-001`、`stg-recall-probe` 視需要
- `evaluation/chat_runs/` 下：補跑完成後的 `stg-010-full`、`stg-011-multiturn`、`prod-emergency-3-1-lite`（降級抽問）；此前未提交的 abab-*、ab-*、stg-003..009、verify-v551-regen 是否提交另決定
- 結果資料夾不可覆蓋；不含任何金鑰（檢查：`tools/check_repo.py`）

**提交規則**：英文在前、`---` 後接日文；不加 Co-Authored-By／Claude-Session 行；先推 `stg`；`.env` 永不提交。

---

## 3. PROD 手動上線步驟（由使用者操作）

上線順序有依賴：**知識庫先於提示詞**（提示詞說涵蓋三條航線，知識庫沒資料會答「沒有資料」）。每一步做完先確認再做下一步。

1. **模型**：PROD 的 LLM 節點換回 Gemini 3.5 Flash Lite（若尚未換）。
2. **知識庫（PROD）**：依序處理三份，一次一份（免費方案限制）：
   1. `overview-routes.md`：刪舊、上傳新、等「嵌入已完成」。
   2. `osaka-busan-panstar.md`：刪舊、上傳新（標題改名）。
   3. `hakata-busan-camellia.md`：新增。
   - 分段設定：常規、`\n\n`、1500、重疊 50、高品質、gemini-embedding-2；Top K 4、閾值 **0.71**（維持）。
   - 檔案來源：`python3 tools/prepare_stg_import.py "<桌面 02_STG 資料夾>"` 產生的 `知識庫文件/`。
3. **提示詞**：`python3 tools/dsl.py paste` 的輸出整塊貼進 LLM 節點的 SYSTEM 欄（不用 DSL 匯入）；確認藍色「上下文」標籤還在。
4. **固定文字**（手動改）：對話開場白、開場問題（含博多的新按鈕）、「直接回覆 2」、app 描述。文字以 `chatbot/kansai-ferry-guide.app.yaml` 為準。
5. **發佈**（公開網址 `udify.app/chat/…` 不變）。
6. **發佈後抽問**（約 6–8 題，不要多）：博多票價（中／日／英各一）、大阪–釜山票價、上海狀態、「釜山的取消費怎麼算？」（兩條航線歧義）、「西日本有哪些國際渡輪航線？」、一題庫外題（例如下關到釜山）。
7. **合併**：PR `stg` → `main`（CI 綠燈），讓 `main` 等於 PROD；重新匯出 DSL 並跑 `python3 tools/dsl.py check --dsl <匯出檔>` 確認 PROD 與 repo 一致。

---

## 4. 回滾方案

- **提示詞**：在 Dify 版本歷史還原到上一版（v5.5.1）；repo 側 `chatbot/system-prompt-v5.5.1.md` 保有完整文字，可用 `git show a9f9202:chatbot/prompt/system.txt` 取回。
- **知識庫**：重新上傳舊版三份（取自 git 歷史：`git show a9f9202:knowledge/<檔名>`）；刪除 `hakata-busan-camellia.md`。
- **固定文字**：開場白、直接回覆 2、描述還原為舊文字（取自 `git show a9f9202:chatbot/kansai-ferry-guide.app.yaml`）。
- 回滾判斷：發佈後抽問出現金額錯誤、語言錯亂、大阪–釜山或上海題退步，立即回滾，再回 STG 排查。

---

## 5. 已知問題與待決

| 項目 | 說明 | 處理 |
|---|---|---|
| Gemini 日額度 | 免費額度 3.5 Flash Lite 500 次／日、3.8 Flash 20 次／日（next-step suggestions 用）、Embedding 1,000 次／日；STG／PROD 共用 | STG 獨立金鑰；測試分批；檢查 3.8 Flash 是否該換 |
| Q27 大阪からどこまでいけますか | 檢索 0.6866（<0.71），回「知識庫沒有這項資料」＋範例問題 | FKB-012 已接受，不為單題過度調整 |
| Q47 下關→釜山 | 不相關最高 0.7085，距閾值僅 0.0015；與博多段落近似 | 靠提示詞擋（A36）；第二條西日本航線加入時重做 |
| 總覽題暫停狀態位置 | v5.6.0（STG #14）A30–A34 暫停句放第一句 11/15（舊版 3/15、第一版修改後 12/15）；沒放第一句時，暫停資訊仍寫在上海那一條，沒有說可以訂票 | 已接受，上線後觀察；不再為此加規則 |
| 多輪帶入暫停句 | M4（前置輪問上海、本輪問大阪–釜山證件）3 次中 1 次仍先講上海暫停 | 已接受（模型被前一輪帶著走），上線後觀察 |
| 日文總覽題偶發出包 | A34 兩次：結尾句變英文且無來源／日文答案夾中文公司名；A30 中文船名偶爾重複成「PanStar Miracle Miracle 號」 | 已接受，觀察 |
| STG 請求偶發失敗 | Gemini 回「High demand」HTTP 400（暫時過載） | 非內容問題，重跑即可 |
| 規則 10-1 沒遵守 | 中文票價題沒問來回卻附來回（PROD 3.1 Flash Lite 抽問 A1） | 觀察；規則 3-2 已對博多寫明不列來回 |
| 公司名用日文寫法 | 中文回答寫「日中国際フェリー」（A2；3.5 與 3.1 都出現過） | 既有問題（FKB-014 延伸），觀察 |
| 日文回答字形混用 | 「幼兒」「團體」沿用繁中字形 | 觀察，必要時文件加日文原文 |
| 博多資料未解決項 | 釜山出發取消截止、報到截止衝突、腳踏車衝突、寵物現況、電動車限制、New Camellia 2026 年狀況 | 維持「請向公司確認」；可電話 092-262-2323（平日 9:00–17:00）確認 |
| 月曆需定期更新 | 時刻表月曆是圖片（無文字層），每月更新 | 上線後建立更新流程（每月一次） |
| 提示詞位置 | 規則 3-2 放在 3-1 旁（編號暫取） | 重整規則編號時一併處理（會改變提示詞，需重測） |

---

## 6. 決策紀錄（使用者）

- 2026-11-30：從博多–釜山開始；資料先清洗再實作；知識庫資料要完善才實作。
- 2026-12-01：既有「釜山航線」改名「大阪–釜山航線」。
- 2026-12-01：票價表與取消費表維持整表轉錄；不加版權聲明（公開資料）。
- 2026-12-01：閾值維持 0.71（選 A：不降閾值，不為 Q27 調整）。
- 2026-12-01：PROD 因額度用爆暫時降級為 Gemini 3.1 Flash Lite（應急）。
- 2026-12-01：`docs/expansion/raw/` 不放進公開版本，是否公開等 CI/CD 做完再決定。
- 擴展相關變更等 CI/CD 完成後再提交；`docs/expansion/` 不提前提交。
