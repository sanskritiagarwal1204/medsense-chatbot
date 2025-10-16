from __future__ import annotations
import re, hashlib, time
from pathlib import Path

def normalize_whitespace(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()

def sentences(text: str):
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p.strip() for p in parts if p.strip()]

def short_id(prefix: str = "sess") -> str:
    h = hashlib.sha256(f"{time.time()}".encode()).hexdigest()[:8]
    return f"{prefix}-{h}"

def project_root() -> Path:
    return Path(__file__).resolve().parents[1]
