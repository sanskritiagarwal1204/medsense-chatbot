from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List, Tuple
import yaml, datetime, pandas as pd
from .knowledge_base import KnowledgeBase
from .retriever import make_retriever
from .generator import Generator
from .safety import Safety, DISCLAIMER
from .triage import Triage, TriageConfig
from .utils import project_root
from pathlib import Path

@dataclass
class Chatbot:
    config_path: str = "config.yaml"

    def __post_init__(self):
        base_dir = project_root()
        with open(base_dir / self.config_path, "r") as f:
            cfg = yaml.safe_load(f)
        self.cfg = cfg

        # Combine curated CSV and ingested chunks (if present)
        curated = KnowledgeBase().load()
        chunks_path = base_dir / "data" / "knowledge_chunks.parquet"
        if chunks_path.exists():
            extra = pd.read_parquet(chunks_path)
            # expected columns: text, source, url, updated
            extra = extra[["text","source","url","updated"]]
            curated_extra = pd.DataFrame({
                "id": range(curated["id"].max()+1, curated["id"].max()+1+len(extra)),
                "topic": "ingested",
                "text": extra["text"],
                "source": extra["source"],
                "url": extra["url"],
                "updated": extra["updated"],
            })
            self.kb = pd.concat([curated, curated_extra], ignore_index=True)
        else:
            self.kb = curated

        # Build retriever
        algo = cfg.get("retriever",{}).get("algo","tfidf")
        top_k = int(cfg.get("retriever",{}).get("top_k",4))
        model_name = cfg.get("retriever",{}).get("sbert_model","all-MiniLM-L6-v2")
        self.retriever = make_retriever(algo, self.kb["text"].tolist(), k=top_k, model_name=model_name)

        self.generator = Generator()
        tri = cfg.get("triage", {}) or {}
        self.triage = Triage(TriageConfig(
            severity_threshold_primary=int(tri.get("severity_threshold_primary",4)),
            severity_threshold_urgent=int(tri.get("severity_threshold_urgent",8))
        ))
        self.safety = Safety()
        self.history: List[Tuple[str,str]] = []

    def answer(self, question: str, *, severity: int | None = None, duration_days: int | None = None,
               age_group: str | None = None, session_id: str = "session", logging: bool = False) -> Dict[str, Any]:

        # Safety first
        s = self.safety.check(question)
        if s is not None:
            return {"text": s, "citations": [], "triage": {"level":"urgent/emergency","reasons":["Safety guardrail triggered"]}}

        idxs, sims = self.retriever.query(question)
        snippets = []
        citations = []
        for i in idxs:
            row = self.kb.iloc[i]
            text, source, url = row.get("text",""), row.get("source",""), row.get("url","")
            snippets.append((text, source, url))
            citations.append(source if not url else f"{source} — {url}")

        triage = self.triage.evaluate(question, severity, duration_days, age_group)
        text = self.generator.compose(question, snippets, triage) + "\n\n---\n" + DISCLAIMER

        return {"text": text, "citations": citations, "triage": triage}
