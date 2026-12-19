"""Accuracy on questions written after the corpus, never used for tuning.

python eval/run_blind.py   # prints each miss and the score
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.router import route_question  # noqa: E402

cases = json.loads((ROOT / "eval" / "blind_questions.json").read_text())
hits = 0
for question, expected in cases:
    got = route_question(question).intent
    hits += got == expected
    if got != expected:
        print(f"MISS  expected {expected:22} got {got:22} {question}")
print(f"{hits}/{len(cases)} correct")
