"""Spike #4: put each model's answers next to CUAD's, for the manual "fields correct" check.

Run after run.py, from the repo root:

    python spikes/004-local-models/check.py

Writes data/spikes/004/check.md: per contract and field, the CUAD answers, then each model's value and first quote.
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CUAD = ROOT / "data/cuad/CUAD_v1/master_clauses.csv"
OUT_DIR = ROOT / "data/spikes/004"
CONTRACTS = [
    line.split("#")[0].strip()
    for line in (Path(__file__).parent / "contracts.txt").read_text().splitlines()
    if line.split("#")[0].strip()
]
# Our field -> the CUAD answer columns behind it (PRD §5). One CUAD header has a stray space.
FIELDS = {
    "parties": ["Parties-Answer"],
    "term": ["Agreement Date-Answer", "Effective Date-Answer", "Expiration Date-Answer"],
    "renewal": ["Renewal Term-Answer", "Notice Period To Terminate Renewal- Answer"],
    "termination": ["Termination For Convenience-Answer"],
    "liability": ["Cap On Liability-Answer", "Uncapped Liability-Answer"],
}


def main() -> None:
    cuad = {Path(r["Filename"]).stem: r for r in csv.DictReader(CUAD.open(encoding="utf-8", errors="replace"))}
    models = sorted(p.name for p in OUT_DIR.iterdir() if p.is_dir())
    lines = ["# Spike #4: model answers vs CUAD", ""]
    for name in CONTRACTS:
        row = cuad.get(Path(name).stem, {})
        lines += [f"## {name}", ""]
        for field, cols in FIELDS.items():
            lines.append(f"### {field}")
            lines += [f"- CUAD {c.removesuffix('-Answer').removesuffix('- Answer')}: {row.get(c, '?')}" for c in cols]
            for m in models:
                f = OUT_DIR / m / f"{name}.json"
                if not f.exists():
                    continue
                try:
                    clause = json.loads(json.loads(f.read_text())["message"]["content"])[field]
                    quote = (clause.get("quotes") or ["-"])[0][:200]
                    lines.append(f"- **{m}**: {clause.get('value')} · quote: {quote}")
                except (KeyError, TypeError, json.JSONDecodeError):
                    lines.append(f"- **{m}**: (no valid output)")
            lines.append("")
    (OUT_DIR / "check.md").write_text("\n".join(lines))
    print(f"Wrote {OUT_DIR / 'check.md'}")


if __name__ == "__main__":
    main()
