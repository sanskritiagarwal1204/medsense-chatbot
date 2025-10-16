# Ingest PDFs/TXT/HTML under knowledge/ into data/knowledge_chunks.parquet
# Optionally builds an embeddings-based store if sentence-transformers is installed.
import argparse, re, os, hashlib
from pathlib import Path
from datetime import datetime
import pandas as pd

try:
    from pypdf import PdfReader
except Exception:
    PdfReader = None

def clean(txt: str) -> str:
    txt = re.sub(r"\s+", " ", txt or "").strip()
    return txt

def chunk_text(text, max_chars=1000):
    sents = re.split(r"(?<=[.!?])\s+", text)
    out, cur = [], ""
    for s in sents:
        if len(cur) + len(s) + 1 > max_chars and cur:
            out.append(cur.strip())
            cur = s
        else:
            cur += (" " if cur else "") + s
    if cur.strip():
        out.append(cur.strip())
    return [c for c in out if len(c) > 200]

def read_pdf(path: Path) -> str:
    if PdfReader is None:
        raise RuntimeError("Install pypdf to ingest PDFs: pip install pypdf")
    reader = PdfReader(str(path))
    return " ".join([p.extract_text() or "" for p in reader.pages])

def read_html(path: Path) -> str:
    # Minimal text extraction: strip tags with regex (for simplicity).
    # For best results, pre-clean with readability-lxml, or paste plain text.
    raw = path.read_text(encoding="utf-8", errors="ignore")
    txt = re.sub(r"<script.*?</script>", " ", raw, flags=re.S|re.I)
    txt = re.sub(r"<style.*?</style>", " ", txt, flags=re.S|re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    return txt

def hash_text(t: str) -> str:
    import hashlib
    return hashlib.sha1((t or "").encode("utf-8")).hexdigest()[:12]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--knowledge_dir", default="knowledge", help="Folder with PDFs/TXT/HTML")
    ap.add_argument("--algo", default="tfidf", choices=["tfidf","bm25","sbert"], help="Default retrieval algo to use after ingest")
    ap.add_argument("--top_k", type=int, default=4)
    ap.add_argument("--model", default="all-MiniLM-L6-v2", help="Sentence-Transformers model name (if using sbert)")
    args = ap.parse_args()

    root = Path(__file__).resolve().parent
    kdir = root / args.knowledge_dir
    kdir.mkdir(exist_ok=True, parents=True)

    rows = []
    for path in kdir.rglob("*"):
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        if ext not in [".pdf", ".txt", ".html", ".htm"]:
            continue
        try:
            if ext == ".pdf":
                text = read_pdf(path)
            elif ext in [".html", ".htm"]:
                text = read_html(path)
            else:
                text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            print(f"[skip] {path.name}: {e}")
            continue

        text = clean(text)
        chunks = chunk_text(text, max_chars=1000)
        src = path.stem
        url = ""  # you can edit to add canonical source URL
        ts = datetime.utcfromtimestamp(path.stat().st_mtime).date().isoformat()
        for c in chunks:
            rows.append({"text": c, "source": src, "url": url, "updated": ts})

    outdir = root / "data"
    outdir.mkdir(exist_ok=True, parents=True)
    out = outdir / "knowledge_chunks.parquet"

    df = pd.DataFrame(rows, columns=["text","source","url","updated"]) if rows else pd.DataFrame(columns=["text","source","url","updated"])
    df.to_parquet(out, index=False)
    print(f"Wrote chunks: {len(df)} to {out}")

    # Update config.yaml to preferred algo
    cfg_path = root / "config.yaml"
    if cfg_path.exists():
        import yaml
        cfg = yaml.safe_load(cfg_path.read_text())
        cfg.setdefault("retriever", {})["algo"] = args.algo
        cfg.setdefault("retriever", {})["top_k"] = int(args.top_k)
        if args.algo == "sbert":
            cfg["retriever"]["sbert_model"] = args.model
        cfg_path.write_text(yaml.dump(cfg), encoding="utf-8")
        print(f"Updated {cfg_path} with retriever.algo={args.algo} top_k={args.top_k}")

if __name__ == "__main__":
    main()
