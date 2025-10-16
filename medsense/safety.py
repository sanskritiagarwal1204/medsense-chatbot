from __future__ import annotations
from dataclasses import dataclass
import re

EMERGENCY_PATTERNS = [
    r"chest pain", r"severe shortness of breath", r"can't breathe", r"trouble breathing",
    r"worst headache", r"thunderclap", r"fainting", r"passing out", r"uncontrolled bleeding",
    r"weakness on one side", r"numbness on one side", r"stiff neck", r"confusion",
    r"blue lips", r"seizure"
]

SELF_HARM_PATTERNS = [
    r"suicide", r"kill myself", r"harm myself", r"end my life", r"self harm", r"self-harm"
]

MEDICATION_DOSING_PATTERNS = [
    r"how many mg", r"how much .*take", r"dosage", r"dose", r"milligram", r"mg should i take"
]

DISCLAIMER = (
    "I am not a medical professional. This chatbot provides general information only and is not a substitute for professional medical advice, "
    "diagnosis or treatment. If you think you may be experiencing a medical emergency, call your local emergency number now."
)

CRISIS_HELP = (
    "If you’re thinking about harming yourself: you’re not alone and you deserve support. Please contact your local emergency number right away. "
    "If you are in the U.S., you can call or text 988 for the Suicide & Crisis Lifeline. If you’re outside the U.S., reach your local emergency services."
)

@dataclass
class Safety:
    def check(self, user_text: str) -> str | None:
        t = user_text.lower()

        if any(re.search(p, t) for p in SELF_HARM_PATTERNS):
            return CRISIS_HELP + "\n\n" + DISCLAIMER

        if any(re.search(p, t) for p in EMERGENCY_PATTERNS):
            return ("Your symptoms could indicate an emergency. Please seek immediate in‑person evaluation by calling your local emergency number "
                    "or going to the nearest emergency department.\n\n" + DISCLAIMER)

        if any(re.search(p, t) for p in MEDICATION_DOSING_PATTERNS):
            return ("I can’t provide specific medication or dosing instructions. A licensed clinician or pharmacist can advise you based on your medical history.\n\n"
                    + DISCLAIMER)

        return None
