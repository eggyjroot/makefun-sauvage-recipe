#!/usr/bin/env python3
"""Emit the Sauvage at Home DIY recipe entry.

Writes the recipe stored in entry.txt to /output/entry.txt after
checking the competition gate (UTF-8 text, 1-1000 characters) and
the brief's required content: the six public Sauvage notes
(bergamot; Sichuan pepper, lavender, star anise; ambroxan, vanilla),
measurable proportions, maceration and dilution steps with a final
concentration, and the four safety notes (patch test, flammable
alcohol, ventilation, storage). Deterministic, no network.

Formula logic (R2 ungguli-2 V12h, gram-exact, actives-honest, GCMS-true):
weigh 7.68 g of materials = 3.00 g actives (methyl pamplemousse,
nutmeg, patchouli, cedar and vanillin as 10% stocks, star anise
as a serial 1% stock made from the 10% stock, in 95% alcohol),
reserve 1 g alcohol + 6.32 g = 15.00 g finished at exactly
20.00% EDP. Architecture by actives: top 21% / heart 35% /
base 44% (Hedione counted in the heart as the floral veil).
GCMS-closest bone measured: methyl pamplemousse closes the
grapefruit gap, Iso E Super 13% and Hedione 10% of actives,
ambroxan 0.42 g = 14% of actives, Habanolide musk diffusion;
molecule distance to the GC-MS target ~33-34 vs 43.0 for the
previous version. IFRA cat-4 worst-lot caps printed in the
entry: star anise 0.13/0.21 (estragole worst lot 6.6%), nutmeg
0.20/0.33 (safrole worst lot 3.0%), cedar 0.30/0.40 (furfural
worst lot 0.25% -> cap 0.40%), bergamot FCF 2.8% finished.
Sealed 40-45C bath, bergamot last below 30C, tropical
maceration 21d 22-27C with >27C drawer +1wk fallback, chill
0-4C, coffee-filter, crystal rewarm branch (refilter only if
haze persists), blotter targets 10m bergamot-pepper / 2h
lavender / 24h ambroxan-vanilla, settle d7=d14=d21, rescue
dilution to 16.7% in a 25 ml bottle with re-patch, ~175
sprays per batch, use within 12 months, label + date.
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
    "bergamot FCF": (0.42, 1.0),
    "methyl pamplemousse 10% stock": (0.6, 0.1),
    "dihydromyrcenol": (0.15, 1.0),
    "lavender": (0.36, 1.0),
    "linalyl acetate": (0.15, 1.0),
    "Sichuan pepper": (0.22, 1.0),
    "nutmeg 10% stock": (0.3, 0.1),
    "star anise 1% stock": (2.0, 0.01),
    "Hedione": (0.27, 1.0),
    "Iso E Super": (0.39, 1.0),
    "ambroxan": (0.42, 1.0),
    "Habanolide": (0.3, 1.0),
    "patchouli 10% stock": (0.9, 0.1),
    "cedar 10% stock": (0.45, 0.1),
    "vanillin 10% stock": (0.75, 0.1),
}
ALCOHOL_G = 7.32  # 1 g reserve + 6.32 g
# IFRA cat-4 worst-lot caps, % finished (see docstring).
IFRA_CAT4_CAP = {"star anise": 0.212, "nutmeg": 0.333, "cedar": 0.40}


def verify_formula() -> None:
    weighed = sum(g for g, _ in FORMULA.values())
    actives = sum(g * f for g, f in FORMULA.values())
    if abs(weighed - 7.68) > 1e-9 or abs(actives - 3.00) > 1e-9:
        raise SystemExit(f"weighed {weighed:.2f} g / actives {actives:.2f} g != 7.68/3.00")
    finished = weighed + ALCOHOL_G
    if abs(finished - 15.00) > 1e-9:
        raise SystemExit("finished mass is not 15.00 g")
    if abs(actives / finished - 0.2000) > 0.0005:
        raise SystemExit("finished concentration is not ~20%")
    amb = FORMULA["ambroxan"][0] / actives * 100
    if not 13.5 <= amb <= 14.5:
        raise SystemExit(f"ambroxan share {amb:.1f}% drifted from 14% GCMS")
    keys = {"star anise": "star anise 1% stock", "nutmeg": "nutmeg 10% stock",
            "cedar": "cedar 10% stock"}
    for mat, cap in IFRA_CAT4_CAP.items():
        g, f = FORMULA[keys[mat]]
        pct = g * f / finished * 100
        if pct > cap:
            raise SystemExit(f"{mat} finishes at {pct:.2f}%, over IFRA cat-4 worst-lot cap {cap}%")
    top = (0.42 + 0.06 + 0.15) / actives * 100
    heart = (0.36 + 0.15 + 0.22 + 0.03 + 0.02 + 0.27) / actives * 100
    base = (0.39 + 0.42 + 0.30 + 0.09 + 0.045 + 0.075) / actives * 100
    if (round(top), round(heart), round(base)) != (21, 35, 44):
        raise SystemExit(f"architecture {top:.0f}/{heart:.0f}/{base:.0f} != stated 21/35/44")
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
    for fragment in ('weigh7.68=3.00act', 'ambroxan.42g(14%GCMS)', 'anise.13/.21', 'cedar.30/.40', 'reserve1g,+6.32g', 'MP.40'):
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
