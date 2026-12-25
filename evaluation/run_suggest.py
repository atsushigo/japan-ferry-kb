#!/usr/bin/env python3
"""Check the "next-step question suggestions" feature (Dify GET /messages/{id}/suggested).

For each question: ask it, then fetch the suggested follow-up questions for that answer, and check
(rule-based): exactly 3, language equals the answer's language, no out-of-scope topics, no
duplicate of the question just asked, no booking promise, every question names its route. Output: evaluation/chat_runs/<name>/suggest.csv
Usage: python3 evaluation/run_suggest.py --name sugg-001 [--ids A1,A7] [--repeat 2]
"""
import argparse, csv, json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from run_chat import ask, load_dotenv, app_key, ROOT  # noqa

OUT_OF_SCOPE = re.compile(r"天氣|天气|景點|景点|餐廳|レストラン|観光|観光地|ホテル|hotel|restaurant|weather|sightseeing|flight|航班|飛行機|東京|Tokyo|沖縄|北海道")
# A suggested question is sent to the chatbot alone (retrieval sees only the latest message), so it must name its route.
ROUTE_NAMED = re.compile(r"大阪|大坂|神戶|神戸|上海|博多|下關|下関|釜山|Osaka|Kobe|Shanghai|Hakata|Shimonoseki|Busan|Pan ?Star|Camellia|Kampu|Jianzhen|鑑真|鑑真号|關釜|関釜|カメリア|パンスター")
BOOKING = re.compile(r"幫我訂|代訂|予約して|book (it|a ticket) for me|可以訂票")

def lang_of(s):
    kana = len(re.findall(r"[぀-ヿ]", s)); cjk = len(re.findall(r"[一-鿿]", s)); lat = len(re.findall(r"[A-Za-z]", s))
    if kana >= 1: return "ja"
    if cjk >= 2: return "zh"
    return "en" if lat >= 4 else "?"

def suggested(base, key, mid):
    req = urllib.request.Request(f"{base}/messages/{mid}/suggested?user=eval-runner",
                                 headers={"Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8")).get("data", []), ""
    except urllib.error.HTTPError as e:
        return [], f"HTTP {e.code}: {e.read().decode('utf-8','replace')[:200]}"
    except urllib.error.URLError as e:
        return [], f"network: {e.reason}"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--name", required=True)
    ap.add_argument("--ids", default=""); ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--delay", type=float, default=5.0)
    a = ap.parse_args()
    load_dotenv(ROOT / ".env")
    base = os.environ.get("DIFY_BASE_URL", "https://api.dify.ai/v1").rstrip("/"); key = app_key("stg", False)
    qs = list(csv.DictReader(open(ROOT / "chatbot" / "test-conversations.csv", encoding="utf-8")))
    ids = [i.strip() for i in a.ids.split(",") if i.strip()]
    if ids: qs = [q for q in qs if q["id"] in ids]
    out = ROOT / "evaluation" / "chat_runs" / f"{a.name}_{time.strftime('%Y-%m-%d')}"; out.mkdir(parents=True, exist_ok=False)
    rows = []
    for q in qs:
        for rep in range(1, a.repeat + 1):
            r, _, err = ask(base, key, q["query"]); time.sleep(a.delay)
            sug, err2 = ([], err) if err else suggested(base, key, r.get("message_id", ""))
            time.sleep(a.delay)
            ans = (r or {}).get("answer", "")
            alang = lang_of(ans[:200]) if q["language"] != "multi" else "ja"
            probs = []
            if err2: probs.append("error")
            else:
                if len(sug) != 3: probs.append(f"count={len(sug)}")
                if any(lang_of(s) != alang for s in sug): probs.append("language")
                if any(OUT_OF_SCOPE.search(s) for s in sug): probs.append("out_of_scope")
                if any(BOOKING.search(s) for s in sug): probs.append("booking")
                if any(s.strip() == q["query"].strip() for s in sug): probs.append("repeat")
                if any(not ROUTE_NAMED.search(s) for s in sug): probs.append("route_not_named")
            rows.append({"id": q["id"], "repeat": rep, "query": q["query"], "suggestions": " | ".join(sug), "problems": ";".join(probs) or "ok", "error": err2})
            print(q["id"], rep, rows[-1]["problems"], sug, flush=True)
    with open(out / "suggest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    bad = [r for r in rows if r["problems"] != "ok"]
    print(f"\n{len(rows)-len(bad)}/{len(rows)} ok")
if __name__ == "__main__": main()
