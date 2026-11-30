#!/usr/bin/env python3
"""公開 repo 推送前檢查：找個資、本機路徑、常見金鑰格式。只用標準函式庫。

用法：
  python3 tools/check_public.py --staged     # pre-commit：只看這次要 commit 的內容
  python3 tools/check_public.py --all        # 目前所有追蹤中的檔案
  python3 tools/check_public.py --history    # 整個 git 歷史（每個 commit 新增的行）

金鑰掃描的主力是 gitleaks（CI 與 pre-commit 都會跑）；這支腳本補 gitleaks 不管的個資，
並在沒裝 gitleaks 的電腦上擋最常見的金鑰格式。

自己的真名、本機帳號、公司名稱等不能寫進 repo，所以放在本機的 .public-denylist
（已在 .gitignore，一行一個字串，不分大小寫），或環境變數 SKILLHUB_DENYLIST（逗號分隔）。
誤判可在該行加上 `public-check: allow`。
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 範例文件裡常用的佔位帳號，不算個資
PLACEHOLDER_USERS = {"you", "me", "user", "username", "name", "your-name", "yourname", "runner", "example",
                     "$user", "${user}", "<you>", "<user>", "<name>", "...", "…", "shared", "ubuntu", "root"}
ALLOWED_EMAIL_DOMAINS = ("users.noreply.github.com", "noreply.github.com", "anthropic.com", "example.com",
                         "example.org", "example.net")

RULES = [
    ("macOS 家目錄路徑", re.compile(r"/Users/([^/\s\"'`<>)]+)")),
    ("Linux 家目錄路徑", re.compile(r"/home/([^/\s\"'`<>)]+)")),
    ("Windows 家目錄路徑", re.compile(r"[A-Za-z]:\\\\?Users\\\\?([^\\\s\"'`<>]+)", re.I)),
    ("Email", re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}")),
    ("內網 IP", re.compile(r"\b(10\.\d{1,3}|192\.168|172\.(1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b")),
    ("台灣手機號碼", re.compile(r"(?<![\d.])09\d{2}-?\d{3}-?\d{3}(?![\d.])")),
    ("私鑰", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("Anthropic/OpenAI key", re.compile(r"\bsk-(ant-)?[A-Za-z0-9_-]{20,}")),
    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Slack token / webhook", re.compile(r"xox[abposr]-[A-Za-z0-9-]{10,}|hooks\.slack\.com/services/\S+")),
    ("寫死的密碼/金鑰", re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token)\b\s*[:=]\s*[\"'][^\"'\s$<{]{8,}[\"']")),
]

SKIP_FILES = {"tools/check_public.py"}  # 規則本身
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".gz", ".pdf", ".woff", ".woff2"}


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def denylist() -> list:
    words = [w.strip() for w in os.environ.get("SKILLHUB_DENYLIST", "").split(",") if w.strip()]
    f = ROOT / ".public-denylist"
    if f.exists():
        words += [l.strip() for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    return words


def check_line(line: str, deny: list) -> list:
    if "public-check: allow" in line:
        return []
    hits = []
    for label, rx in RULES:
        for m in rx.finditer(line):
            if label.endswith("家目錄路徑") and m.group(1).lower() in PLACEHOLDER_USERS:
                continue
            if label == "Email" and m.group(0).lower().endswith(ALLOWED_EMAIL_DOMAINS):
                continue
            if label == "Email" and (m.group(0).lower() == "noreply@github.com" or m.group(0).lower().startswith("git@")):
                continue
            hits.append((label, m.group(0)))
    low = line.lower()
    hits += [("本機黑名單字串", w) for w in deny if w.lower() in low]
    return hits


def mask(s: str) -> str:
    return s if len(s) <= 8 else s[:4] + "…" + s[-2:]


def scan(items, deny) -> int:
    """items：(位置, 行內容) 的序列。"""
    n = 0
    for where, line in items:
        for label, val in check_line(line, deny):
            n += 1
            print(f"  ✗ {where}  [{label}] {mask(val)}")
    return n


def staged_lines():
    diff = git("diff", "--cached", "-U0", "--no-color", "--diff-filter=ACMR")
    yield from diff_lines(diff, "")


def diff_lines(diff: str, prefix: str):
    path, ln = None, 0
    for raw in diff.splitlines():
        if raw.startswith("+++ "):
            path = raw[6:] if raw.startswith("+++ b/") else None
        elif raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            ln = int(m.group(1)) if m else 0
        elif raw.startswith("+") and path and path not in SKIP_FILES and Path(path).suffix not in BINARY_EXT:
            yield f"{prefix}{path}:{ln}", raw[1:]
            ln += 1


def all_lines():
    for path in git("ls-files").splitlines():
        p = ROOT / path
        if path in SKIP_FILES or p.suffix in BINARY_EXT or not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            yield f"{path}:{i}", line


def history_lines():
    for sha in git("rev-list", "--all").split():
        diff = git("show", "--format=", "-U0", "--no-color", "--first-parent", sha)
        yield from diff_lines(diff, f"{sha[:7]} ")
    # commit 作者／提交者的 email 也是個資
    for line in git("log", "--all", "--format=%h %ae %ce").splitlines():
        sha, *mails = line.split()
        for m in mails:
            if not m.lower().endswith(ALLOWED_EMAIL_DOMAINS):
                yield f"{sha} commit 作者", m


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--all"
    src = {"--staged": staged_lines, "--all": all_lines, "--history": history_lines}.get(mode)
    if not src:
        print(__doc__)
        return 2
    n = scan(src(), denylist())
    if n:
        print(f"\n找到 {n} 處可能的機敏資料／個資。公開 repo 一旦推上去就會被掃到，請移除後再提交。")
        print("確定是誤判：在該行加上 `public-check: allow`。")
        return 1
    print("✓ 沒有找到個資、本機路徑或常見金鑰格式")
    return 0


if __name__ == "__main__":
    sys.exit(main())
