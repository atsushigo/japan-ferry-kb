# 東京九州フェリー（https://tqf.co.jp/）

確認日：2026-11-30（JST）。

| 項目 | 內容 |
|---|---|
| 地區組 | 太平洋側長距離組（pacific-long） |
| 航線 | 1 條：横須賀–新門司。首頁載「横須賀〜新門司間を約21時間で運航」（https://tqf.co.jp/ ，船速 28.3 節）。/time_schedule/：横須賀發 23:45→翌 21:00、新門司發 23:55→翌 20:45，月～土運航（日曜・祝日運休）（https://tqf.co.jp/time_schedule/ ，WebFetch 讀值；頁面本身未寫所要時間，21h15／20h50 為推算）。 |
| 狀態 | **營運中（日曜・祝日運休為常態）**。**首頁未見逐日運航狀況橫幅**（curl 文字僅見「天候・運航・船舶の機器類の状況により…」類註記）；最新公告：2026-10-22 官網維護、2026-09-04 公告終了無人車航送（https://tqf.co.jp/2026/09/04/mijinoperate/ ：2026-12-01 起出發班次不再受理乘用車／特殊手荷物的無人運送，駕駛須同船）、2026-05-22 客戶資料登錄請求。 |
| 票價 | 有公開，日圓、含稅、單程。https://tqf.co.jp/fare/ ：HTML 文字表（僅車牌分類說明為圖片，無 PDF）；基本運賃（Tourist A）＋ルームチャージ（依船はまゆう／それいゆ／すずらん不同）＋車輛（依長度，含 1 名駕駛）＋行李（含寵物籠、單車、機車）；期別 A/B/C 以日期列出（2026-11-01 至 2027-02-28 的設定；頁面寫「以降の設定期間は決まり次第ご案内」）。例：A 期 Tourist A 成人 14,000、Deluxe 房 48,000、5m 未満車 42,000。**未見已公告的改定及生效日**。 |
| 時刻表 | 時刻為 HTML 文字；配船／運航日曆為 PDF「2026.11-2027.2_TQF配船表.pdf」（https://tqf.co.jp/cms/wp-content/uploads/2026.11-2027.2_TQF配船表.pdf ，1 頁，已下載確認為單頁 PDF，**文字層未驗證**——本機缺 pdftotext/pypdf）。航路圖為圖片。 |
| 其他可入知識庫的主題 | /rule/（乘船注意事項：危險物、行動電源、車輛離地 9cm、關閉防盜警報、寵物須自備籠／推車、折扣證明，文字可讀）、/petinformation/、/recommended/boardingprocedures/、/recommended/eticket/、/room/、/deck_plan/、/spend/usage-time/、FAQ、/conditionsofcarriage/（僅見章節標題）。 |
| 語言 | 日、英、簡中、繁中、韓（首頁） |
| 抽取難度 | **易**。單航線、fare 與時刻皆 HTML 文字；缺點：日曆在 PDF（未驗證文字層）、期別需對照日期、船別影響房間費。 |
| 授權與使用條件 | 已讀：/conditionsofcarriage/（只有頁尾 Copyright © 2020 東京九州フェリー. All rights reserved. 與章節標題）、/rule/（乘船注意事項，無轉載／自動存取條文）。**未見網站利用規約／サイトポリシー頁**（頁尾僅「運送約款」「個人情報の取り扱い」）；/privacy/ 未讀。robots.txt（https://tqf.co.jp/robots.txt，200）：`User-agent: *` 只 Disallow /cms/wp-admin/；列 sitemap。**風險：低（無明文規定，仍屬著作權保留）。** |
| 驗證狀態 | [已開] 首頁（WebFetch＋curl）、/fare/、/time_schedule/、/rule/、/conditionsofcarriage/、2026-09-04 公告、robots.txt、配船表 PDF（僅確認存在與 1 頁）。[未驗證] PDF 文字層、/petinformation/、/privacy/、各語言版、FAQ。 |
| 與前一份調查的差異 | 1. 前調查「正常」：首頁未見明確「通常運航」橫幅，僅能說未見停航公告（**證據弱化**，非矛盾）。2. 前調查「2026-09-04 無人車航送終了公告」：補充生效日為 2026-12-01。3. 前調查「/time_schedule/ 文字層無價格（時刻是否為文字未驗）」：確認時刻為 HTML 文字。4. 前調查「/fare/ 約 79 價格字串（靜態）」一致。 |
| 預估讀頁數與工時 | 1 航線，約 6–8 頁（fare、time_schedule、rule、pet、boarding、eticket、公告）；約 10–13 chunks。約 1 天＋0.5 天測試；PDF 需轉錄則 +0.25 天。 |
