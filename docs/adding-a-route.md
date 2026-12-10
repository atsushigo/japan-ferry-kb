# 新增航線的檢查清單（Adding a route）

From prompt v5.5.2 the prompt is generated from `chatbot/prompt/template.txt` + `chatbot/prompt/routes.yaml` (`python3 tools/build_prompt.py`).
Adding a route is data, not a prompt rewrite. / v5.5.2 以降、プロンプトはテンプレートとルート定義から生成される。航線の追加は「データの追加」で、プロンプト本文は書き換えない。

## 1. 資料 / Knowledge (in `knowledge/`)
- [ ] One file per route, chunks < 1000 characters, one topic per chunk, each with source URL and confirmation date. / 1 航線 1 ファイル、1 チャンク 1 トピック、出典 URL と確認日付き。
- [ ] Only facts from the official site; unknown = 「未取得」, never filled in. Check the site's terms of use first (reproduction, automated access). / 公式情報のみ。規約を先に確認。
- [ ] Fields to cover per route (unknown = 「請向公司確認」, never guessed): timetable and check-in, fares (currency and cabin names), cancellation fees, luggage, documents, pets, vehicles/bicycles, status, calendar of non-sailing days; each with source and date. Model file: `knowledge/hakata-busan-camellia.md`. / 必備欄位（不明就寫「請向公司確認」）。範本檔：`knowledge/hakata-busan-camellia.md`。
- [ ] A status chunk that says 「運航中」or「停航／暫停」 with date and source. / 運航状況のチャンク（日付・出典付き）。

## 2. ルート定義 / `chatbot/prompt/routes.yaml`
- [ ] `status` (operating or suspended), `scope_label`, `short_zh`, ship names in zh / ja / en, operator and cabin lines (cabin names that exist only in one language need a "translation (original)" rule, as for Shanghai), route-specific rules (`extra_rules`, e.g. fare direction), and for a suspended route: `route_name` and `suspended_examples`. / 状態・名称・客室名・個別ルールを記入。
- [ ] The text that used to be hand-written in `template.txt` now lives in `meta` too (`assistant_name`, `bleed_example`, `list_all_note`, `zh_cabin_examples`, `jp_cabin_originals`, `currencies`); update them when the new route changes the region name, the examples or the currency list. `python3 tools/build_prompt.py --check` must stay green. / テンプレートの手書き部分も meta に移した。
- [ ] Update `meta.scope_summary` / `meta.out_of_scope` (for example when domestic routes join, 「國內航線」 is no longer out of scope). / 範囲の文言を更新。
- [ ] `python3 tools/build_prompt.py`, then `python3 tools/dsl.py build`, bump `chatbot/prompt/VERSION`, add a row to `chatbot/system-prompt.md`. / 生成 → DSL に反映 → 版を上げる。

## 3. Dify 側（手動 / by hand）
- [ ] Knowledge base: upload the new files (same chunk settings: `\n\n`, 1500, overlap 50, high quality, gemini-embedding-2). / ナレッジベースに追加。
- [ ] The fixed texts outside the prompt: 「直接回覆 2」 (the message for no retrieval result lists the routes), opening statement and opening questions (`chatbot/opening-questions.md`), app description. / プロンプト外の固定文（直接回覆 2、開始時の質問、説明文）を更新。
- [ ] If an existing route shares a place name with the new one (e.g. Osaka–Busan vs Hakata–Busan), rename the old route's labels first (chunk headings in `knowledge/`, glossary lines in `routes.yaml`), re-upload that file, then add the new route. `expected_sections` in `questions.csv` match by substring, so they survive a prefix such as 「大阪–」. Also update the overview file `knowledge/overview-routes.md`. / 地名が被る既存航線は先にラベルを改名する。総覧ファイルも更新。
- [ ] Release by hand on PROD with a tick-box sheet; copy [`expansion/prod-release-sheet.md`](expansion/prod-release-sheet.md) and replace the route names and file names. / PROD 上線單：複製範本，替換航線名與檔名。
- [ ] Retrieval: re-measure the threshold range. Similar chunks of different routes (cancellation, luggage) compete for Top K 4; out-of-scope questions (for example 「福岡到釜山」 once Hakata–Busan is in) become in-scope, so the calibration set must be rewritten. / 閾値の再校正（`evaluation/run_recall.py`）。

## 4. 測試 / Tests (on STG first)
- [ ] `evaluation/score_chat.py` name constants (`JA_FORMS`, `ZH_FORMS`, `JP_CABINS`, `ZH_CABINS`, status sentences, `SH_Q`) cover the new route's ship, operator and cabin names. / 採点スクリプトの名称定数を更新。
- [ ] New test questions in `chatbot/test-conversations.csv` (fare, cancellation, luggage, documents, status; zh/ja/en) and a multi-turn case between the new and an old route in `chatbot/test-multiturn.csv`. / 新旧航線をまたぐ複数ターンの試験を追加。
- [ ] Add the new route's key questions (fare, cancellation, a multi-turn case) to `evaluation/smoke.txt`. / 新航線の主要質問を smoke.txt に追加。
- [ ] `python3 tools/deploy_stg.py`. Day-to-day check: `run_chat.py --smoke` (about 20 requests, repeat 1; add `--questions chatbot/test-multiturn.csv` for the multi-turn ids). Before a PROD release run the full regression once (about 180 requests plus multi-turn; old routes must not get worse). / デプロイ後は日常確認に --smoke、PROD リリース前に全回帰を 1 回。
- [ ] Release: [`environments.md`](environments.md). / リリース手順。
