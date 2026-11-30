# CI/CD（Dify app の更新と検証の運用）

## 原則
1. **公開中の app（PROD）を自動化から書き換えない。** 公開 URL が配布済みのため。DSL のインポートは新しい app を作り URL が変わるので、PROD の更新には使わない。PROD の更新は人が手で行う（`python3 tools/dsl.py paste` の内容を LLM ノードに貼って公開）。
2. 実験・拡張・オンライン回帰テストは **STG app**（PROD と別の app、別のナレッジベースと API キー）で行う。
3. リポジトリ（`chatbot/prompt/system.txt`、`knowledge/`、DSL）が正。Dify 側の編集後は DSL を再エクスポートして `tools/dsl.py check` で一致を確認する。

## 今あるもの（`.github/workflows/ci.yml`）
push（main）と pull request で **オフラインの検査だけ**を実行する。Dify への通信なし、シークレットなし、権限は `contents: read` のみ。

| 検査 | 内容 |
|---|---|
| `tools/check_repo.py` | 追跡ファイルに `.env`、Dify/Google/GitHub のキー形式、公開中 app の ID が入っていない／Python が構文エラーなくコンパイルできる |
| `tools/dsl.py check` | DSL の LLM プロンプト == `chatbot/prompt/system.txt`、`{{#context#}}` がちょうど 1 つ、上海休止の固定文 3 言語、出力形式の言語別ラベル、見出し、Top K 4、コミット済み DSL の `dataset_ids` が `REDACTED_DATASET_ID` |
| `evaluation/test_guardrail.py` | 金額ガードを過去の全回答で再生し、誤った金額を差し込んだ変種が全て遮断されること（遮断漏れがあれば失敗） |
| スクリプトの読み込み | `score_chat.py`、`run_chat.py`、`run_suggest.py` が起動できる |

## STG への自動デプロイ（ローカル実行・`difyctl`）
GitHub には Dify の権限を一切置かない。自分の PC で実行する。

```text
python3 tools/deploy_stg.py --dry-run   # STG の下書きとの差分と DSL 検査だけ（書き込みなし）
python3 tools/deploy_stg.py             # STG の下書きへインポート → 公開 → （手動で）回帰テスト
```

- 認証：`difyctl login --server https://cloud.dify.ai`（ブラウザでデバイスコードを承認、14 日間有効。トークンは `~/.config/difyctl/tokens.yml`、git 管理外）。
- 書き込み前の確認：対象 app ID が `DIFY_STG_APP_ID` で PROD の ID と異なること、app 名に「STG」を含むこと、`tools/dsl.py check` が通ること。STG のナレッジベース ID と app 名は STG 自身のエクスポートから引き継ぐ（リポジトリの DSL の `REDACTED_DATASET_ID` で上書きしない）。取得した `draft_hash` に基づくインポートなので、その間にキャンバスで STG を編集していれば失敗する。
- 確認済み（2026-11-30）：差分なしの状態でインポート → 公開が成功し、PROD の `updated_at` は変わらず、公開後の STG に対するスモークテストで規則違反なし。
- 試験は既定で STG（`DIFY_STG_APP_API_KEY`）。PROD に対する実行は `--target prod --allow-prod` が必要。

## まだ無いもの（意図的）
- オンライン回帰テストを GitHub Actions で走らせること：無料枠・出力の揺らぎがあるため。STG に対し手動で実行する。
- PROD の自動更新：行わない。PROD は人が `python3 tools/dsl.py paste` の内容を貼って公開する（`difyctl` は既存 app の ID を保ったまま上書きできるので URL は変わらないが、方針として自動化しない。見直す場合は STG の回帰テストが通った後にユーザーが手動で起動する形にする）。
- ナレッジベース文書の自動同期：`difyctl` は読み取りのみ。必要なら知識ベース API（別キー）で検討する。
