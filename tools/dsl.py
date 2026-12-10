#!/usr/bin/env python3
"""Keep the system prompt in one place (chatbot/prompt/system.txt) and make the Dify DSL follow it.

  python3 tools/dsl.py check            offline test: DSL prompt == system.txt, exactly one {{#context#}} chip,
                                        the chip sits between the two paste blocks, fixed sentences present
  python3 tools/dsl.py build            write system.txt into the LLM node of chatbot/kansai-ferry-guide.app.yaml
  python3 tools/dsl.py paste            print the whole prompt as ONE block to paste into the Dify canvas
  python3 tools/dsl.py blocks           fallback: print two blocks (before / after the chip) if one paste ever breaks the chip
  python3 tools/dsl.py check --dsl F    check another file, e.g. a fresh export (after unzipping the .ifpkg)

About the chip: in the canvas the retrieval result shows as a blue chip, but it is stored as the plain text
{{#context#}} (that is what the exported DSL contains). `paste` therefore gives one block; after publishing, check
with a fresh export (`check`) and one test question that the retrieval result is really inserted.
`build` rewrites the file with PyYAML (line wrapping changes, content does not) and does nothing when the prompt already matches.
"""
import argparse, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
DSL = ROOT / "chatbot" / "kansai-ferry-guide.app.yaml"
PROMPT = ROOT / "chatbot" / "prompt" / "system.txt"
CHIP = "{{#context#}}"
MUST_CONTAIN = [  # fixed sentences and anchors whose loss would be a regression (v5.5.1)
    "上海航線目前旅客運送暫停，官方未公告再開時間；這項資料不代表現在可以購買或搭乘。",
    "上海航路の旅客輸送は現在休止中で、再開時期は公式に発表されていません。この情報は、現在ご購入・ご乗船いただけることを意味しません。",
    "Passenger service on the Shanghai route is currently suspended, and no official resumption date has been announced.",
    "# 名稱對照", "# 輸出格式", "# 輸出前最後檢查：回答語言與名稱",
    "中文：來源：<URL>（確認日期：YYYY-MM-DD）", "日本語：出典：<URL>（確認日：YYYY-MM-DD）",
]


def load_header_and_body(path: Path):
    text = path.read_text(encoding="utf-8")
    i = text.index("\napp:") + 1 if "\napp:" in text else 0
    return text[:i], text[i:]


def llm_system(doc):
    nodes = [n for n in doc["workflow"]["graph"]["nodes"] if n["data"].get("type") == "llm"]
    if len(nodes) != 1:
        raise SystemExit(f"expected exactly 1 LLM node, found {len(nodes)}")
    sysm = [p for p in nodes[0]["data"]["prompt_template"] if p["role"] == "system"]
    if len(sysm) != 1:
        raise SystemExit("expected exactly 1 system message in the LLM node")
    return sysm[0]


def prompt_text() -> str:
    return PROMPT.read_text(encoding="utf-8").rstrip("\n")


def problems(text: str):
    out = []
    if text.count(CHIP) != 1:
        out.append(f"the retrieval chip {CHIP} appears {text.count(CHIP)} times (must be exactly 1)")
    out += [f"missing: {m[:40]}…" for m in MUST_CONTAIN if m not in text]
    return out


def cmd_check(dsl: Path) -> int:
    bad = problems(prompt_text())
    doc = yaml.safe_load(dsl.read_text(encoding="utf-8"))
    in_dsl = llm_system(doc)["text"].rstrip("\n")
    if in_dsl != prompt_text():
        bad.append("the DSL prompt differs from chatbot/prompt/system.txt (run `python3 tools/dsl.py build`, or the canvas was edited by hand: re-export and compare)")
    retr = [n for n in doc["workflow"]["graph"]["nodes"] if n["data"].get("type") == "knowledge-retrieval"]
    if dsl.resolve() == DSL.resolve():  # the committed file must never carry the real (encrypted) knowledge-base id
        for n in retr:
            if n["data"].get("dataset_ids") != ["REDACTED_DATASET_ID"]:
                bad.append("dataset_ids in the committed DSL are not REDACTED_DATASET_ID")
    feats = doc["workflow"].get("features", {})
    sug = (feats.get("suggested_questions_after_answer") or {}).get("prompt", "")
    if len(sug) > 1000:
        bad.append(f"suggestion prompt is {len(sug)} characters; Dify keeps only 1000 and cuts the rest")
    if (feats.get("opening_statement") or "").rstrip().endswith("For example:"):
        bad.append("opening statement ends with 'For example:' (Dify adds that itself; remove it)")
    if retr and retr[0]["data"].get("multiple_retrieval_config", {}).get("top_k") != 4:
        bad.append("knowledge retrieval top_k is not 4")
    for b in bad:
        print("FAIL", b)
    print("OK" if not bad else f"{len(bad)} problem(s)", f"(version {(PROMPT.parent / 'VERSION').read_text().strip()})")
    return 1 if bad else 0


def cmd_build() -> int:
    bad = problems(prompt_text())
    if bad:
        print("\n".join("FAIL " + b for b in bad)); return 1
    header, body = load_header_and_body(DSL)
    doc = yaml.safe_load(body)
    node = llm_system(doc)
    if node["text"].rstrip("\n") == prompt_text():
        print("DSL already matches system.txt; nothing to write"); return cmd_check(DSL)
    node["text"] = prompt_text()
    DSL.write_text(header + yaml.dump(doc, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    print("wrote", DSL.relative_to(ROOT)); return cmd_check(DSL)


def cmd_paste() -> int:
    bad = problems(prompt_text())
    if bad:
        print("\n".join("FAIL " + b for b in bad), file=sys.stderr); return 1
    sys.stdout.write(prompt_text())
    return 0


def cmd_blocks() -> int:
    t = prompt_text()
    before, after = t.split(CHIP)
    print("===== BLOCK 1 (select from the top to the line '# 知識庫檢索結果', paste) =====")
    print(before.rstrip("\n"))
    print("\n===== (keep the blue chip as it is) =====\n")
    print("===== BLOCK 2 (select everything after the chip, paste) =====")
    print(after.strip("\n"))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "build", "paste", "blocks"])
    ap.add_argument("--dsl", default=str(DSL))
    a = ap.parse_args()
    sys.exit({"check": lambda: cmd_check(Path(a.dsl)), "build": cmd_build, "paste": cmd_paste, "blocks": cmd_blocks}[a.command]())
