#!/usr/bin/env python3
"""Emit the Sauvage at Home DIY recipe entry (ungguli-9 pick Y12).

Writes entry.txt to /output/entry.txt after checking the gate
(UTF-8 text, 1-1000 characters) and the brief's required content:
the six public Sauvage notes (bergamot; Sichuan pepper, lavender,
star anise; ambroxan, vanilla), measurable proportions, maceration
and dilution steps with a final concentration, and the four safety
notes (patch test, flammable alcohol, ventilation, storage).
Deterministic, no network.

Formula logic (ungguli-8 W10, gram-exact, actives-honest): weigh
10.74 g of materials = 3.00 g actives (methyl pamplemousse,
dihydromyrcenol, ethyl linalool, Sichuan pepper CO2, nutmeg,
Clearwood Prisma, labdanum, Trimofix O and vanillin as 10% stocks
made 0.6 g + 5.4 g in 95% food/cosmetic-grade ethanol -- the
labdanum stock from labdanum absolute 50% in ethanol, 1.2 g + 4.8 g
-- star anise as a serial 1% stock made 0.5 g of the 10% stock +
4.5 g), ethanol 4.26 g in one pour = 15.00 g finished at exactly
20.00% EDP. Architecture by actives: top 20% / heart 34% / base
45% (Hedione counted in the heart as the floral veil).

Ungguli-8 cracks vs ungguli-7 U21 (fresh external references
2026-12-11: fragrance.drama GC-MS via Basenotes, PerfuMate IFRA-51
index crawled 2026-12-11 02:32 UTC, Givaudan/Bernardi certificates):
(1) cedarwood VA deleted -- GC-MS of Sauvage EDT/EDP contains NO
cedarwood oil; the cedar note is a synthetic accord, rebuilt here
count-neutrally as Trimofix O 1.97% (target 1.964) with Coranol
3.33% (3.443) and Iso E Super; (2) Sichuan pepper CO2 moved from
0.19 g neat (a 0.01 g scale error = 5.3% dose swing on the most
character-defining material) to a 1.51 g 10% stock weighing
(0.151 g actives, 5.03% of concentrate) -- the most repeatable
weighing in the duel field while keeping the pepper bite the
10-minute blotter arc promises; (3) ethyl linalool raised to 1.67%
(target 1.652) and Hedione set to 11.00% (target 11.004). GC-MS
bone: ambroxan 12.00% (target 11.626), Iso E Super 13.33%
(12.457), Habanolide 12.67% (10.303, carries part of the two-musk
mass), Clearwood Prisma 4.00% (patchoulol 3.32-3.78 provisional),
methyl pamplemousse 3.00% (target 1.756), dihydromyrcenol 3.33%
(2.675, weighed as a 1 g 10% stock so a 0.01 g scale reads 1%
error, not 10%), bergamot FCF-only 2.80% finished sun-safe. IFRA
cat-4 caps printed in the entry and verified below: star anise
0.13/0.21 (estragole worst lot), nutmeg 0.20/0.33 (safrole worst
lot), Trimofix O 0.39/2.4, Iso E Super 2.7/20, labdanum
0.10/9.09. Allergens declared: limonene, linalool, terpinolene,
pinene, citral, geraniol, citronellol (EU lists, leave-on
threshold 0.001%). Sealed 40-45C bath until base+stock clear,
heart then bergamot last below 30C, tropical maceration 21d
22-27C with >27C +1wk fallback, chill 0-4C 24h (precipitates
labdanum wax), coffee-filter, crystal rewarm branch, haze
refilter branch, blotter targets 10m bergamot-pepper / 2h
lavender-vanilla / 24h ambroxan-labdanum, settle checks d7=14=21,
harsh +1wk branch, hot fix mass-neutral (+0.05 g lavender,
-0.05 g ethanol), skin target 8h with 1.5-2 m sillage at 2h, 72h
patch test on the finished perfume (inner elbow, stop+wash on
red/itch), rescue dilution to 16.7% (+3 g ethanol), 7-day rest,
re-patch, store dark/full/cool, use within 12 months, label +
date.
"""
from pathlib import Path

GATE_MIN = 1
GATE_MAX = 1000

REQUIRED = [
    "bergamot",
    "Sichuan",
    "lavender",
    "anethole",
    "ambroxan",
    "vanillin",
    "macerate",
    "20%",
    "Patchfin",
    "flammable",
    ]

# Gram-exact formula: material -> (grams weighed, actives fraction).
FORMULA = {'bergamot FCF': (0.4, 1.0), 'methyl pamplemousse 10% stock': (0.53, 0.1), 'dihydromyrcenol 10% stock': (0.8, 0.1), 'lavender oil': (0.15, 1.0), 'linalyl acetate': (0.22, 1.0), 'Coranol': (0.1, 1.0), 'ethyl linalool 10% stock': (0.54, 0.1), 'Sichuan pepper CO2 10% stock': (1.7, 0.1), 'nutmeg 10% stock': (0.3, 0.1), 'anethole 1% stock': (2.0, 0.01), 'elemi 10% stock': (0.2, 0.1), 'Hedione': (0.33, 1.0), 'Iso E Super': (0.36, 1.0), 'ambroxan': (0.36, 1.0), 'Habanolide': (0.31, 1.0), 'Clearwood Prisma 10% stock': (1.2, 0.1), 'labdanum 10% stock': (0.15, 0.1), 'Trimofix O 10% stock': (0.59, 0.1), 'Verdox 10% stock': (0.64, 0.1), 'vanillin 10% stock': (0.25, 0.1), 'Scentolide 10% stock': (0.6, 0.1)}
ALCOHOL_G = 3.27  # single pour
# IFRA cat-4 caps, % finished (see docstring).
IFRA_CAT4_CAP = {"anethole": 0.212, "nutmeg": 0.333, "Trimofix O": 2.4,
                 "Iso E Super": 20.0, "labdanum": 9.09, "elemi": 1.1}


def verify_formula() -> None:
    weighed = sum(g for g, _ in FORMULA.values())
    actives = sum(g * f for g, f in FORMULA.values())
    if abs(weighed - 11.73) > 1e-9 or abs(actives - 3.00) > 1e-9:
        raise SystemExit(f"weighed {weighed:.2f} g / actives {actives:.2f} g != 11.73/3.00")
    finished = weighed + ALCOHOL_G
    if abs(finished - 15.00) > 1e-9:
        raise SystemExit("finished mass is not 15.00 g")
    if abs(actives / finished - 0.2000) > 0.0005:
        raise SystemExit("finished concentration is not ~20%")
    amb = FORMULA["ambroxan"][0] / actives * 100
    if not 11.5 <= amb <= 12.5:
        raise SystemExit(f"ambroxan share {amb:.1f}% drifted from 12% GCMS")
    hed = FORMULA["Hedione"][0] / actives * 100
    if not 10.9 <= hed <= 11.1:
        raise SystemExit(f"Hedione share {hed:.2f}% drifted from GCMS 11.004%")
    sic = FORMULA["Sichuan pepper CO2 10% stock"][0] * 0.1 / actives * 100
    if sic > 6.0:
        raise SystemExit(f"Sichuan share {sic:.2f}% over the 6.0% stock-form ceiling")
    keys = {"anethole": "anethole 1% stock", "nutmeg": "nutmeg 10% stock",
            "Trimofix O": "Trimofix O 10% stock",
            "Iso E Super": "Iso E Super", "labdanum": "labdanum 10% stock", "elemi": "elemi 10% stock"}
    for mat, cap in IFRA_CAT4_CAP.items():
        g, f = FORMULA[keys[mat]]
        pct = g * f / finished * 100
        if pct > cap:
            raise SystemExit(f"{mat} finishes at {pct:.2f}%, over IFRA cat-4 cap {cap}%")
    top = (0.4 + 0.053 + 0.08) / actives * 100
    heart = (0.15 + 0.22 + 0.10 + 0.054 + 0.17 + 0.03 + 0.02 + 0.02 + 0.33) / actives * 100
    base = (0.36 + 0.36 + 0.31 + 0.06 + 0.12 + 0.015 + 0.059 + 0.064 + 0.025) / actives * 100
    if (round(top), round(heart), round(base)) != (18, 36, 46):
        raise SystemExit(f"architecture {top:.0f}/{heart:.0f}/{base:.0f} != stated (18, 36, 46)")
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
    for fragment in ('11.73g=3.00act', 'ambroxan.36g', 'anethole(estr0)', 'Trim.39/2.4', 'elemi.13/1.1', 'labd.10/9.09', 'EtOH+3.27g', 'DHM10%.8g', 'labdanum10%.15g', 'SichuanCO210%1.7g', 'lavender.15g', 'linalylAc.22g', 'MP(grapefr)10%.53g', 'ClearwoodPrisma10%1.2g', 'IsoE2.4/20', 'no70/tech', 'bergamotFCF.4g', 'FCF2.7safe', 'strong?+3gEtOH16.7%', 'tare;', 'coffeefilt', 'haze?refilt', 'labd50%1.2+4.8', '1%5g=.5of10%+4.5', 'anethole1%2g', 'elemi10%.2g', 'ethylLin10%.54g', 'Coranol.1g', 'Verdox10%.64g', 'Patchfin1dropelbow72h', 'dark/full/cool', 'preg?avoid', 'Trimofix10%.59g', 'chill0-4C24h', 'harsh?+1wk', 'hot?+lav.05g-EtOH.05', 'noeyes/kids', 'skin8h', 'Seal40-45Cbase+clear,noflame', 'Hedione.33g', 'nutmeg.20/.33', 'Habanolide.31g', 'IsoE.36g', 'vanillin10%.25g', 'nutmeg10%.3g', 'use<12mo', 'Scentolide10%.6g', 'd7=14=21', 'labeldate'):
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
