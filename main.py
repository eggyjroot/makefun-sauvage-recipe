#!/usr/bin/env python3
"""Emit the Sauvage at Home DIY recipe entry.

Writes the recipe stored in entry.txt to /output/entry.txt after
checking the competition gate (UTF-8 text, 1-1000 characters) and
the brief's required content: the six public Sauvage notes
(bergamot; Sichuan pepper, lavender, star anise; ambroxan, vanilla),
measurable proportions, maceration and dilution steps with a final
concentration, and the four safety notes (patch test, flammable
alcohol, ventilation, storage). Deterministic, no network.

Formula logic (R2 ungguli V11, gram-exact, actives-honest, GCMS-true):
weigh 6.06 g of materials = 3.00 g actives (nutmeg and vanillin as
10% stocks, star anise as 1% stock, in 95% alcohol), reserve 1 g
alcohol + 7.94 g = 15.00 g finished at exactly 20.00% EDP, so the
post-filter top-up from reserve cannot dilute below 20%.
Architecture by actives: top 24% / heart 25% / base 51%. Ambroxan
0.42 g = 14% of actives with Iso E Super, Hedione and Habanolide
musk diffusion (GCMS bone), bergamot FCF 4.2% finished, star
anise 0.13% finished (lot-safe to estragole 10%), nutmeg 0.20%
vs cap 0.33, Atlas cedar 0.60% furfural-safe. Tropical maceration
21d 22-27 C with >27C coolest fallback, chill 0-4 C, settle sign
d7=d21, rescue dilution to 16.7%.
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
    "bergamot FCF": (0.63, 1.0),
    "dihydromyrcenol": (0.09, 1.0),
    "lavender": (0.36, 1.0),
    "linalyl acetate": (0.09, 1.0),
    "Sichuan pepper": (0.25, 1.0),
    "nutmeg 10% stock": (0.30, 0.10),
    "star anise 1% stock": (2.00, 0.01),
    "Iso E Super": (0.30, 1.0),
    "Hedione": (0.24, 1.0),
    "ambroxan": (0.42, 1.0),
    "Habanolide": (0.30, 1.0),
    "patchouli": (0.09, 1.0),
    "Atlas cedar": (0.09, 1.0),
    "vanillin 10% stock": (0.90, 0.10),
}
ALCOHOL_G = 8.94  # 1 g reserve + 7.94 g
IFRA_CAT4_CAP = {"star anise": 0.233, "nutmeg": 0.33, "Atlas cedar": 16.7}  # % finished; cedar cap at furfural 0.006% lot (text requires furfural-ok lot, <=0.167% for 0.60% dose)


def verify_formula() -> None:
    weighed = sum(g for g, _ in FORMULA.values())
    actives = sum(g * f for g, f in FORMULA.values())
    if abs(weighed - 6.06) > 1e-9 or abs(actives - 3.00) > 1e-9:
        raise SystemExit(f"weighed {weighed:.2f} g / actives {actives:.2f} g != 6.06/3.00")
    finished = weighed + ALCOHOL_G
    if abs(finished - 15.00) > 1e-9:
        raise SystemExit("finished mass is not 15.00 g")
    if abs(actives / finished - 0.2000) > 0.0005:
        raise SystemExit("finished concentration is not ~20%")
    amb = FORMULA["ambroxan"][0] / actives * 100
    if not 13.5 <= amb <= 14.5:
        raise SystemExit(f"ambroxan share {amb:.1f}% drifted from 14% GCMS")
    for mat, cap in IFRA_CAT4_CAP.items():
        key = {"star anise": "star anise 1% stock", "nutmeg": "nutmeg 10% stock"}.get(mat, mat)
        g, f = FORMULA[key]
        pct = g * f / finished * 100
        if pct > cap:
            raise SystemExit(f"{mat} finishes at {pct:.2f}%, over IFRA cat-4 cap {cap}%")
    top = (0.63 + 0.09) / actives * 100
    heart = (0.36 + 0.09 + 0.25 + 0.03 + 0.02) / actives * 100
    base = (0.30 + 0.24 + 0.42 + 0.30 + 0.09 + 0.09 + 0.09) / actives * 100
    if (round(top), round(heart), round(base)) != (24, 25, 51):
        raise SystemExit(f"architecture {top:.0f}/{heart:.0f}/{base:.0f} != stated 24/25/51")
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
    for fragment in ("weigh6.06g=3.00g actives", "ambroxan .42g(14%GCMS)",
                     "anise .13(estragole lot<=10%)", "nutmeg .20/.33",
                     "reserve1g alcohol,+7.94g"):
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
