"""Write docs/faq.json from app/faq_data.py (run after editing the corpus)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.faq_data import as_json_records  # noqa: E402

OUT = ROOT / "docs" / "faq.json"


def render() -> str:
    return json.dumps(as_json_records(), indent=2, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    OUT.write_text(render(), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
