# 環境とブランチ（Environments and branches）

Two Dify apps and two git branches, kept in step on purpose. / Dify の app が 2 つ、git のブランチが 2 つ。対応関係は次のとおり。

| | PROD | STG |
|---|---|---|
| Dify app | the published chatbot (the public demo) / 公開中のチャットボット | a separate, unpublished test app / 公開しないテスト用 app |
| Knowledge base | its own / 専用 | its own copy / 専用の複製 |
| Git branch | `main` = what is live on PROD / PROD に出ているもの | `stg` = what is on STG (development) / STG に出ているもの（開発） |
| Who updates it | a person, by hand / 人が手動 | `tools/deploy_stg.py`, run locally / ローカルで実行 |
| Tests run against it | no (only on purpose: `--target prod --allow-prod`) / 原則なし | yes, by default / 既定 |

## Flow / 流れ
1. Develop on `stg` (prompt in `chatbot/prompt/system.txt`, knowledge in `knowledge/`). / `stg` で開発する。
2. `python3 tools/deploy_stg.py` pushes the DSL to the STG app; knowledge files are uploaded by hand (`tools/prepare_stg_import.py` prepares them). / STG へ反映。知識文書は手動アップロード。
3. Run the answer-level tests on STG (`evaluation/run_chat.py`, `score_chat.py`) and check the results. / STG で回答レベルのテストを実行。
4. When the result is good, open a pull request `stg` → `main`; CI (offline checks) must be green. / 結果が良ければ `stg` → `main` の PR。CI が緑であること。
5. Update PROD by hand (`python3 tools/dsl.py paste` prints the prompt), then merge, so that `main` always equals what is live. Re-export the DSL and run `python3 tools/dsl.py check`. / PROD を手動で更新してからマージし、`main` を実際の公開状態と一致させる。DSL を再エクスポートして `check`。

## Rules / ルール
- Automation never writes to PROD. The deploy tool refuses any app that is not the STG app (id and name are checked). / 自動化は PROD に書き込まない。
- CI on GitHub is offline only and holds no Dify credential. / GitHub の CI はオフライン検査のみで、Dify の認証情報を持たない。
- Secrets (API keys, tokens) live only in the local, git-ignored `.env` and the CLI's local sign-in; `tools/check_repo.py` fails CI if a key-like string is committed. / 鍵・トークンはローカルの `.env` などにのみ置く。
- Raw Dify exports (they contain an encrypted knowledge-base id) are kept outside the repository. / Dify のエクスポートファイルはリポジトリ外で保管する。
