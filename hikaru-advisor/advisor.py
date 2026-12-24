"""Orca's Codex composer prediction. Never submit a turn or record input."""

from hashlib import sha256
from pathlib import Path

ORIGINAL_SHA256 = "0749b7a93eeff399c0d36ffbeb5777d6202a7a5743a29e9c87044033523e81d6"
PROMPT = Path(__file__).resolve().with_name("prompt.txt")


def replacement_for(prompt):
    if sha256(prompt.encode("utf-8")).hexdigest() != ORIGINAL_SHA256:
        return None
    try:
        return PROMPT.read_text(encoding="utf-8").strip() or None
    except (OSError, UnicodeError):
        return None
