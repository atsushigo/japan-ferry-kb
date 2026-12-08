# System prompt: single source of truth

| File | Role |
|---|---|
| `template.txt` | The prompt text with placeholders (language rules, answer rules, output format). Edit rules here. |
| `routes.yaml` | The route registry: names, status, cabin lines, route-specific rules. **Adding a route = adding an entry here** ([`docs/adding-a-route.md`](../../docs/adding-a-route.md)). |
| `system.txt` | **Generated** by `python3 tools/build_prompt.py` from the two files above (plain text, retrieval chip written `{{#context#}}`). Do not edit by hand; CI fails if it is out of date. |
| `VERSION` | Prompt version label; update it together with the version table in [`../system-prompt.md`](../system-prompt.md). |
| `../kansai-ferry-guide.app.yaml` | Redacted Dify DSL export; its LLM-node prompt must equal `system.txt`. |
| [`../../tools/dsl.py`](../../tools/dsl.py) | `check` / `build` / `blocks` (below). |

## Workflow for a prompt change
1. Edit `template.txt` or `routes.yaml`, run `python3 tools/build_prompt.py` and `python3 tools/dsl.py build`, bump `VERSION`, add a row to `chatbot/system-prompt.md`.
2. STG: `python3 tools/deploy_stg.py` (see [`docs/ci-cd.md`](../../docs/ci-cd.md)) pushes the repo DSL to the STG app and publishes it. PROD (by hand only): `python3 tools/dsl.py paste` prints the whole prompt as **one** block. In the canvas select everything in the SYSTEM field of the LLM node, paste, check that the retrieval result still shows (the chip is stored as the plain text `{{#context#}}`), publish. (WSL: `python3 tools/dsl.py paste > /tmp/p.txt; powershell.exe -c "Set-Clipboard -Value ([IO.File]::ReadAllText('$(wslpath -w /tmp/p.txt)', [Text.Encoding]::UTF8))"` puts it on the Windows clipboard without a BOM.) If one paste ever breaks the chip, `python3 tools/dsl.py blocks` gives the old two-block form.
3. Run the answer-level tests (`evaluation/run_chat.py`, `score_chat.py`) against the published app.
4. Re-export the DSL from Dify, redact `dataset_ids`, save as `chatbot/kansai-ferry-guide.app.yaml`, and run `python3 tools/dsl.py check`: it fails if the canvas and `system.txt` differ (a hand edit on the canvas, a broken chip, a lost fixed sentence).

`python3 tools/dsl.py build` writes `system.txt` into the DSL file directly (useful when the DSL itself will be imported); it does nothing when they already match. It is offline and needs only PyYAML.

## What `check` guards
- exactly one `{{#context#}}` chip; the three fixed Shanghai status sentences; the output-format labels per language; the glossary and tail section headings;
- DSL prompt == `system.txt`; knowledge-retrieval `top_k` is 4.
Add a line to `MUST_CONTAIN` in `tools/dsl.py` whenever a fixed sentence becomes important.

Raw Dify exports (`.ifpkg`) contain the encrypted knowledge-base id, so they are **not** in the repo; the author keeps them in a local folder outside git (named `日期時間_PROD|STG_版本.ifpkg`).
