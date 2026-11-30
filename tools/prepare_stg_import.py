#!/usr/bin/env python3
"""Copy everything that has to be imported/uploaded into the STG app to one local folder (outside git).

  python3 tools/prepare_stg_import.py "/mnt/c/Users/Owner/Desktop/Dify_關西渡輪RAG/02_STG/匯入用（由repo產生，可刪）"

Creates a NEW sub-folder in the target, named  YYYYMMDD-HHMM_<prompt version>_<branch>_<commit>  (older ones are kept;
delete them by hand when no longer needed). Inside it:
  知識庫文件/        knowledge/*.md of the CURRENT branch, one file per upload (free plan: one file at a time)
  提示詞/system.txt  the whole system prompt, to paste in one block into the STG LLM node
  README.txt         what is where, which git commit/branch it came from, what to do
It never talks to Dify and never touches the PROD app.
"""
import shutil, subprocess, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__); return 2
    base = Path(sys.argv[1])
    version = (ROOT / "chatbot" / "prompt" / "VERSION").read_text().strip()
    dirty = bool(git("status", "--porcelain", "--", "knowledge", "chatbot/prompt/system.txt", "chatbot/prompt/VERSION"))
    name = f"{datetime.now():%Y%m%d-%H%M}_{version}_{git('branch', '--show-current')}_{git('rev-parse', '--short', 'HEAD')}" + ("_未提交變更" if dirty else "")
    out = base / name
    for sub in ("知識庫文件", "提示詞"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    kn = sorted((ROOT / "knowledge").glob("*.md"))
    for f in kn:
        shutil.copy2(f, out / "知識庫文件" / f.name)
    shutil.copy2(ROOT / "chatbot" / "prompt" / "system.txt", out / "提示詞" / "system.txt")
    (out / "README.txt").write_text(
        f"STG 匯入用檔案（{datetime.now():%Y-%m-%d %H:%M}，由 tools/prepare_stg_import.py 產生，不是 git）\n"
        f"來源：分支 {git('branch', '--show-current')}、commit {git('rev-parse', '--short', 'HEAD')}{'（工作區有未提交變更）' if dirty else ''}；提示詞 {version}\n\n"
        "1) 知識庫文件/ ：到 STG 知識庫「新增文件」，一次上傳一份（免費方案限制）。\n"
        "   分段：常規、識別符號 \\n\\n、最大長度 1500、重疊 50、高品質索引、gemini-embedding-2、向量檢索。\n"
        "   上傳新版前，先刪掉知識庫裡同名的舊文件，等「嵌入已完成」。\n"
        "（這個資料夾是由 repo 複製出來的，不是正本；用完可以刪。）\n"
        "2) 提示詞/system.txt ：STG 的 LLM 節點 SYSTEM 欄位全選 → 貼上（一整塊）→ 確認藍色「上下文」標籤。\n"
        "3) 只動 STG，PROD 不要貼。\n", encoding="utf-8")
    print(f"wrote {len(kn)} knowledge files + prompt {version} to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
