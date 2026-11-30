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

## まだ無いもの（意図的）
- オンライン回帰テスト（`run_chat.py` ほか）: 無料枠・出力の揺らぎがあるため CI では走らせない。STG に対し手動で実行する（今後 `workflow_dispatch` を追加する場合も、キーは GitHub Secrets、フォークからの PR では動かさない）。
- 知識ベースの自動同期、app の自動公開: 未実装。PROD への自動公開は行わない。
