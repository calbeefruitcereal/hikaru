"""Run via ./scan. Exit 0 clean, 1 review, 2 incomplete."""
import hashlib
import json
import os
from pathlib import Path
import signal
import sys

tools = Path(__file__).resolve().parent
vendor = tools / "superagent"
root = Path(sys.argv[1])
if root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
    sys.exit(2)
expected = {}
for line in (tools / "scanner.sha256").read_text().splitlines():
    digest, name = line.split()
    expected[tools / name] = digest
actual = {p: hashlib.sha256(p.read_bytes()).hexdigest()
          for p in vendor.rglob("*") if p.is_file()}
if not actual or actual != expected:
    print("Scanner not ready or modified. Check prepare.py.", file=sys.stderr)
    sys.exit(2)
sys.path.insert(0, str(vendor / "scripts"))
from scan import run_scan, az

def check(p):
    if (not p.is_file() or p.stat().st_nlink != 1 or
            p.suffix.lower() in az.BINARY_EXTS | {".skill"} or
            not 0 < p.stat().st_size <= az.MAX_FILE_BYTES):
        raise ValueError("unsupported file, link or size")
    raw = p.read_bytes()
    if b"\0" in raw or not raw.decode("utf-8").strip():
        raise ValueError("binary or empty")
    report = run_scan(str(p))
    if len(report["components"]) != 1 or raw != p.read_bytes():
        raise ValueError("incomplete scan or changed input")
    hits = [{k: f[k] for k in ("rule_id", "severity", "line")} for f in report["findings"]]
    return dict(status="review" if hits else "clean", findings=hits,
                sha256=hashlib.sha256(raw).hexdigest(), backend=report["yara_backend"])

status = 0
count = 0
for directory, dirs, files in os.walk(root, onerror=lambda err: sys.exit(2)):
    for name in sorted(dirs + files):
        p = Path(directory) / name
        if not p.is_symlink() and p.is_dir():
            continue
        count += 1
        try:
            if p.is_symlink():
                raise ValueError("symlink")
            signal.alarm(30)
            result = check(p)
        except Exception as err:
            result = dict(status="incomplete", reason=type(err).__name__)
        finally:
            signal.alarm(0)
        status = max(status, {"clean": 0, "review": 1, "incomplete": 2}[result["status"]])
        print(json.dumps(dict(file=str(p.relative_to(root)), **result)), flush=True)
sys.exit(status if count else 2)
