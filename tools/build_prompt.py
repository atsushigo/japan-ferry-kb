#!/usr/bin/env python3
"""Build chatbot/prompt/system.txt from chatbot/prompt/template.txt + chatbot/prompt/routes.yaml.

  python3 tools/build_prompt.py          write system.txt
  python3 tools/build_prompt.py --check  fail if the committed system.txt differs from what would be built (CI)

Adding a route = add an entry to routes.yaml (names, status, cabin lines, route-specific rules) and rebuild;
the template itself (language rules, answer rules, output format) does not change.
Placeholders in template.txt: <<SCOPE>> <<GLOSSARY>> <<SUSPENDED_EXAMPLES>> <<OPERATING_EXAMPLES>>
<<STATUS_SENTENCES>> <<ROUTE_RULES>> <<OUT_OF_SCOPE>> <<SCOPE_SUMMARY>>, plus the plain-text meta
placeholders listed in META_TEXT (assistant name, example sentence, currencies, ...).
"""
import argparse, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "chatbot" / "prompt"
CHIP = "{{#context#}}"
# meta keys -> template placeholders; all are plain text, so a new region changes routes.yaml only
META_TEXT = {"assistant_name": "ASSISTANT_NAME", "bleed_example": "BLEED_EXAMPLE", "list_all_note": "LIST_ALL_NOTE",
             "zh_cabin_examples": "ZH_CABIN_EXAMPLES", "jp_cabin_originals": "JP_CABIN_ORIGINALS", "currencies": "CURRENCIES"}
META_KEYS = ("scope_summary", "out_of_scope") + tuple(META_TEXT)

SUSPENDED = {
    "zh": "{zh}目前旅客運送暫停，官方未公告再開時間；這項資料不代表現在可以購買或搭乘。",
    "ja": "{ja}の旅客輸送は現在休止中で、再開時期は公式に発表されていません。この情報は、現在ご購入・ご乗船いただけることを意味しません。",
    "en": "Passenger service on {en} is currently suspended, and no official resumption date has been announced. This information does not mean tickets can be bought or boarded now.",
}


def validate(reg):
    errs = []
    routes = reg.get("routes") or []
    ids = [r.get("id") for r in routes]
    if len(ids) != len(set(ids)): errs.append("duplicate route ids")
    for r in routes:
        i = r.get("id", "?")
        for k in ("id", "status", "scope_label", "short_zh", "ship", "operator_lines", "cabin_lines"):
            if k not in r: errs.append(f"{i}: missing {k}")
        if r.get("status") not in ("operating", "suspended"): errs.append(f"{i}: status must be operating or suspended")
        for k in ("label", "zh", "ja", "en"):
            if not (r.get("ship") or {}).get(k): errs.append(f"{i}: ship.{k} missing")
        if r.get("status") == "suspended":
            for k in ("zh", "ja", "en"):
                if not (r.get("route_name") or {}).get(k): errs.append(f"{i}: route_name.{k} missing (suspended route)")
            if not r.get("suspended_examples"): errs.append(f"{i}: suspended_examples missing")
    if not any(r.get("status") == "suspended" for r in routes):
        errs.append("no suspended route: remove the status rule from template.txt before building without one")
    for k in META_KEYS:
        if not (reg.get("meta") or {}).get(k): errs.append(f"meta.{k} missing")
    return errs


def build() -> str:
    reg = yaml.safe_load((P / "routes.yaml").read_text(encoding="utf-8"))
    errs = validate(reg)
    if errs:
        raise SystemExit("routes.yaml problems:\n  " + "\n  ".join(errs))
    routes, meta = reg["routes"], reg["meta"]
    susp = [r for r in routes if r["status"] == "suspended"]
    oper = [r for r in routes if r["status"] == "operating"]
    glossary = [f"- {r['ship']['label']}：中文「{r['ship']['zh']}」／日本語「{r['ship']['ja']}」／English「{r['ship']['en']}」" for r in routes]
    # Operator lines are ordered by the optional `operator_order` (default: route order).
    # The model is sensitive to this order (FKB-014 A/B, 2026-11-30), so it is data, not code.
    ordered = sorted(enumerate(routes), key=lambda t: (t[1].get("operator_order", 0), t[0]))
    glossary += [l for _, r in ordered for l in r["operator_lines"]]
    glossary += [l for r in routes for l in r["cabin_lines"]]
    sent = []
    for r in susp:
        if len(susp) > 1: sent.append(f"【{r['route_name']['zh']}】")
        n = r["route_name"]
        sent += ["中文：" + SUSPENDED["zh"].format(**n), "日本語：" + SUSPENDED["ja"].format(**n), "English: " + SUSPENDED["en"].format(**n)]
    rules = [l for r in routes for l in r.get("extra_rules", [])]
    t = (P / "template.txt").read_text(encoding="utf-8")
    rep = {
        "<<SCOPE>>": "、".join(r["scope_label"] for r in routes),
        "<<GLOSSARY>>": "\n".join(glossary),
        "<<SUSPENDED_EXAMPLES>>": "、".join(r["suspended_examples"] for r in susp),
        "<<OPERATING_EXAMPLES>>": "、".join(r["short_zh"] for r in oper) or "其他航線",
        "<<STATUS_SENTENCES>>": "\n".join(sent),
        "<<OUT_OF_SCOPE>>": meta["out_of_scope"],
        "<<SCOPE_SUMMARY>>": meta["scope_summary"],
    }
    rep.update({f"<<{ph}>>": meta[k] for k, ph in META_TEXT.items()})
    for k, v in rep.items(): t = t.replace(k, v)
    t = t.replace("<<ROUTE_RULES>>\n", "\n".join(rules) + ("\n" if rules else ""))
    left = re.findall(r"<<[A-Z_]+>>", t)
    if left: raise SystemExit(f"unreplaced placeholders: {left}")
    if t.count(CHIP) != 1: raise SystemExit("the retrieval chip must appear exactly once")
    return t.rstrip("\n") + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    out = build()
    cur = (P / "system.txt").read_text(encoding="utf-8") if (P / "system.txt").exists() else ""
    if a.check:
        if out != cur:
            print("FAIL system.txt differs from template.txt + routes.yaml (run python3 tools/build_prompt.py)"); return 1
        print("OK system.txt matches template.txt + routes.yaml"); return 0
    (P / "system.txt").write_text(out, encoding="utf-8")
    print("wrote chatbot/prompt/system.txt", "(changed)" if out != cur else "(unchanged)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
