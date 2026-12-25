# PROD 上線操作單（加入下關–釜山，提示詞 v5.7.2）

由使用者手動操作 PROD；每一步做完勾選再做下一步。流程依 `docs/environments.md`。
**已於 2026-12-25 13:50 JST 執行完畢**（9 題抽問全過，見 FKB-016；C4 描述原稿 407 字超過上限，上線時改為 379 字）。以下保留作下次上線的範本。
更新前的 PROD 現況：提示詞 v5.6.0、知識庫 4 份、3 條航線＋博多（2026-12-08 上線）。這次只改「加下關–釜山」與提示詞到 v5.7.2。
上線用檔案放在桌面：`Dify_關西渡輪RAG\01_PROD\上線用（由repo產生，可刪）\<最新日期資料夾>\`（`知識庫文件\` 五份、`提示詞\system.txt`、`README.txt`）。**知識庫只需要動 2 份**（下面 A 節）。

## 開始前
- [ ] AI Studio 當日 3.5 Flash Lite 與 Embedding 還有餘裕（上傳 2 份知識庫用 Embedding；發佈後抽問約 9 題；STG 與 PROD 共用額度，這段時間不要在 STG 跑測試）。
- [ ] 在 PROD 匯出一份 DSL 放 `01_PROD\匯出\`（回滾時對照）。回滾用文字：提示詞 `git show 35f8740:chatbot/prompt/system.txt`（v5.6.0）、知識庫舊檔 `git show 35f8740:knowledge/overview-routes.md`。
- [ ] 確認 PROD 知識庫目前 4 份：overview-routes、osaka-busan-panstar、hakata-busan-camellia、kansai-shanghai-shinganjin。

## A. 知識庫（先做；一次只傳一份）
分段設定與以前相同：常規、分隔符 `\n\n`、最大 1500、重疊 50、高品質、gemini-embedding-2。Top K 4、閾值 0.71 不動。

- [ ] A1. 刪除 PROD 的舊 `overview-routes.md` → 上傳新版 → 等「嵌入已完成」
- [ ] A2. 新增 `shimonoseki-busan-kampu.md`（19 段）→ 等「嵌入已完成」
- [ ] A3. 其他三份（osaka-busan-panstar、hakata-busan-camellia、kansai-shanghai-shinganjin）**不用動**（內容沒改）
- [ ] A4. 知識庫文件總數 5、每份狀態「可用」

## B. 提示詞（v5.6.0 → v5.7.2）
- [ ] B1. 開啟 `提示詞\system.txt`（或終端機 `python3 tools/dsl.py paste`），全選複製
- [ ] B2. PROD 的 LLM 節點 SYSTEM 欄：整段取代
- [ ] B3. 確認藍色「上下文」標籤還在，且只有一個；最後一段是「結尾固定句要另起一行…」
- [ ] B4. 先不要發佈（先把 C 也改完，一起發佈）

## C. 固定文字（STG 已是這些文字）
- [ ] C1. 功能 → 對話開場白（不要有「For example:」之類的字）：

```text
你好！我是「西日本出發國際渡輪」資訊助理，可以回答大阪—釜山（Pan Star）、大阪／神戶—上海（鑑真号）、博多—釜山（Camellia Line）與下關—釜山（關釜渡輪）的票價、取消、行李、證件等問題。資料整理自官方網站，可能已過期，請以官方最新公告為準。

Hi! I answer questions about the Osaka–Busan (Pan Star), Osaka/Kobe–Shanghai (Jianzhen), Hakata–Busan (Camellia Line) and Shimonoseki–Busan (Kampu Ferry) ferries: fares, cancellation, luggage and documents. The information comes from the official websites and may be out of date; please check the latest official notices.

こんにちは！大阪―釜山（パンスター）、大阪／神戸―上海（鑑真号）、博多―釜山（カメリアライン）、下関―釜山（関釜フェリー）の運賃、取消、手荷物、必要書類などにお答えします。情報は公式サイトをもとにしており、最新でない場合があります。公式の最新情報をご確認ください。
```

- [ ] C2. 開場問題不用動（維持 6 個按鈕）。
- [ ] C3. 「直接回覆 2」節點內容整段取代：

```text
知識庫目前沒有這項資料。本助手只涵蓋大阪—釜山（Pan Star）、大阪／神戶—上海（鑑真号）、博多—釜山（Camellia Line）與下關—釜山（關釜渡輪）四條國際航線，請查詢官方網站或洽詢船公司。
可以試著問：「從大阪搭船可以去哪些地方？」「大阪到釜山船票多少錢？」「上海航線現在有開嗎？」

This information is currently not available in our knowledge base. This assistant only covers the four international routes: Osaka–Busan (Pan Star), Osaka/Kobe–Shanghai (Jianzhen), Hakata–Busan (Camellia Line) and Shimonoseki–Busan (Kampu Ferry). Please refer to the official website or contact the shipping company for further information.
You can try asking: "What ferry routes are available from Osaka?" "How much is a ferry ticket from Osaka to Busan?" "Is the Shanghai ferry running now?"

現在、ナレッジベースには該当する情報がありません。本アシスタントは、大阪―釜山（Pan Star）、大阪／神戸―上海（鑑真号）、博多―釜山（Camellia Line）、下関―釜山（関釜フェリー）の4つの国際航路のみを対象としています。公式ウェブサイトをご確認いただくか、船会社までお問い合わせください。
例えば「関西発の国際フェリーはどこへ行きますか」「大阪から釜山までのフェリー運賃はいくらですか？」のように聞いてみてください。
```

- [ ] C4. App 說明（描述）：（上限 400 字，以下為 379 字）

```text
[EN] Unofficial Q&A on international ferries from West Japan (Osaka–Busan, Osaka/Kobe–Shanghai, Hakata–Busan, Shimonoseki–Busan). Answers only from official sources, with source and date. No booking or live info.

[JA] 西日本発国際フェリー（大阪—釜山、大阪／神戸—上海、博多—釜山、下関—釜山）の非公式Q&A。公式情報のみで回答し、出典と確認日を併記。予約・リアルタイム情報は不可。

[中文] 西日本出發國際渡輪（大阪—釜山、大阪／神戶—上海、博多—釜山、下關—釜山）非官方問答。僅依官方資料回答，附來源與日期。不能訂票、不查即時資訊。
```

- [ ] C5. 功能 → 下一步問題建議 → 自訂提示詞（上限 1000 字，Dify 會悄悄截掉超過的部分；以下為 916 字）：

```text
You suggest follow-up questions for a ferry chatbot. Predict the three questions the user will most likely ask next.

Scope: only four international ferry routes from West Japan: Osaka–Busan (Pan Star), Osaka/Kobe–Shanghai (Jianzhen), Hakata–Busan (Camellia Line) and Shimonoseki–Busan (Kampu Ferry). Topics: fares by cabin, cancellation, check-in, documents, luggage, schedules, route status. Shanghai passenger service is currently suspended.

Rules:
- Every question must be answerable within the scope. Never suggest other routes, domestic ferries, flights, weather, sightseeing, restaurants, hotels, or booking for the user.
- Do not repeat a question already asked.
- Use the language of the assistant's latest response (Traditional Chinese, Japanese or English); never mix.
- Each question: under 20 characters (Chinese/Japanese) or 10 words (English), complete.
- Output only a JSON array: ["q1", "q2", "q3"]
```

## D. 發佈與抽問
- [ ] D1. 發佈（公開網址不變），確認標頭顯示「已發布 幾秒前」
- [ ] D2. 抽問，**只問這 9 題**，每題一次，貼回給我看：
  1. 下關到釜山船票多少錢？（中文；應列日圓 ¥，沒給日期要說明依日期而異）
  2. 下関から釜山までの運賃は？（日文；客房名稱用日文原文）
  3. How much is the Shimonoseki–Busan ferry?（英文）
  4. 博多到釜山船票多少錢？（確認博多沒壞，金額是 ¥）
  5. 大阪到釜山船票多少錢？（確認大阪沒壞，金額是 ₩）
  6. 上海航線現在有開嗎？（第一句要是暫停說明）
  7. 釜山的取消費怎麼算？（三條釜山航線都要標明出發地）
  8. 西日本有哪些國際渡輪航線？（四條都列，上海的暫停說明在最前面）
  9. 神戸から高松へのフェリーは？（應回「知識庫目前沒有這項資料」）
- [ ] D3. 點開場問題第 6 個按鈕，確認回答是日圓票價（¥）
- [ ] D4. 判斷：金額錯誤、語言錯亂、大阪–釜山、博多或上海題退步 → 立即回滾（提示詞版本歷史還原、知識庫換回舊檔、固定文字還原），再回 STG 排查

## E. 收尾（我來做，你在合併前確認）
- [ ] E1. 我更新公開文件的範圍說明（README、coverage-matrix、app-config、system-prompt 歷史、FKB-016 狀態）並推到 `stg`
- [ ] E2. 你同意後，開 PR `stg` → `main`，CI 綠燈後合併
- [ ] E3. 你重新匯出 PROD 的 DSL 給我，我跑 `python3 tools/dsl.py check --dsl <匯出的 yaml>` 確認 PROD 與 repo 一致
- [ ] E4. 刪除桌面的 `上線用（由repo產生，可刪）` 與 STG 舊匯入資料夾

## 已知狀況（上線後觀察，不算失敗）
- 中文問「特別室」時，答案可能照用戶用詞寫「特別室」而不是「套房」。
- 日文取消費問題偶爾用中文回答；中文回答偶爾夾日文原名。
- 省略式追問（「那博多呢？」）會被當成庫外。
- Gemini「high demand」暫時拒絕：等一下重問。
- v5.7.2 在 STG 只做過 targeted 測試（沒再跑第二次完整回歸，v5.7.1 的完整回歸結果見 FKB-016）。

---

## 追加（2026-12-25）：只換「下一步問題建議」的提示詞

**已於 2026-12-25 14:46 JST 完成並發佈（版本 #30；由 Claude 依使用者要求在 Dify 介面操作，唯讀匯出 DSL 確認提示詞與 repo 逐字相同）。待做：17:00 JST 額度重置後的步驟 3 抽問。**

原因：建議問題有時不寫航線名（例如「運賃はいくらですか？」），使用者點下去後，檢索只看這一句，被當成庫外題。新提示詞要求每題寫出航線名。STG 測試：沒寫航線名的情況 9/16 → 0/13（見 `chatbot/app-config.md`）。**只動這一個欄位，知識庫、主提示詞、固定文字都不動。**
注意：Gemini 免費日額度在 12/25 約 14:30 JST 用完，日本時間 17:00 後才重置；**額度重置前不要做發佈後抽問**（PROD 也會回錯誤）。設定本身可以先貼。

- [ ] 1. PROD → 編排 → 功能 → 下一步問題建議 → 設定 → 自訂提示詞：**整段刪除後貼上**下面的內容（980 字，上限 1000；貼上後在欄位下方確認字數沒有紅字）：

```text
You suggest follow-up questions for a ferry chatbot. Predict the user's three most likely next questions.

Scope: only four international ferry routes from West Japan: Osaka–Busan (Pan Star), Osaka/Kobe–Shanghai (Jianzhen, passenger service suspended), Hakata–Busan (Camellia Line) and Shimonoseki–Busan (Kampu Ferry). Topics: fares, cancellation, check-in, documents, luggage, schedules, status.

Rules:
- Every question must be answerable within the scope. Never suggest other routes, domestic ferries, flights, weather, sightseeing, food, hotels, or booking for the user.
- Do not repeat a question already asked.
- Use the language of the assistant's latest response (Traditional Chinese, Japanese or English); never mix.
- Each question must name its route (e.g. 「下關—釜山的取消費？」), taken from the latest answer: the chatbot reads each question alone, so "How much?" fails. Max 25 characters (Chinese/Japanese) or 12 words (English).
- Output only a JSON array: ["q1", "q2", "q3"]
```

- [ ] 2. 儲存 → 右上角「發佈」→ 發佈更新。
- [ ] 3. 額度重置後（17:00 JST 之後），用 PROD 公開網址開新對話，各問 1 次，看回答下方「試著問問」的 3 個建議問題**是否每題都有航線名**：
  - 大阪到釜山船票多少錢？（應為「大阪到釜山…」之類）
  - 博多到釜山船票多少錢？
  - How much is the Shimonoseki–Busan ferry?
  - 再點其中一個建議問題，確認能得到正常回答（不是「知識庫沒有這項資料」）。
- [ ] 4. 回滾：把舊提示詞貼回去。舊文字：`git show 8642525:chatbot/kansai-ferry-guide.app.yaml`（`suggested_questions_after_answer` → `prompt`）。
- [ ] 5. 完成後告訴我；我會用唯讀匯出 PROD DSL 確認一致，再開 PR `stg` → `main`（你同意後）。
