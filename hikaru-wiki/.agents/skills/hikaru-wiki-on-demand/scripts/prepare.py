"""Prepare only Superagent's offline scanner, never the agent skill itself."""
import hashlib
import io
from pathlib import Path
import subprocess
import tarfile

REV = "cec5c9d99a86ae81041a89eee60f72ecb4d9cb1e"
SHA = "0d74a1720ca89f576e4fde6c1cf2a12274e843a982ed8bb57059c4661155661f"
DEST = Path(__file__).resolve().parent / "superagent"
FILES = ["scripts/scan.py", "scripts/analyzers.py", "scripts/yara_lite.py",
         "rules/malware.yar", "rules/skill_threats.yar", "rules/webshells.yar"]

if __name__ == "__main__":
    data = subprocess.check_output([
        "/usr/bin/sandbox-exec", "-p",
        '(version 1)(allow default)(deny file-write*)(deny file-read* (subpath "/Users"))',
        "/usr/bin/curl", "-qfsS", "--max-time", "45", "--max-filesize", "2000000",
        f"https://codeload.github.com/superagent-ai/skills/tar.gz/{REV}"
    ], env={}, cwd="/private/tmp")
    if hashlib.sha256(data).hexdigest() != SHA:
        raise SystemExit("Superagent archive hash mismatch")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for name in [*FILES, "LICENSE"]:
            src = name if name == "LICENSE" else "skills/skill-security/" + name
            item = archive.getmember(f"skills-{REV}/{src}")
            if not item.isfile():
                raise ValueError(src)
            dest = DEST / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(archive.extractfile(item).read())
    print("Superagent", REV)
