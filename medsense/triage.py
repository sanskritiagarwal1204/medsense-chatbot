from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List
import re

RED_FLAG_PATTERNS = [
    r"chest pain", r"severe shortness of breath", r"can't breathe", r"worst headache", r"fainting",
    r"uncontrolled bleeding", r"stiff neck", r"confusion", r"weakness on one side", r"blue lips",
    r"trouble speaking", r"vision loss"
]

@dataclass
class TriageConfig:
    severity_threshold_primary: int = 4
    severity_threshold_urgent: int = 8

@dataclass
class Triage:
    cfg: TriageConfig

    def evaluate(self, text: str, severity: int | None, duration_days: int | None, age_group: str | None):
        t = text.lower()
        reasons: List[str] = []
        level = "self-care"
        if any(re.search(p, t) for p in RED_FLAG_PATTERNS):
            level = "urgent/emergency"
            reasons.append("Red‑flag symptoms mentioned")
        if severity is not None:
            if severity >= self.cfg.severity_threshold_urgent:
                level = "urgent/emergency"
                reasons.append(f"High severity ({severity}/10)")
            elif severity >= self.cfg.severity_threshold_primary and level != "urgent/emergency":
                level = "primary care (24–48h)"
                reasons.append(f"Moderate severity ({severity}/10)")
        if duration_days is not None and duration_days >= 7 and level == "self-care":
            level = "primary care (24–48h)"
            reasons.append(f"Prolonged duration ({duration_days} days)")
        if age_group and age_group.lower().startswith("child") and level != "urgent/emergency":
            if duration_days and duration_days >= 3 and level == "self-care":
                level = "primary care (24–48h)"
                reasons.append("Child with symptoms >3 days")
        return {"level": level, "reasons": reasons}
