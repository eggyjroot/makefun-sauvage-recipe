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
    return text


def main() -> None:
    text = entry_text()
    out = Path("/output/entry.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(text)} chars)")


if __name__ == "__main__":
    main()
