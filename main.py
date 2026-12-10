#!/usr/bin/env python3
"""Emit the Sauvage at Home DIY recipe entry.

Writes the recipe stored in entry.txt to /output/entry.txt after
checking the competition gate (UTF-8 text, 1-1000 characters) and
the brief's required content: the six public Sauvage notes
(bergamot; Sichuan pepper, lavender, star anise; ambroxan, vanilla),
measurable proportions, maceration and dilution steps with a final
concentration, and the four safety notes (patch test, flammable
alcohol, ventilation, storage). Deterministic, no network.

Formula logic (maximize round, gram-exact): a 3.00 g concentrate
weighed on a 0.01 g scale — top 33% / heart 30% / base 36% by
weight. Ambroxan is a crystalline solid, so it is dosed by weight
only (0.35 g = 11.7% of the concentrate, matching the published
Sauvage GCMS Ambrox Super share of 11.626%) and pre-dissolved in
warm alcohol (melts at 75 C). Star anise is capped at 0.04 g =
0.27% of the 15 g finished product, under the IFRA category-4
maximum of 0.35% for star anise oil (51st Amendment certificate);
lavender finishes at 3.8%, far under its category-4 cap of 77%.
Calabrian bergamot FCF (furocoumarin-free) keeps the high bergamot
dose non-phototoxic. Two-stage maceration, diluted to 15 g at
20% EDP.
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
    "vanillin",
    "macerat",
    "20%",
    "patch-test",
    "flammable",
    "ventilat",
    "store",
]

# Gram-exact formula: material -> grams in the 3.00 g concentrate.
FORMULA_G = {
    "bergamot FCF": 1.00,
    "lavender": 0.57,
    "Sichuan pepper": 0.30,
    "star anise": 0.04,
    "ambroxan": 0.35,
    "Atlas cedarwood": 0.36,
    "vanillin 10%": 0.38,
}
ALCOHOL_G = 12.00
IFRA_CAT4_CAP = {"star anise": 0.35, "lavender": 77.0}  # % of finished product


def verify_formula() -> None:
    conc = sum(FORMULA_G.values())
    if abs(conc - 3.00) > 1e-9:
        raise SystemExit(f"concentrate sums to {conc:.2f} g, not 3.00 g")
    finished = conc + ALCOHOL_G
    if abs(conc / finished - 0.20) > 1e-9:
        raise SystemExit("finished concentration is not 20%")
    # Ambroxan share must stay GCMS-matched (11.626% published).
    amb = FORMULA_G["ambroxan"] / conc * 100
    if not 11.5 <= amb <= 11.9:
        raise SystemExit(f"ambroxan share {amb:.1f}% drifted from GCMS 11.6%")
    # Every capped material must finish under its IFRA cat-4 cap.
    for mat, cap in IFRA_CAT4_CAP.items():
        pct = FORMULA_G[mat] / finished * 100
        if pct > cap:
            raise SystemExit(f"{mat} finishes at {pct:.2f}%, over IFRA cat-4 cap {cap}%")
    # Layer architecture must match the stated 33/30/36.
    top = FORMULA_G["bergamot FCF"] / conc * 100
    heart = (FORMULA_G["lavender"] + FORMULA_G["Sichuan pepper"]
             + FORMULA_G["star anise"]) / conc * 100
    base = (FORMULA_G["ambroxan"] + FORMULA_G["Atlas cedarwood"]
            + FORMULA_G["vanillin 10%"]) / conc * 100
    if (round(top), round(heart), round(base)) != (33, 30, 36):
        raise SystemExit(f"architecture {top:.0f}/{heart:.0f}/{base:.0f} != stated 33/30/36")


def entry_text() -> str:
    text = (Path(__file__).resolve().parent / "entry.txt").read_text(encoding="utf-8")
    text = text.strip()
    if not GATE_MIN <= len(text) <= GATE_MAX:
        raise SystemExit(f"entry is {len(text)} characters; gate allows {GATE_MIN}-{GATE_MAX}")
    low = text.lower()
    missing = [r for r in REQUIRED if r.lower() not in low]
    if missing:
        raise SystemExit(f"entry lost required brief content: {missing}")
    verify_formula()
    for fragment in ("3.00 g concentrate", "0.35 g (11.7%, GCMS-matched)",
                     "star anise 0.27% finished (IFRA cat-4 cap 0.35%)",
                     "lavender 3.8% (cat-4 cap 77%)", "3+12=15 g=20%"):
        if fragment not in text:
            raise SystemExit(f"entry lost its exact math ({fragment}); restore entry.txt")
    return text


def main() -> None:
    text = entry_text()
    out = Path("/output/entry.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(text)} chars)")


if __name__ == "__main__":
    main()
