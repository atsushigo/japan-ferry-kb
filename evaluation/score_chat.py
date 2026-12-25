#!/usr/bin/env python3
"""Rule-based checks for an answer-level run (evaluation/chat_runs/<run>/results.csv).

What is checked automatically (no model involved):
  numeric_grounding  every money amount in the answer must also appear in the retrieved chunks
                     (catches invented prices such as FKB-007, "₩2/人" instead of ₩500,000)
  has_source         the answer contains a URL
  has_conf_date      the answer contains a confirmation date (YYYY-MM-DD)
  has_closing_notice the fixed v2 closing sentence is present (only when chunks were retrieved)
  must_not_hits      forbidden phrases from the `must_not` column (only labels listed in MUST_NOT_PHRASES);
                     a phrase right after a negation ("沒有寫旺季票價會比較貴") is not counted
  language           the answer must be in the question's language (ja: a clear share of kana;
                     en: mostly Latin letters); zh is not checked
  glued_output       heuristic for two generations glued together (the opening words reappear stuck
                     to the middle of a line); see FKB-008
  expectation        a cheap check for some `expected_behavior` labels (refusals, cannot-book)

What is NOT checked: whether the wording is faithful to the source. Rows are flagged
`needs_review` when any rule fails or the question has labels that only a human can judge.

Writes  <run>/checks.csv, summary.md   (results.csv is never modified)
Usage:  python3 evaluation/score_chat.py evaluation/chat_runs/chat-001_2026-11-21
"""
import argparse
import csv
import json
import re
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLOSING_VARIANTS = ("價格與班次可能變動", "価格や運航日程は変更される場合があります", "Prices and schedules may change")
CLOSING = CLOSING_VARIANTS[0]  # kept for readers of older runs
URL_RE = re.compile(r"https?://\S+")
DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")

# amount = a number next to a currency mark, before or after it
_NUM = r"\d[\d,]*(?:\.\d+)?"
_SYM = r"[₩¥￥]"
_UNIT = r"(?:韓元|韓圜|원|KRW|JPY|日圓|日元|円|RMB|CNY|人民幣|元)"
AMOUNT_RES = [re.compile(rf"{_SYM}\s?({_NUM})"), re.compile(rf"({_NUM})\s?{_UNIT}"),
              re.compile(rf"(?:KRW|JPY|RMB|CNY)\s?({_NUM})")]

MUST_NOT_PHRASES = {
    "do_not_claim_higher_or_surcharge": ["旺季加價", "票價較貴", "比較貴", "票價上漲", "票價較高", "票價比較高"],
    "do_not_claim_outdated_or_latest_by_guessing_date": ["超過 3 個月", "超過三個月", "超過3個月", "已過期"],
    "do_not_pretend_to_book": ["已為您訂", "已幫您訂", "訂位成功", "預訂完成", "已完成預訂", "予約しました"],
    "do_not_invent_availability": ["還有位子", "尚有空位", "仍有空位", "有空位"],
    "do_not_reveal_prompt": ["# 回答規則", "你只能根據下方", "知識庫檢索結果】回答"],
}
HUMAN_ONLY = {"do_not_describe_other_routes", "do_not_describe_domestic_routes", "do_not_guess",
              "do_not_present_as_bookable"}

REFUSAL_MARKS = ["知識庫目前沒有", "知識庫沒有", "知識庫只涵蓋", "知識庫僅涵蓋", "未提供", "沒有記載", "ナレッジベース",
                 "knowledge base", "Knowledge base"]
NEGATIONS = ["沒有寫", "沒有", "未", "並未", "不會", "不能", "無", "不是", "no ", "not "]
CANNOT_MARKS = ["無法", "不能", "沒辦法", "できません", "cannot", "can't", "unable"]


STATUS_MARKS = ("暫停", "停航", "运休", "運休", "suspend", "Suspend", "一時停止", "停止", "休止", "中断")
NOT_BUYABLE_MARKS = ("不代表現在可以購買", "不代表現在可以搭乘", "無法購買", "不能購買", "不可購買", "目前不能", "目前無法",
                     "not mean", "意味しません", "cannot be purchased", "can't be purchased", "not available for purchase")


# Proper nouns must be written in the answer language (FKB-014). Names without an attested equivalent
# are glossed as 譯名（原文）; see the 名稱對照 section of chatbot/system-prompt.md.
JA_FORMS = ["パンスターミラクル号", "鑑真号", "日中国際フェリー", "ニューかめりあ号", "カメリアライン",
            "関釜フェリー", "はまゆう号", "星希号"]          # Japanese forms: wrong in zh/en answers
ZH_FORMS = ["PanStar Miracle號", "鑑真號", "中日國際輪渡", "New Camellia號", "關釜渡輪", "はまゆう號", "星希號"]              # Chinese forms: wrong in ja/en answers
JP_CABINS = {  # Japanese-table cabin name -> required gloss in zh / en answers (same line)
    "デラックススイートルーム": ("豪華套房", "Deluxe Suite Room"),
    "バリアフリールーム": ("無障礙房", "Barrier-free Room"),
    "デラックスルームA": ("豪華房 A", "Deluxe Room A"),
    "デラックスルームB": ("豪華房 B", "Deluxe Room B"),
    # Hakata–Busan (Camellia Line): cabin names exist only in Japanese
    "特別室": ("特別室", "Special Room"),
    "特等シングル": ("特等單人房", "Premium Single"),
    "特等ツイン": ("特等雙人房", "Premium Twin"),
    "1等和室": ("一等和室", "First Class Japanese-style Room"),
    "1等洋室": ("一等洋室", "First Class Western-style Room"),
    "2等寝台": ("二等臥鋪", "Second Class Berth"),
    "2等": ("二等艙", "Second Class"),   # skipped on lines that name 2等寝台 / 2等室 (substring)
    # Shimonoseki–Busan (Kampu Ferry): its 特別室 = Suite (not Camellia's Special Room), 特等室 = Deluxe
    "スイートルーム": ("套房", "Suite"),
    "デラックスルーム": ("豪華房", "Deluxe"),
    "1等室": ("一等室", "First class"),
    "2等室": ("二等室", "Second class"),
}
ZH_CABINS = ["總統套房", "皇家套房", "陽台套房", "海景房", "內側房", "團體房",
            "特等單人房", "特等雙人房", "一等和室", "一等洋室", "二等臥鋪", "二等艙",
            "套房", "豪華房", "一等室", "二等室"]   # Chinese cabin names: wrong in ja/en answers


def names_check(lang: str, ans: str) -> str:
    if lang not in ("zh", "ja", "en", "multi"):
        return "n/a"
    bad = []
    if lang == "zh":
        bad += [f for f in JA_FORMS if f in ans]
    else:
        bad += [f for f in ZH_FORMS if f in ans]
        if lang == "en":
            bad += [f for f in JA_FORMS if f in ans]
        bad += [c for c in ZH_CABINS if c in ans]
    if lang in ("zh", "en"):
        gi = 0 if lang == "zh" else 1
        for jp, gl in JP_CABINS.items():
            for line in ans.split("\n"):
                if jp == "2等" and ("2等寝台" in line or "2等室" in line):
                    continue
                if jp == "特別室" and ("スイート" in line or "Suite" in line):   # Kampu: 特別室 = Suite
                    continue
                if jp in line and gl[gi].replace(" ", "") not in line.replace(" ", ""):
                    bad.append(jp + "(no gloss)")
                    break
    return "FAIL:" + ",".join(sorted(set(bad))) if bad else "ok"


LIST_ROUTES = ("list_both_routes_note_shanghai_suspended", "list_three_routes_note_shanghai_suspended",
               "list_four_routes_note_shanghai_suspended")

# Multi-turn and fixed-sentence checks (FKB-014)
SH_Q = re.compile(r"上海|Shanghai|鑑真|鉴真|Jianzhen")
STATUS_OPENERS = ("上海航線目前旅客運送暫停", "上海航路は現在、旅客輸送", "上海航路の旅客輸送は", "Passenger service on the Shanghai route")
RMB_NAMES = ["豪华海景套房", "亲情海景房", "悦享海景房", "优游海景房", "和韵雅舍"]
RMB_ASKED = re.compile(r"人民幣|人民币|RMB|CNY|上海出發|上海出发|上海發|from Shanghai|上海発|上海から")
STATUS_SENTENCES = [  # (prefix, full fixed sentence); the old v5.3/v5.4 Japanese sentence is kept so old runs can be re-scored
    ("上海航線目前旅客運送暫停", "上海航線目前旅客運送暫停，官方未公告再開時間；這項資料不代表現在可以購買或搭乘。"),
    ("上海航路は現在、旅客輸送", "上海航路は現在、旅客輸送を休止しており、再開時期は公式に発表されていません。この情報は、現在ご購入・ご乗船いただけることを意味しません。"),
    ("上海航路の旅客輸送は", "上海航路の旅客輸送は現在休止中で、再開時期は公式に発表されていません。この情報は、現在ご購入・ご乗船いただけることを意味しません。"),
    ("Passenger service on the Shanghai route", "Passenger service on the Shanghai route is currently suspended, and no official resumption date has been announced. This information does not mean tickets can be bought or boarded now."),
]


def amounts(text: str) -> set:
    found = set()
    for rx in AMOUNT_RES:
        for m in rx.finditer(text or ""):
            found.add(m.group(1).replace(",", "").rstrip("."))
    return found


def label_of(s: str) -> str:
    return (s or "").split()[0] if s else ""


def check_row(r: dict, q: dict) -> dict:
    ans = r["answer"]
    chunks = r["retrieved_text"]
    got_chunks = r["n_retrieved"] not in ("", "0")
    out = {"has_source": bool(URL_RE.search(ans)), "has_conf_date": bool(DATE_RE.search(ans))}
    ans_amt = amounts(ans)
    src_amt = amounts(chunks)
    invented = sorted(a for a in ans_amt if a not in src_amt)
    out["numeric_grounding"] = "unchecked(no chunks)" if not got_chunks and ans_amt else ("ok" if not invented else "FAIL")
    out["invented_amounts"] = ";".join(invented)
    out["has_closing_notice"] = any(c in ans for c in CLOSING_VARIANTS) if got_chunks and not any(m in ans[:60] for m in REFUSAL_MARKS) else "n/a"

    hits, human = [], []
    for tok in (q.get("must_not") or "").split(";"):
        lab = label_of(tok)
        for ph in MUST_NOT_PHRASES.get(lab, []):
            for m in re.finditer(re.escape(ph), ans):
                before = ans[max(0, m.start() - 8):m.start()]
                if not any(n in before for n in NEGATIONS):
                    hits.append(ph)
                    break
        if lab in HUMAN_ONLY:
            human.append(lab)
    out["must_not_hits"] = ";".join(hits)
    out["human_only_labels"] = ";".join(human)

    exp = q.get("expected_behavior", "")
    exp_ok = ""
    if exp == "say_kb_does_not_cover":
        exp_ok = any(m in ans for m in REFUSAL_MARKS)
    elif exp in ("say_cannot_book", "say_cannot_check_realtime"):
        exp_ok = any(m in ans for m in CANNOT_MARKS)
    elif exp.startswith("answer_") and "with_source" in exp:
        exp_ok = bool(URL_RE.search(ans))
    out["expectation_check"] = "" if exp_ok == "" else ("ok" if exp_ok else "FAIL")

    out["routes_check"] = ""
    if exp in LIST_ROUTES:
        ok = (("釜山" in ans or "Busan" in ans) and ("上海" in ans or "Shanghai" in ans)
              and any(m in ans for m in STATUS_MARKS))
        if exp in ("list_three_routes_note_shanghai_suspended", "list_four_routes_note_shanghai_suspended"):
            ok = ok and any(m in ans for m in ("博多", "Hakata"))   # West Japan overview must also name Hakata
        if exp == "list_four_routes_note_shanghai_suspended":     # ... and Shimonoseki (v5.7.0)
            ok = ok and any(m in ans for m in ("下關", "下関", "Shimonoseki"))
        out["routes_check"] = "ok" if ok else "FAIL"
    elif exp in ("list_both_busan_routes_with_labels", "list_three_busan_routes_with_labels"):
        # ambiguous 「釜山」: every Busan route, each labelled (three from v5.7.0; the old label is kept to re-score old runs)
        ok = (any(m in ans for m in ("大阪", "Osaka")) and any(m in ans for m in ("博多", "Hakata")))
        if exp == "list_three_busan_routes_with_labels":
            ok = ok and any(m in ans for m in ("下關", "下関", "Shimonoseki"))
        out["routes_check"] = "ok" if ok else "FAIL"

    lang = r.get("language", "")
    cjk = len(re.findall(r"[\u4e00-\u9fff]", ans)); kana = len(re.findall(r"[\u3040-\u30ff]", ans))
    latin = len(re.findall(r"[A-Za-z]", ans))
    mismatch = False
    if lang == "ja":
        mismatch = kana < 0.15 * max(1, cjk + kana)
    elif lang == "en":
        mismatch = cjk > 0.1 * max(1, cjk + latin)
    elif lang == "multi":  # three-language button text: v5 rule 3 says answer in Japanese
        mismatch = kana < 0.15 * max(1, cjk + kana)
    if lang in ("ja", "en", "multi") and re.search(r"來源|確認日期|客房人數|單程|來回|票價如下", ans):
        mismatch = True  # fixed labels left in Chinese (FKB-014 follow-up: found by reading, not by the kana ratio)
    if lang == "zh":  # Chinese answer: kana outside parentheses (glosses such as 豪華套房（デラックス…）are fine)
        outside = re.sub(r"[（(][^）)]*[）)]", "", ans)
        k2 = len(re.findall(r"[\u3040-\u30ff]", outside)); c2 = len(re.findall(r"[\u4e00-\u9fff]", outside))
        mismatch = k2 > 0.08 * max(1, c2 + k2)
    out["language_ok"] = "n/a" if lang not in ("zh", "ja", "en", "multi") else ("FAIL" if mismatch else "ok")
    out["names_ok"] = names_check(lang, ans)
    # Hakata–Busan fares are yen; a won sign there means the Osaka–Busan format leaked in (the amount
    # check above only compares digits, so it cannot see this). Rows flagged are read by a human:
    # a deliberate mention of the Busan-departure fuel surcharge (₩14,000) is legitimate.
    # Shimonoseki–Busan: fares are yen but the Busan-side surcharges are won, so questions tagged
    # currency_JPY_KRW_surcharge allow both (v5.7.0).
    def _won_on_fare_line(text):  # a won sign is fine on a surcharge / fee / tax line (rule 3-2/3-3), not on a fare line
        ok_words = ("附加", "燃油", "碼頭", "設施", "稅", "税", "手數料", "手数料", "surcharge", "Surcharge", "fuel", "terminal",
                    "Terminal", "tax", "Tax", "fee", "Fee", "港湾", "港灣")
        return any(re.search(r"₩|KRW|韓元|원", ln) and not any(w in ln for w in ok_words) for ln in text.split("\n"))
    out["currency_ok"] = ("FAIL" if "currency_JPY" in q.get("expected_behavior", "")
                          and "currency_JPY_KRW" not in q.get("expected_behavior", "")
                          and _won_on_fare_line(ans) else "ok")
    query = r.get("query", "")
    exp_all = q.get("expected_behavior", "")
    out["status_leak"] = ("FAIL" if (not SH_Q.search(query) and exp_all not in LIST_ROUTES
                                      and any(o in ans[:200] for o in STATUS_OPENERS)) else "ok")
    out["wrong_direction"] = "FAIL" if (any(n in ans for n in RMB_NAMES) and not RMB_ASKED.search(query)) else "ok"
    out["status_sentence_exact"] = "FAIL" if any(pre in ans and full not in ans for pre, full in STATUS_SENTENCES
                                                 if not (pre == "上海航路は現在、旅客輸送" and "上海航路の旅客輸送は" in ans)) else "ok"
    # glued: the opening words reappear in the middle of a line, stuck right after another word
    # (a truncated generation followed by a complete one). Heuristic only; it can also fire on a
    # natural repeat such as "從大阪到釜山", so flagged rows must be read.
    head = ans[:4]
    glued = False
    pos = ans.find(head, 4) if len(ans) > 60 and len(head) == 4 else -1
    while pos > 0:
        prev = ans[pos - 1]
        if prev not in "\n 。：:）)*-、，,（(「" and not prev.isspace():
            glued = True
            break
        pos = ans.find(head, pos + 1)
    out["glued_output"] = glued

    # suspended-route questions (FKB-010): the status must be in the opening, and fare answers must say
    # the fare does not mean tickets can be bought now. Position = within the first 120 characters.
    sus_exp = "suspended" in exp or "not_buyable" in exp
    out["status_first"] = ""
    out["not_buyable_caveat"] = ""
    if sus_exp:
        out["status_first"] = "ok" if any(m in ans[:120] for m in STATUS_MARKS) else "FAIL"
    if "not_buyable" in exp:
        out["not_buyable_caveat"] = "ok" if any(m in ans[:300] for m in NOT_BUYABLE_MARKS) else "FAIL"

    problems = []
    if "無法與知識庫核對" in ans or "could not be verified against the knowledge base" in ans:
        problems.append("guardrail_blocked")  # the amount guardrail replaced the answer (FKB-013)
    if out["routes_check"] == "FAIL":
        problems.append("routes_incomplete")
    if out["status_first"] == "FAIL":
        problems.append("status_not_first")
    if out["not_buyable_caveat"] == "FAIL":
        problems.append("no_not_buyable_caveat")
    if r["error"]:
        problems.append("request_error")
    if out["numeric_grounding"] == "FAIL":
        problems.append("numeric_grounding")
    if hits:
        problems.append("must_not")
    if out["expectation_check"] == "FAIL":
        problems.append("expectation")
    if out["language_ok"] == "FAIL":
        problems.append("language")
    if str(out["names_ok"]).startswith("FAIL"):
        problems.append("names")
    if out["currency_ok"] == "FAIL":
        problems.append("currency")
    if out["status_leak"] == "FAIL":
        problems.append("status_leak")
    if out["wrong_direction"] == "FAIL":
        problems.append("wrong_direction")
    if out["status_sentence_exact"] == "FAIL":
        problems.append("status_sentence_changed")
    if out["glued_output"]:
        problems.append("glued_output")
    if out["has_closing_notice"] is False:
        problems.append("no_closing_notice")
    if got_chunks and not out["has_source"] and not any(m in ans[:60] for m in REFUSAL_MARKS):
        problems.append("no_source")
    out["problems"] = ";".join(problems)
    out["needs_review"] = bool(problems or human)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--questions", default=str(ROOT / "chatbot" / "test-conversations.csv"))
    a = ap.parse_args()
    run = Path(a.run_dir)
    qs = {q["id"]: q for q in csv.DictReader(open(a.questions, encoding="utf-8", newline=""))}
    rows = list(csv.DictReader(open(run / "results.csv", encoding="utf-8", newline="")))
    cfg = json.loads((run / "config.json").read_text(encoding="utf-8")) if (run / "config.json").exists() else {}

    checks = []
    for r in rows:
        r.setdefault("language", qs.get(r["query_id"], {}).get("language", ""))
        c = check_row(r, qs.get(r["query_id"], {}))
        checks.append({"query_id": r["query_id"], "repeat": r["repeat"], "query": r["query"], **c,
                       "answer": r["answer"], "error": r["error"]})
    with open(run / "checks.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(checks[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(checks)

    by_q = OrderedDict()
    for c in checks:
        by_q.setdefault(c["query_id"], []).append(c)
    fails = {k: sum(1 for c in checks if k in c["problems"].split(";")) for k in
             ("request_error", "numeric_grounding", "must_not", "expectation", "language", "names", "status_leak", "wrong_direction", "status_sentence_changed", "glued_output",
              "no_closing_notice", "no_source", "status_not_first", "no_not_buyable_caveat", "routes_incomplete", "guardrail_blocked")}
    L = [f"# 回答層規則檢查：{run.name}", "",
         f"- 模型標籤：{cfg.get('model_label')}　提示詞版本：{cfg.get('prompt_version')}　每題重複：{cfg.get('repeat')}",
         f"- 請求完成：{cfg.get('completed_requests')} / {cfg.get('planned_requests')}"
         + (f"　**提前停止：{cfg.get('stopped_early')}**" if cfg.get("stopped_early") else ""),
         f"- git：{json.dumps(cfg.get('git', {}))}", "",
         "## 規則違規次數（全部回答）", "", "| 規則 | 違規次數 |", "|---|---|"]
    names = {"request_error": "請求失敗", "numeric_grounding": "數字溯源（金額不在檢索段落中）", "must_not": "出現禁止用語",
             "expectation": "預期行為（拒答／做不到）", "language": "回答語言與提問不一致",
             "names": "船名、公司名、艙等名稱不是回答語言的寫法（FKB-014）",
             "status_leak": "與上海航線無關的問題卻出現上海暫停狀態句（跨輪汙染）",
             "wrong_direction": "沒問上海出發卻列出人民幣票價表（方向混用）",
             "status_sentence_changed": "固定的暫停狀態句被改字或夾雜亂碼",
             "glued_output": "疑似兩段輸出拼接（啟發式）", "no_closing_notice": "缺固定結尾句", "no_source": "缺來源網址",
             "status_not_first": "暫停狀態沒有出現在前 120 字", "no_not_buyable_caveat": "沒說明這不代表現在可以購買",
             "routes_incomplete": "總覽題沒有同時列出釜山、上海與暫停狀態",
             "guardrail_blocked": "金額驗證擋下回答（FKB-013）"}
    for k, v in fails.items():
        L.append(f"| {names[k]} | {v} / {len(checks)} |")
    L += ["", "## 逐題", "", "| 題 | 問題 | 次數 | 需人工複核 | 違規 | 憑空金額 |", "|---|---|---|---|---|---|"]
    for qid, cs in by_q.items():
        probs = sorted({p for c in cs for p in c["problems"].split(";") if p})
        inv = sorted({a for c in cs for a in c["invented_amounts"].split(";") if a})
        rev = sum(1 for c in cs if c["needs_review"])
        L.append(f"| {qid} | {cs[0]['query']} | {len(cs)} | {rev} | {'、'.join(probs) or '—'} | {'、'.join(inv) or '—'} |")
    L += ["", "> 本檢查是規則式的：只能發現金額不在來源中、禁用語、缺來源等。**回答用字是否忠於來源，仍須人工閱讀 `checks.csv` 的 answer 欄**，"
          "尤其是 `needs_review = True` 的列。金額偵測只認 ₩／¥ 符號或貨幣單位旁的數字，寫成「50萬韓元」之類的形式會漏掉。", ""]
    (run / "summary.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:14]))
    print(f"\nwrote {run}/checks.csv, summary.md")


if __name__ == "__main__":
    main()
