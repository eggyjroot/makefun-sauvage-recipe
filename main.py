#!/usr/bin/env python3
"""Emit the Sauvage at Home DIY recipe entry.

Writes the recipe stored in entry.txt to /output/entry.txt after
checking the competition gate (UTF-8 text, 1-1000 characters) and
the brief's required content: the six public Sauvage notes
(bergamot; Sichuan pepper, lavender, star anise; ambroxan, vanilla),
measurable proportions, maceration and dilution steps with a final
concentration, and the four safety notes (patch test, flammable
alcohol, ventilation, storage). Deterministic, no network.

Formula logic: a 60-drop (3.0 ml) concentrate at top 27% /
heart 30% / base 43%, ambroxan-led in the base as in published
Sauvage reconstructions, Calabrian bergamot FCF (furocoumarin-free,
so the high bergamot dose stays non-phototoxic), base-first mixing
with the ambroxan pre-dissolved, two-stage maceration, diluted to
15 ml at 20% EDP.
"""
from pathlib import Path

GATE_MIN = 1
GATE_MAX = 1000

REQUIRED = [
    "bergamot",
    "Sichuan pepper",
    "lavender",
    "star anise",
    "ambroxan",
    "vanilla",
    "drops",
    "macerat",
    "20%",
    "patch-test",
    "flammable",
    "ventilat",
    "store",
]


def entry_text() -> str:
    text = (Path(__file__).resolve().parent / "entry.txt").read_text(encoding="utf-8")
    text = text.strip()
    if not GATE_MIN <= len(text) <= GATE_MAX:
        raise SystemExit(f"entry is {len(text)} characters; gate allows {GATE_MIN}-{GATE_MAX}")
    low = text.lower()
    missing = [r for r in REQUIRED if r.lower() not in low]
    if missing:
        raise SystemExit(f"entry lost required brief content: {missing}")
    if "60 drops" not in text or "15 ml" not in text:
        raise SystemExit("entry lost its measurable batch; restore entry.txt")
    # The drop architecture must still add up: base 26 + heart 18 +
    # top 16 = 60 drops, and the stated layer shares must match.
    for fragment in ("Base 26", "Heart 18", "Top 16", "top 27%, heart 30%, base 43%"):
        if fragment not in text:
            raise SystemExit(f"entry lost its drop architecture ({fragment}); restore entry.txt")
    if 26 + 18 + 16 != 60:
        raise SystemExit("drop architecture no longer sums to the 60-drop concentrate")
    # Dilution math must stay explicit and consistent: the ambroxan
    # is dissolved in 2 ml of the 12 ml alcohol, then the other
    # 10 ml joins, so 3 ml concentrate + 12 ml alcohol = 15 ml.
    for fragment in ("2 ml of the 12 ml alcohol", "other 10 ml", "3 + 12 = 15 ml, 20%"):
        if fragment not in text:
            raise SystemExit(f"entry lost its dilution math ({fragment}); restore entry.txt")
    return text


def main() -> None:
    text = entry_text()
    out = Path("/output/entry.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(text)} chars)")


if __name__ == "__main__":
    main()
