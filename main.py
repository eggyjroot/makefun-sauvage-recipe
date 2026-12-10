#!/usr/bin/env python3
"""Emit the Sauvage at Home DIY recipe entry.

Writes the recipe stored in entry.txt to /output/entry.txt after
checking the competition gate (UTF-8 text, 1-1000 characters) and
the brief's required content: the six public Sauvage notes
(bergamot; Sichuan pepper, lavender, star anise; ambroxan, vanilla),
measurable proportions, maceration and dilution steps with a final
concentration, and the four safety notes (patch test, flammable
alcohol, ventilation, storage). Deterministic, no network.

Formula logic (R2 remedial, gram-exact, actives-honest): weigh
3.82 g of materials = 3.01 g actives (star anise and vanillin dosed
as defined 10% stocks in perfumer alcohol, 1+9 g), so the finished
15.00 g is a true 20.07% EDP. The R1 entry counted a 10% vanillin
stock as full actives and really finished at 17.7%; this build
separates gross weight from actives everywhere. Architecture by
actives: top 33% / heart 30% / base 37%. Ambroxan 0.65 g = 21.6%
of actives for an ambroxan-led drydown. Star anise finishes at
0.27% of product, under the IFRA category-4 cap 0.35%, weighed as
0.40 g of 10% stock so a 0.01 g scale error moves it only ~2.5%.
Bergamot FCF 6.7% (pressed-bergamot 0.4% phototoxic cap does not
apply to FCF lots); lavender 3.8% vs cat-4 cap 77%. Tropical
maceration 22-27 C drawer, chill 0-4 C, top-up to 15.00 g after
filtering, settle sign d7+d14, rescue dilution to 16.7%.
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
    "Patch",
    "flammable",
    "ventilat",
    "store",
]

# Gram-exact formula: material -> (grams weighed, actives fraction).
FORMULA = {
    "bergamot FCF": (1.00, 1.0),
    "lavender": (0.57, 1.0),
    "Sichuan pepper": (0.30, 1.0),
    "star anise 10% stock": (0.40, 0.10),
    "ambroxan": (0.65, 1.0),
    "Atlas cedar": (0.40, 1.0),
    "vanillin 10% stock": (0.50, 0.10),
}
ALCOHOL_G = 11.18
IFRA_CAT4_CAP = {"star anise": 0.35, "lavender": 77.0}  # % of finished product


def verify_formula() -> None:
    weighed = sum(g for g, _ in FORMULA.values())
    actives = sum(g * f for g, f in FORMULA.values())
    if abs(weighed - 3.82) > 1e-9 or abs(actives - 3.01) > 1e-9:
        raise SystemExit(f"weighed {weighed:.2f} g / actives {actives:.2f} g != 3.82/3.01")
    finished = weighed + ALCOHOL_G
    if abs(finished - 15.00) > 1e-9:
        raise SystemExit("finished mass is not 15.00 g")
    if abs(actives / finished - 0.2007) > 0.0005:
        raise SystemExit("finished concentration is not ~20%")
    amb = FORMULA["ambroxan"][0] / actives * 100
    if not 21.0 <= amb <= 22.0:
        raise SystemExit(f"ambroxan share {amb:.1f}% drifted from 21.6%")
    for mat, cap in IFRA_CAT4_CAP.items():
        key = "star anise 10% stock" if mat == "star anise" else mat
        g, f = FORMULA[key]
        pct = g * f / finished * 100
        if pct > cap:
            raise SystemExit(f"{mat} finishes at {pct:.2f}%, over IFRA cat-4 cap {cap}%")
    top = FORMULA["bergamot FCF"][0] / actives * 100
    heart = (0.57 + 0.30 + 0.04) / actives * 100
    base = (0.65 + 0.40 + 0.05) / actives * 100
    if (round(top), round(heart), round(base)) != (33, 30, 37):
        raise SystemExit(f"architecture {top:.0f}/{heart:.0f}/{base:.0f} != stated 33/30/37")
    if abs(actives / 18.0 * 100 - 16.7) > 0.05:
        raise SystemExit("rescue dilution is not 16.7%")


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
    for fragment in ("3.82g=3.01g actives", "ambroxan 0.65g (21.6% actives",
                     "star anise 0.27/0.35", "lavender 3.8/77",
                     "+11.18g alcohol=15.00g"):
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
