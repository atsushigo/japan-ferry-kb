# Dify app configuration (as built; updated 2026-11-22 JST)

| Item | Value |
|---|---|
| App name | `Kansai Ferry Guide｜関西発フェリー案内`（description is trilingual EN/JA/ZH, 379 chars; the Dify edit dialog rejects more than 400, but a DSL import does not check it, so the 407-char version of 2026-12-25 only failed when saved by hand on PROD） |
| App type | Chatflow |
| Model provider | Google Gemini (API key is stored in Dify's model-provider settings, never in this repo) |
| LLM | `gemini-3.5-flash-lite` (free tier). Comparison candidate `gemini-3.8-flash` is not usable for repeated tests on the free tier (20 requests/day), see [FKB-006](../docs/issues/FKB-006-llm-model-comparison-and-billing.md) |
| System prompt | v5.7.2 deployed on PROD 2026-12-25 (v5.6.0 on PROD 2026-12-08 before that), see [`system-prompt.md`](system-prompt.md) |
| Embedding | `gemini-embedding-2` (**do not change**: scores and the 0.71 threshold depend on it) |
| Retrieval | vector search, rerank off, **Top K 4 in the flow's retrieval node** (the DSL says `top_k: 4`; the recall tests used Top K 5), score threshold 0.71 (see the note under "Flow"; the DSL has no threshold field in the node). Knowledge base = `osaka-busan-panstar.md`, `kansai-shanghai-shinganjin.md`, `hakata-busan-camellia.md`, `shimonoseki-busan-kampu.md`, `overview-routes.md` |
| Memory window | off |
| LLM options | Grounding / URL context / Code execution = False (must stay off: answers come only from the knowledge base). Gemini 3 models expose no temperature setting |
| Failed-call retry | **off, and published** (see "Publishing" below and [FKB-008](../docs/issues/FKB-008-glued-two-generations.md)) |
| Opening statement / questions | trilingual greeting (four routes since 2026-12-25) plus six buttons (the sixth is the Hakata–Busan fare), each button holds the zh / en / ja version of one question joined by spaces, see [`opening-questions.md`](opening-questions.md) |

## Flow

```mermaid
flowchart LR
    S[Start: query] --> K[Knowledge retrieval<br/>Top K 4, threshold 0.71]
    K --> C{result not empty?}
    C -- IF --> L[LLM<br/>system prompt + context] --> G[Code node<br/>amount check]
    G --> V{verdict = pass?}
    V -- IF --> A[Direct reply: LLM text]
    V -- ELSE --> B[Direct reply 3: fixed text<br/>amounts could not be verified]
    C -- ELSE --> F[Direct reply 2: fixed text<br/>ZH / EN / JA + suggested questions]
```

Why a branch instead of relying on the prompt alone: an out-of-scope question (Q20, "Fukuoka to Busan") still scored 0.6975 in retrieval,
so the threshold is not a sufficient guard (report §4.5). The ELSE branch never calls the LLM, so it cannot invent an answer.
Out-of-scope questions that do pass the threshold still reach the LLM, so the prompt rules remain the second line of defence.
The ELSE reply also lists three example questions (tested to hit the knowledge base), because a hard threshold blocks vague questions
([FKB-012](../docs/issues/FKB-012-overview-questions-miss-threshold.md)).

### Retrieval settings: what the DSL export shows (checked 2026-11-22)

- The retrieval node's `multiple_retrieval_config` has `top_k: 4`, rerank off, weights = vector only (`vector_weight: 1`, `gemini-embedding-2`). It has **no `score_threshold` field**.
- Evidence that a 0.71 threshold still applies at run time: API runs return 4 chunks for most questions but 3 for some (e.g. A24 in chat-006), and "大阪からどこまでいけますか" (top score 0.6983) goes to the ELSE branch (A35). A node without a threshold would always return 4 chunks.
- **Partly verified (screenshot, 2026-11-22)**: the knowledge-base settings dialog opened from the retrieval node shows vector search, rerank off, **Top K 5 and Score threshold 0.71 switched on**. So the threshold lives in the knowledge base's own setting, and the node's `top_k: 4` caps what the flow actually receives (observed maximum 4 chunks). Effective setting for the chatbot: threshold 0.71 from the knowledge base, Top K 4 from the node.
- Still open: whether the node itself should also carry a threshold, so the flow does not depend on the knowledge-base setting. Optional.
- Consequence: the earlier text of this file ("Top K 5") was wrong for the flow; Top K 5 is what the recall-test scripts sent. Re-importing the DSL elsewhere will not carry the threshold unless the knowledge base has it.

## Publishing (important)

- The editor shows the **draft**; the API and the web app run the **published** version. Changes only take effect after "發布更新" (Publish → Update).
- Publishing sends the **whole draft**, so experimental edits left in the draft go live with the next publish. This happened once: a v5 draft was published together with an unrelated node edit (see `evaluation/chat_runs/chat-009_2026-11-22/NOTE.md`).
- After every publish, confirm the header says "已發布 幾秒前", and keep the prompt version in `system-prompt.md` equal to what is deployed.

## Observed results (details in the report and the issue log)

| Area | Result | Where |
|---|---|---|
| Retrieval | threshold 0.71 verified in the UI and by request (run-005); calibration set re-run after adding the overview chunk, safe interval unchanged (run-008) | report §4.5, §4.8 |
| Wrong prices | prompt v3 (one line per cabin): A1 x20 all correct | FKB-007 |
| Glued output | cause confirmed (Gemini overload, node retry); with retry off and published, 0/20 | FKB-008 |
| Suspension first | prompt v4: A10 x10 and A2 x10 state the suspension first | FKB-010 |
| Overview questions | overview chunk ranks first for general questions; vague Japanese phrasing gets the fixed reply with suggestions | FKB-012 |
| Language | v5.4: ja/en body 20/20, buttons 14/15 (FKB-009); v5.5.1: ship/cabin names and fixed labels in the answer language, one language per answer, latest message decides (names wrong 19/27 -> 0/27, language mismatch 16/27 -> 0/27) | FKB-009, FKB-014 |
| Cost | about USD 0.002 per request with four chunks (reported by Dify, free tier) | — |

## Features switched on (Dify "Features" panel)

| Feature | Setting |
|---|---|
| Opening statement and opening questions | trilingual buttons, see [`opening-questions.md`](opening-questions.md) |
| Citations and attribution | on |
| Next-step question suggestions (2026-11-30) | on; model Gemini 3.5 Flash-Lite (same as the answer, to save the free quota); **custom prompt** below. Since the 2026-12-01 quota incident PROD runs this feature on Gemini 3.1 Flash Lite (separate daily quota); with it, suggestions for an English question have come back in Chinese (observed once) |

This feature makes one extra model call per answer, outside the flow: it does not see the knowledge base, the system prompt or the amount check. The custom prompt therefore lists what the knowledge base covers and forbids anything else. Dify accepts at most 1000 characters here and silently cuts the rest (the 2026-11-30 version lost its last rule that way), so keep it short; `dsl.py check` enforces the limit. Updated 2026-12-10 for three routes, 2026-12-25 for four (Shimonoseki–Busan).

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

Check: `python3 evaluation/run_suggest.py --name sugg-001 --ids A1,A7,A8,A10,A3,A21,A16,A25 --repeat 2` (Dify `GET /messages/{id}/suggested`). Result (sugg-001, 16 requests): always 3 questions, language equal to the answer, no out-of-scope topic, no repeat of the question just asked, no booking promise. Two requests were flagged by the word list only because of the word 「航班」 (used for the ship timetable). Small sample; the model sometimes alternates 航班/船班.

Route-naming rule (2026-12-25, STG, `sugg-003-base` vs `sugg-004-route`, A1/A8/A16/A30/H1/H2/H4/K1 × 2): a suggested question is sent to the chatbot alone and retrieval sees only that message, so a suggestion such as 「燃油サーチャージはいくらですか？」 or "What is the cancellation policy?" is answered as out of scope (seen on PROD, 運賃はいくらですか？). Before the rule 9 of 16 requests had at least one suggestion without a route name; after it 0 of 13 (3 requests failed on the Gemini daily quota, 500/day on 3.5 Flash Lite, shared with PROD). The remaining `language` flags are the known checker false positive (ship name in kana).

Three-route prompt (2026-12-10, STG, `sugg-002`, A1/A8/A10/A16/H1/H2/H4/H16, 8 requests): always 3 questions, the language matches the question, Hakata–Busan questions are now suggested (A10, H4). The 5 rule-based flags are checker false positives: the word 「航班」 (3) and kana in the ship name 「ニューかめりあ」 making the answer look Japanese (2, H1 and H4; inferred from the content, the answers were not saved).

## Still to do

- ~~Export the app DSL~~ Done 2026-11-22: [`kansai-ferry-guide.app.yaml`](kansai-ferry-guide.app.yaml) (re-exported after the amount guardrail was published; the encrypted dataset ID is redacted; no keys present). Compared with the first export: three nodes added (code node `程式碼執行`, `條件分支 2`, `直接回覆 3`) and the edges LLM -> code -> if-else -> reply; no existing node changed. Settings confirmed from it: retry off, memory window off, model `gemini-3.5-flash-lite`, prompt v5.1, opening statement and five buttons as in `opening-questions.md`.
- Verify the retrieval node's threshold in the editor (see above) and, if it is missing in the node, set it there so the flow does not depend on the knowledge base's setting.
- Set the memory window (multi-turn is not tested yet, [FKB-011](../docs/issues/FKB-011-eval-harness-limitations.md)).
