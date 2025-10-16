# MedSense Pro — RAG-Ready Medical Chatbot (Streamlit)

**Domain:** General medicine symptom guidance & triage (non‑diagnostic)  
**UI/Deployment:** Streamlit (local/VS Code, Colab, optional Docker)  
**Retrieval:** TF‑IDF/BM25 by default; optional **embeddings** (Sentence-Transformers) for neural vector search  
**Ingestion:** Add PDFs/TXT/HTML into `knowledge/` and run `python ingest.py` to build your knowledge store

>  **Important:** This chatbot provides **general information only** and is **not a substitute for professional medical advice, diagnosis or treatment**. If you think you may be experiencing a medical emergency, call your **local emergency number** immediately.

---

## Quickstart

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the URL (usually http://localhost:8501).

---

## Bring your own knowledge (RAG)

1. Put PDFs, TXT or HTML files into `knowledge/` (nested folders allowed).  
2. Run the ingestion script:
```bash
python ingest.py --algo tfidf --top_k 4
# (optional) if you installed sentence-transformers:
# python ingest.py --algo sbert --model all-MiniLM-L6-v2
```
This creates `data/knowledge_chunks.parquet` and a persisted vector index under `store/`.

3. Pick the retriever in the UI sidebar or set it in `config.yaml`:
```yaml
retriever:
  algo: tfidf  # tfidf | bm25 | sbert
  top_k: 4
  sbert_model: all-MiniLM-L6-v2
```

> **Licensing:** This repo ships **no third-party copy** of medical content. Use `ingest.py` to ingest open-access sources you personally fetch (e.g., Merck Manual, NCBI Bookshelf, MedlinePlus, WHO), keeping attribution in metadata. See `knowledge/README.md` for a starter list.

---

## Structure

```
medsense-pro/
├─ app.py
├─ config.yaml
├─ requirements.txt
├─ README.md
├─ knowledge/                 # put PDFs/TXT/HTML here
│  ├─ README.md
│  └─ samples/ (small placeholders)
├─ data/
│  ├─ medical_knowledge.csv   # starter curated KB
│  └─ knowledge_chunks.parquet (created by ingest.py)
├─ store/                     # vector indices get saved here
├─ medsense/
│  ├─ __init__.py
│  ├─ chatbot.py
│  ├─ retriever.py
│  ├─ triage.py
│  ├─ safety.py
│  ├─ knowledge_base.py
│  ├─ utils.py
│  └─ store_io.py
├─ ingest.py                  # CLI: build chunks + vector indices from 'knowledge/'
├─ run.py
├─ run.sh / run.bat
└─ tests/
   ├─ test_retriever.py
   ├─ test_safety.py
   └─ test_triage.py
```

---

## Colab snippet

```python
%cd /content/medsense-pro
!pip -q install -r requirements.txt
# (optional) embeddings
# !pip -q install sentence-transformers
!python ingest.py --algo tfidf --top_k 4
!streamlit run app.py --server.headless true --server.port 8501 &
from google.colab import output
output.serve_kernel_port_as_iframe(8501, title='MedSense Pro')
```

---

## Tests
```bash
pip install pytest
python -m pytest -q
```
