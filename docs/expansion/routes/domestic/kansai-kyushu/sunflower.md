# 商船三井さんふらわあ（https://www.ferry-sunflower.co.jp/）

確認日：2026-11-30（JST，除非另註）。

| 項目 | 內容 |
|---|---|
| 地區組 | 關西–九州組（kansai-kyushu） |
| 航線 | 3 條（首頁 https://www.ferry-sunflower.co.jp/ 所見）：大阪–別府、神戸–大分、大阪–志布志（鹿兒島）。首頁另有「首都圏↔北海道」連到另一個網站（本批不處理）。未見宮崎線。**網站未明示「所要時間」**（/time/ 頁無「所要」字樣）；僅有發著時刻：大阪發別府 19:05→翌 06:55（日–木）／20:05→翌 07:55（金・土）；別府發大阪 18:45→翌 06:35／19:20→翌 07:25（https://www.ferry-sunflower.co.jp/route/osaka-beppu/time/）。神戸–大分、大阪–志布志 /time/ 頁亦為 HTML 文字發著時刻（有多組時刻，未逐組抄錄）。 |
| 狀態 | **營運中**。首頁 2026-11-30 所見「全航路通常運航です」；各航線有「定期休航のご案內」標題區但當日無內容。2026-11-26 公告「【実施日決定】往復予約時の復路予約の取扱い変更について」（首頁新聞列）。 |
| 票價 | 有公開。幣別日圓。HTML 文字表（非圖片）。依出發日分 A–D 四級（特別日歸 E），按季度分表（2026 Oct–Dec、2027 Jan–Mar），客艙等級以「等級差額」加在基本運賃上；車輛依長度、特殊手荷物（單車、機車）另列；有 WEB 5% 折扣、來回折扣。另有燃油附加金表（「2027年1～3月」，頁面標示已含於運賃；大阪–別府頁另有 2027-01-01 起適用的燃油附加金表，見 https://www.ferry-sunflower.co.jp/route/osaka-beppu/fee/）。例：大阪–別府 2026 Oct–Dec A 級成人基本運賃 15,390（WebFetch 讀值，同上 URL）。神戸–大分、大阪–志布志 fee 頁 HTML 亦含「2027年1-3月」表（curl 見標題）。 |
| 時刻表 | 發著時刻為 HTML 文字（見上）；另有按月 PDF 配船表（/route/doc/schedule2026XX.pdf，2026-12 至 2027-06 等連結，另含 2026-11 修正版 schedule202611_2.pdf）。**PDF 內容未驗證**（本機無 pdftotext，未能判定有無文字層）。年末年始另有特別時刻（頁面註解中提及）。 |
| 其他可入知識庫的主題 | 取消與退款：https://www.ferry-sunflower.co.jp/faq/ 含「取消手數料」「払戻事務手数料」等段落（文字可讀，我只看到標題級）；寵物：FAQ 有「ペットについて」；報到時間：/time/ 頁文字（徒步 60 分鐘前、車輛 60 分鐘（旺季 90 分）、需協助或帶寵物 90 分、出港前 30 分截止，經 WebFetch 讀取）；各航線另有 /boarding/、/cabin/、/bath/、/restaurant/ 等頁（未開）；EV 充電、智慧乘船報到（首頁 Pickup，未開）。 |
| 語言 | 日、英、簡中、繁中、韓（首頁） |
| 抽取難度 | **中**。fee 與 time 皆為伺服器端 HTML 文字（易讀），但 (a) fee 表依季度×等級×燃油附加金分多張，需要小心對應期間；(b) 月別配船表在 PDF，內容未驗證；(c) 預約站為獨立站，未開。 |
| 授權與使用條件 | 已讀：https://www.ferry-sunflower.co.jp/other/terms.html（サイトのご利用にあたって）：內容著作權歸公司或原作者；「複製、公衆送信、改変、切除、お客様のウェブサイトへの転載等」依著作權法禁止，除個人使用或法律許可外需事前聯絡取得許可；無明文引用條款；**未提及 bot／爬取／robots**；存取即視為同意本規約；連結原則只准連到首頁、須標示「フェリーさんふらわあ」，禁止 frame 或深連結圖片／資料。未讀：/other/agreement.html（インターネット予約利用規約，連結存在）、運送約款、プライバシーポリシー（外部 https://www.sunflower.co.jp/privacy.html）。robots.txt：https://www.ferry-sunflower.co.jp/robots.txt 回 302（跟隨後得到 HTML 的「お探しのページが見つかりませんでした」頁），即**無有效 robots.txt**。**風險：須事前許可才可轉載；本專案「只引事實＋改寫＋來源 URL＋確認日」可行，不可整表複製。** |
| 驗證狀態 | [已開] 首頁、/route/osaka-beppu/time/、/route/kobe-oita/time/（curl 文字）、/route/osaka-shibushi/time/（curl 文字）、/route/osaka-beppu/fee/、kobe-oita 與 osaka-shibushi fee（僅 curl 標題級檢視）、/other/terms.html、/faq/（curl 標題級）。[未驗證] 月別 PDF 內容、/other/agreement.html、運送約款、宮崎線是否存在、各 /boarding/ 頁。 |
| 與前一份調查的差異 | 1. 前調查「/time/ 幾乎無價格字串（時刻疑為圖或動態）」：**不符**——時刻是 HTML 文字，可直接抽取（[與前一份調查不符]）。2. 前調查未提 robots：實測為 302 軟 404，無有效 robots.txt。3. 其餘（3 條航線、5 語言、2026-11-26 公告、全線正常）一致。 |
| 預估讀頁數與工時 | 約 3 航線 × (time＋fee＋boarding＋FAQ 共用) ≈ 12–15 頁／約 30–40 chunks（每航線約 11–14）。假設 PDF 不入庫：約 3 天＋1.5 天測試（每航線 1 天＋0.5 天基準）；若須轉錄 PDF 月別表另加 0.5–1 天。 |
