# knowledge/ directory

Place your **PDF**, **TXT**, or **HTML** files here. Then run:

```bash
python ingest.py --algo tfidf --top_k 4
# or, if you've installed sentence-transformers:
# python ingest.py --algo sbert --model all-MiniLM-L6-v2
```

Suggested open-access sources to download manually (keep attribution in metadata):
- Merck/MSD Manual (Professional Edition) — topic pages (e.g., asthma, headache, chest pain)
- NCBI Bookshelf (StatPearls chapters; Clinical Methods)
- MedlinePlus condition pages
- WHO fact sheets
- CDC Yellow Book chapters (travel medicine)

> Do **not** add paywalled textbooks unless you have the right to use them; and don’t redistribute third-party content in public repos without permission.
