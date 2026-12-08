# PROD 上線操作單（博多–釜山，提示詞 v5.6.0）

由使用者手動操作 PROD；每一步做完勾選再做下一步。對應 `west-japan-phase1-release-checklist.md` §3。
上線用檔案已產生在桌面：`Dify_關西渡輪RAG\01_PROD\上線用（由repo產生，可刪）\20261208-1814_v5.6.0_stg_35f8740\`
（`知識庫文件\` 四份、`提示詞\system.txt`、`README.txt`）。

## 開始前
- [ ] PROD 的 LLM 與「下一步問題建議」都已是 Gemini 3.5 Flash Lite（已完成）。
- [ ] AI Studio 當日 3.5 Flash Lite 與 Embedding 用量還有餘裕（上傳知識庫會用 Embedding；發佈後抽問約 8 題）。
- [ ] 現在 PROD 的運作截圖或匯出 DSL 留一份（回滾時對照）。回滾用文字：`git show a9f9202:chatbot/kansai-ferry-guide.app.yaml`。

## A. 知識庫（先做；一次只傳一份）
分段設定（三份相同）：常規、分隔符 `\n\n`、最大 1500、重疊 50、高品質、gemini-embedding-2。Top K 4、閾值 0.71 不動。

- [ ] A1. 刪除 PROD 的舊 `overview-routes.md` → 上傳新版 → 等「嵌入已完成」
- [ ] A2. 刪除舊 `osaka-busan-panstar.md` → 上傳新版 → 等「嵌入已完成」
- [ ] A3. 新增 `hakata-busan-camellia.md` → 等「嵌入已完成」
- [ ] A4. `kansai-shanghai-shinganjin.md` 不用動（內容沒改）
- [ ] A5. 知識庫文件總數 4、每份狀態「可用」

## B. 提示詞
- [ ] B1. 開啟 `提示詞\system.txt`（或終端機 `python3 tools/dsl.py paste`），全選複製
- [ ] B2. PROD 的 LLM 節點 SYSTEM 欄：整段取代
- [ ] B3. 確認藍色「上下文」標籤還在，且只有一個；最後一段是「結尾固定句要另起一行…」
- [ ] B4. 先不要發佈（先把 C 也改完，一起發佈）

## C. 固定文字（STG 已是這些文字）
- [ ] C1. 功能 → 對話開場白（不要加「For example:」之類的字，那是 Dify 自己加的）：

```text
你好！我是「西日本出發國際渡輪」資訊助理，可以回答大阪—釜山（Pan Star）、大阪／神戶—上海（鑑真号）與博多—釜山（Camellia Line）的票價、取消、行李、證件等問題。資料整理自官方網站，可能已過期，請以官方最新公告為準。

Hi! I answer questions about the Osaka–Busan (Pan Star), Osaka/Kobe–Shanghai (Jianzhen) and Hakata–Busan (Camellia Line) ferries: fares, cancellation, luggage and documents. The information comes from the official websites and may be out of date; please check the latest official notices.

こんにちは！大阪―釜山（パンスター）、大阪／神戸―上海（鑑真号）、博多―釜山（カメリアライン）の運賃、取消、手荷物、必要書類などにお答えします。情報は公式サイトをもとにしており、最新でない場合があります。公式の最新情報をご確認ください。
```

- [ ] C2. 開場問題：前 5 個維持不動，新增第 6 個（逐字貼上，一行）：

```text
博多到釜山船票多少錢？ How much is a ferry ticket from Hakata to Busan? 博多から釜山までのフェリー運賃はいくらですか？
```

- [ ] C3. 「直接回覆 2」節點內容整段取代：

```text
知識庫目前沒有這項資料。本助手只涵蓋大阪—釜山（Pan Star）、大阪／神戶—上海（鑑真号）與博多—釜山（Camellia Line）三條國際航線，請查詢官方網站或洽詢船公司。
可以試著問：「從大阪搭船可以去哪些地方？」「大阪到釜山船票多少錢？」「上海航線現在有開嗎？」

This information is currently not available in our knowledge base. This assistant only covers the three international routes: Osaka–Busan (Pan Star), Osaka/Kobe–Shanghai (Jianzhen) and Hakata–Busan (Camellia Line). Please refer to the official website or contact the shipping company for further information.
You can try asking: "What ferry routes are available from Osaka?" "How much is a ferry ticket from Osaka to Busan?" "Is the Shanghai ferry running now?"

現在、ナレッジベースには該当する情報がありません。本アシスタントは、大阪―釜山（Pan Star）、大阪／神戸―上海（鑑真号）、博多―釜山（Camellia Line）の3つの国際航路のみを対象としています。公式ウェブサイトをご確認いただくか、船会社までお問い合わせください。
例えば「関西発の国際フェリーはどこへ行きますか」「大阪から釜山までのフェリー運賃はいくらですか？」のように聞いてみてください。
```

- [ ] C4. App 說明（描述）：

```text
[EN] Unofficial Q&A for international ferries from West Japan: Osaka–Busan, Osaka/Kobe–Shanghai, Hakata–Busan. Answers only from official-source knowledge base, with source and date. No booking or live info.

[JA] 西日本発国際フェリー（大阪—釜山、大阪／神戸—上海、博多—釜山）の非公式Q&A。公式情報のナレッジベースのみで回答し、出典と確認日を併記。予約・運航のリアルタイム確認は不可。

[中文] 西日本出發國際渡輪（大阪—釜山、大阪／神戶—上海、博多—釜山）非官方問答。僅依官方資料知識庫回答，附來源與日期。不能訂票、不查即時資訊。
```

## D. 發佈與抽問
- [ ] D1. 發佈（公開網址不變）
- [ ] D2. 抽問，**只問這 8 題**，每題一次，貼回給我看：
  1. 博多到釜山船票多少錢？（中文）
  2. 博多から釜山までの運賃は？（日文）
  3. How much is the Hakata–Busan ferry? （英文）
  4. 大阪到釜山船票多少錢？（確認舊航線沒壞，金額是 ₩）
  5. 上海航線現在有開嗎？（第一句要是暫停說明）
  6. 釜山的取消費怎麼算？（兩條釜山航線都要標明）
  7. 西日本有哪些國際渡輪航線？
  8. 下關到釜山的船怎麼搭？（應回「沒有這項資料」）
- [ ] D3. 點開場問題第 6 個按鈕，確認回答是日圓票價（¥）
- [ ] D4. 判斷：金額錯誤、語言錯亂、大阪–釜山或上海題退步 → 立即回滾（提示詞版本歷史還原、知識庫換回舊檔、固定文字還原），再回 STG 排查

## E. 收尾（我來做，你在合併前確認）
- [ ] E1. 我更新公開文件的範圍說明（README、coverage-matrix、app-config、opening-questions）與 issue 紀錄，推到 `stg`
- [ ] E2. 你同意後，開 PR `stg` → `main`，CI 綠燈後合併
- [ ] E3. 你重新匯出 PROD 的 DSL 給我，我跑 `tools/dsl.py check --dsl` 確認 PROD 與 repo 一致
- [ ] E4. 刪除桌面的 `上線用（由repo產生，可刪）` 與 STG 舊匯入資料夾
