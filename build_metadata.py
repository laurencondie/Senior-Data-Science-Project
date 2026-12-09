"""Build JSON metadata from the CDC 2025 BRFSS HTML codebook."""
from pathlib import Path
import json
from brfss_tools.parser import parse_codebook

ROOT = Path(__file__).resolve().parent
CODEBOOK = ROOT / "codebook25_llcp-v2-508.html"
OUT_DIR = ROOT / "metadata"
OUT_FILE = OUT_DIR / "brfss_2025_questions.json"

if not CODEBOOK.exists():
    raise FileNotFoundError(
        f"Could not find {CODEBOOK.name}. Put the CDC HTML codebook beside this script."
    )

records = parse_codebook(CODEBOOK)
OUT_DIR.mkdir(exist_ok=True)
OUT_FILE.write_text(
    json.dumps(list(records.values()), indent=2, ensure_ascii=False),
    encoding="utf-8"
)
print(f"Created metadata for {len(records):,} variables.")
print(f"Saved to: {OUT_FILE}")
