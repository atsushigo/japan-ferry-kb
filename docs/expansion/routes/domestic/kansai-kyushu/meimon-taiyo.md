# 名門大洋フェリー（https://www.cityline.co.jp/）

確認日：2026-11-30（JST）。

| 項目 | 內容 |
|---|---|
| 地區組 | 關西–九州組（kansai-kyushu） |
| 航線 | 1 條：大阪南港–新門司（北九州）。首頁**未載所要時間**；/route/ 的路線圖為圖片，時刻取自圖片 alt 文字：①17:00→翌 05:30、②19:50→翌 08:30；1/1・1/2 大阪南港發第 1 班 18:30→翌 07:00（https://www.cityline.co.jp/route/，WebFetch 讀值；所要時間為由時刻推算約 12h30／12h40，網站未明示）。 |
| 狀態 | **營運中，部分班次將停航**。首頁 2026-11-30 09:00「11月30日は通常運航です。」；/ship-stat/ 載 11月30日 4 班全為「通常運航」（頁面無年份）。2026-11-02 公告 https://www.cityline.co.jp/archives/8501 ：因船舶法定檢查，17:00 發班部分停航——フェリーきたきゅうしゅうⅡ 2027-01-08～2027-01-21、フェリーおおさかⅡ 2027-02-14～2027-02-27。 |
| 票價 | 有公開。https://www.cityline.co.jp/fare/ ：HTML 文字表（無幣別標示，推定日圓；含消費稅與燃油調整金）；按月（2026-11、2026-12、2027-01）分表，A/B/C 三期，**期別對應日曆為圖片**；等級依船不同（Suite、Deluxe、First A/J/B/S、Private S、Tourist、Economy 等）；車輛依長度；行李 550/件（頁面所見）。例：Suite A 期 11 月 23,760／12 月 23,320／1 月 23,870。部分說明（車長概念、無人車規則）為 PDF，未讀。**已公告改定**：2026-10-30 公告 https://www.cityline.co.jp/archives/9917 ——2027-01-01 起新增「燃油價格變動調整金」（乘客 1,870、6m 未滿非乘客車輛 7,480 等；表格擷取不清，須回官網核對）；同時「中東情勢」補助若變更，運賃可能修正。 |
| 時刻表 | 時刻只在圖片 alt／路線圖，**無獨立 HTML 時刻表**；月別營運表為 PDF（2026-11～2027-02），**PDF 內容未驗證**。到達規定為文字（車輛 A/B 期 60 分、C 期 90 分前；徒步 30 分前；須協助者 90 分前）。期別 A/B/C 的日期定義在圖片或 PDF，未見文字。 |
| 其他可入知識庫的主題 | /archives/faq（FAQ 6 則，文字可讀：WEB 取消即時反映空位、車輛分開乘船需各自 QR、身障折扣出示證件；取消手續費須看另頁「払戻手数料」）、/beginner/flow（乘船流程，未開）、/fare/discount、/fare/rebate、/terminal/osaka、/terminal/kyushu、/provision/（運送約款，未讀）。 |
| 語言 | 日、英、簡中、繁中、韓（首頁；中韓版路徑 /chinese /chinese_h /korean，內容是否等量未驗證） |
| 抽取難度 | **中**。fare、公告為文字；時刻僅在圖片 alt 與 PDF，期別日曆為圖片，需人工轉錄並標示。 |
| 授權與使用條件 | 已讀：https://www.cityline.co.jp/provision/car/（網站「利用規約」，2007-05-01 施行）——內容含免責、可無預告變更／中止網站、準據法日本法、大阪地方法院；**未見著作權、轉載、引用、連結、自動存取條文**；頁尾「Copyright © Meimon Taiyo Ferry Co,.Ltd. All Rights Reserved.」。robots.txt（https://www.cityline.co.jp/robots.txt，200）：`User-agent: *`，只 Disallow /wps/wp-admin/（Allow admin-ajax.php），列 sitemap。**風險：低（無明文禁止），但仍屬著作權保留；延續改寫＋來源 URL。** 未讀：/provision/（運送約款）、個人情報保護方針。 |
| 驗證狀態 | [已開] 首頁、/ship-stat/、/archives/8501、/archives/9917、/route/、/fare/、/archives/faq、/provision/car/、robots.txt。[未驗證] 月別 PDF、期別日曆圖、/beginner/flow、/fare/rebate、/fare/discount、運送約款。 |
| 與前一份調查的差異 | 1. 前調查「2026-11-02 起部分班次因法定檢查停航」：**時間點需修正**——公告日是 2026-11-02，但停航期間在 2027-01-08～01-21 與 2027-02-14～02-27（未來日期），並非自 11-02 起停航（[與前一份調查不符]）。2. 前調查未提 2027-01-01 起燃油調整金新增（公告 2026-10-30），補充。3. /fare 約 311 價格字串、有 /ship-stat：一致。 |
| 預估讀頁數與工時 | 1 航線，約 8–10 頁（route、fare、fare/discount、rebate、flow、FAQ、公告、terminal）；11–14 chunks。約 1 天＋0.5 天測試，若須轉錄圖片／PDF 時刻另加約 0.5 天。 |
