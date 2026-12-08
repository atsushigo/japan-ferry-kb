#!/usr/bin/env python3
"""Deploy the repo's Dify DSL to the STG app with difyctl (never to PROD).

  python3 tools/deploy_stg.py --dry-run     show what would change, write nothing
  python3 tools/deploy_stg.py               import into the STG draft, then publish it

Needs: difyctl logged in (`difyctl login --server https://cloud.dify.ai`, valid 14 days) and in .env:
  DIFY_STG_APP_ID, DIFY_PROD_APP_ID, DIFY_WORKSPACE_ID   (ids, not secrets)

Safety (all checked before any write):
  - the target id must be DIFY_STG_APP_ID, must differ from DIFY_PROD_APP_ID, and the app's name must contain "STG"
  - `python3 tools/dsl.py check` must pass (prompt == chatbot/prompt/system.txt, chip, fixed sentences, REDACTED ids)
  - the repo DSL carries REDACTED_DATASET_ID; the STG knowledge-base ids and the STG app name are taken from the
    STG app's own current export, so the STG knowledge base is never replaced by anything from the repo
  - the import is based on the exported draft_hash: it fails if the STG draft was edited in the canvas meanwhile
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evaluation"))
from run_chat import load_dotenv  # noqa: E402

DSL = ROOT / "chatbot" / "kansai-ferry-guide.app.yaml"


def difyctl(*args):
    exe = shutil.which("difyctl") or str(Path.home() / ".local" / "bin" / "difyctl")
    p = subprocess.run([exe, *args], capture_output=True, text=True)
    out = p.stdout.strip()
    try:
        data = json.loads(out) if out else {}
    except json.JSONDecodeError:
        data = {"raw": out}
    if p.returncode != 0:
        raise SystemExit(f"difyctl {' '.join(args[:3])} failed (exit {p.returncode}): {(p.stderr or out)[:400]}")
    return data


def nodes(doc):
    return {n["id"]: n for n in doc["workflow"]["graph"]["nodes"]}


def norm(x):
    """Dify normalises a draft on import (adds null fields, vision.configs): ignore that noise when diffing."""
    if isinstance(x, dict):
        d = {k: norm(v) for k, v in x.items() if v is not None}
        if d.get("enabled") is False and "configs" in d and set(d) <= {"enabled", "configs"}:
            d.pop("configs")
        return d
    if isinstance(x, list):
        return [norm(v) for v in x]
    return x


def summarize_diff(old, new):
    """Human summary of what changes in the STG draft (nodes added/removed/changed, prompt, features)."""
    a, b = nodes(old), nodes(new)
    lines = []
    for i in sorted(set(a) | set(b)):
        if i not in b: lines.append(f"  - node removed: {a[i]['data'].get('title')}")
        elif i not in a: lines.append(f"  + node added:   {b[i]['data'].get('title')}")
        elif norm(a[i]["data"]) != norm(b[i]["data"]):
            keys = sorted(k for k in set(a[i]["data"]) | set(b[i]["data"]) if norm(a[i]["data"].get(k)) != norm(b[i]["data"].get(k)))
            lines.append(f"  ~ node changed: {b[i]['data'].get('title')} ({', '.join(keys)})")
    for k in ("features", "environment_variables", "conversation_variables"):
        if old["workflow"].get(k) != new["workflow"].get(k): lines.append(f"  ~ workflow.{k} changed")
    if old["app"].get("description") != new["app"].get("description"): lines.append("  ~ app description changed")
    return lines or ["  (no differences)"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--note", default="", help="version note for the published version")
    a = ap.parse_args()
    load_dotenv(ROOT / ".env")
    stg, prod, ws = (os.environ.get(k, "") for k in ("DIFY_STG_APP_ID", "DIFY_PROD_APP_ID", "DIFY_WORKSPACE_ID"))
    if not (stg and prod and ws):
        raise SystemExit("set DIFY_STG_APP_ID, DIFY_PROD_APP_ID and DIFY_WORKSPACE_ID in .env")
    if stg == prod:
        raise SystemExit("DIFY_STG_APP_ID equals DIFY_PROD_APP_ID: refusing")

    r = subprocess.run([sys.executable, str(ROOT / "tools" / "dsl.py"), "check"], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode != 0:
        raise SystemExit("dsl.py check failed: fix the repo first")

    info = difyctl("describe", "console_app", "--app-id", stg)
    app_name = (info.get("info") or {}).get("name") or ""
    if (info.get("info") or {}).get("id") != stg:
        raise SystemExit("describe returned a different app id: refusing")
    if "STG" not in app_name:
        raise SystemExit(f"target app name {app_name!r} does not contain 'STG': refusing")
    print(f"target: {app_name}")

    exp = difyctl("export", "console_app", "dsl", "--app-id", stg)
    cur = yaml.safe_load(exp["data"]); draft_hash = exp["draft_hash"]
    new = yaml.safe_load(DSL.read_text(encoding="utf-8"))
    # keep STG's own identity: knowledge base ids and app name/description
    stg_ds = [n["data"]["dataset_ids"] for n in cur["workflow"]["graph"]["nodes"] if n["data"].get("type") == "knowledge-retrieval"]
    new_ret = [n for n in new["workflow"]["graph"]["nodes"] if n["data"].get("type") == "knowledge-retrieval"]
    if len(stg_ds) != len(new_ret) or any(not d or "REDACTED" in str(d) for d in stg_ds):
        raise SystemExit("cannot map STG knowledge-base ids (node count differs or ids missing in the STG export)")
    for n, ids in zip(new_ret, stg_ds):
        n["data"]["dataset_ids"] = ids
    new["app"]["name"] = cur["app"]["name"]
    # compare with the current STG draft
    print("changes to the STG draft:"); print("\n".join(summarize_diff(cur, new)))
    text = yaml.dump(new, allow_unicode=True, sort_keys=False, width=120)
    chk = difyctl("check", "console_app", "dsl", "--workspace-id", ws, "--app-id", stg, "--yaml-content", text)
    print("difyctl check:", json.dumps(chk, ensure_ascii=False)[:300])
    if a.dry_run:
        print("dry run: nothing written"); return 0
    res = difyctl("import", "console_app", "dsl", "--workspace-id", ws, "--mode", "yaml-content", "--yaml-content", text,
                  "--app-id", stg, "--draft-hash", draft_hash)
    print("import:", json.dumps(res, ensure_ascii=False)[:400])
    if str(res.get("status", "")).lower() not in ("completed", "completed-with-warnings", "success", ""):
        raise SystemExit("import did not complete (status above); nothing published")
    ver = (ROOT / "chatbot" / "prompt" / "VERSION").read_text().strip()
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    pub = difyctl("publish", "console_app", "--app-id", stg, "--marked-name", f"{ver} {commit}", "--marked-comment", a.note or f"deploy_stg.py {ver} {commit}")
    print("published:", json.dumps(pub, ensure_ascii=False)[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main())
