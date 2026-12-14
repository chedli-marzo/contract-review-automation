"""Spike #4: count model quotes that match the contract text, by the rule v1 will use.

Normalized exact match, then fuzzy match at 95% or more. Run after run.py, from the repo root:

    python spikes/004-local-models/quotes.py
"""

import difflib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TXT_DIR = ROOT / "data/cuad/CUAD_v1/full_contract_txt"
OUT_DIR = ROOT / "data/spikes/004"
CONTRACTS = [
    line.split("#")[0].strip()
    for line in (Path(__file__).parent / "contracts.txt").read_text().splitlines()
    if line.split("#")[0].strip()
]
SAME = str.maketrans({"‑": "-", "–": "-", "—": "-", "‘": "'", "’": "'", "“": '"', "”": '"'})


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.translate(SAME)).strip().lower()


def best_ratio(q: str, text: str) -> float:
    # ponytail: anchors on the first 12-char seed found in the text; a real matcher lands in api/ with v1.
    best = 0.0
    for i in range(0, max(1, len(q) - 12), 6):
        for m in re.finditer(re.escape(q[i : i + 12]), text):
            start = max(0, m.start() - i)
            best = max(best, difflib.SequenceMatcher(None, q, text[start : start + len(q)]).ratio())
        if best:
            return best
    return best


for model_dir in sorted(p for p in OUT_DIR.iterdir() if p.is_dir()):
    total = matched = 0
    for name in CONTRACTS:
        text = norm((TXT_DIR / name).read_text(errors="replace"))
        out = json.loads(json.loads((model_dir / f"{name}.json").read_text())["message"]["content"])
        found = 0
        for field, clause in out.items():
            for q in clause["quotes"]:
                qn = norm(q).strip('"').strip()
                ok = qn in text or best_ratio(qn, text) >= 0.95
                found += ok
                if not ok:
                    print(f"   miss {model_dir.name} {name[:20]} {field}: {qn[:80]}")
        print(f"{model_dir.name} {name[:20]}: {found}/{sum(len(c['quotes']) for c in out.values())}")
        total += sum(len(c["quotes"]) for c in out.values())
        matched += found
    print(f"== {model_dir.name}: {matched}/{total} quotes found in the contract\n")
