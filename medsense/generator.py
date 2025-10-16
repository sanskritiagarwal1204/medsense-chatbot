from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple
from .utils import sentences

@dataclass
class Generator:
    max_chars: int = 1400

    def compose(self, question: str, snippets: List[Tuple[str,str,str]], triage: dict) -> str:
        bullets = []
        for text, source, url in snippets:
            sents = sentences(text)
            if not sents:
                continue
            out = sents[0]
            if len(out) < 140 and len(sents) > 1:
                out += " " + sents[1]
            cite = f"{source}" + (f" — {url}" if url else "")
            bullets.append(f"- {out} *(Source: {cite})*")
        core = "Here’s general information that may help; it isn’t a diagnosis or treatment plan:\n\n" + "\n".join(bullets[:6])
        triage_line = f"**Triage suggestion:** **{triage['level']}**."
        if triage.get("reasons"):
            triage_line += " _Reasons_: " + "; ".join(triage["reasons"]) + "."
        next_steps = ("\n\n**Next steps:** Rest, hydrate, and monitor for red‑flag symptoms (rapidly worsening issues, severe pain, breathing difficulty). "
                      "Seek in‑person care if concerning signs occur.")
        return (core + "\n\n" + triage_line + next_steps)[: self.max_chars]
