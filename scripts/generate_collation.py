#!/usr/bin/env python3
"""Primordia v6.0 — Booster-Collation-Generator -> karten/daten/booster_collation/packs_{20,24,40}.json."""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import (
    COMMON_CODES,
    GUARDIAN_CODES,
    PATHS,
    RARE_CODES,
    RESOURCE_CODES,
    UNCOMMON_CODES,
    get_card_by_code,
)

RES_CODE = "PRM-R001"
EK_CODE = "PRM-R002"


def _draw_unique(pool: list[str], cycle: list[str], used: set[str], rng: random.Random) -> str:
    for idx, code in enumerate(cycle):
        if code not in used:
            return cycle.pop(idx)
    refill = pool.copy()
    rng.shuffle(refill)
    cycle.extend(refill)
    for idx, code in enumerate(cycle):
        if code not in used:
            return cycle.pop(idx)
    raise RuntimeError(f"Pool erschöpft: {pool}")


def _char_factions(pack: list[str]) -> set[str]:
    fs = set()
    for code in pack:
        it = get_card_by_code(code)
        if it and it["faction"] in ("Pilze", "Pflanzen", "Bakterien") and not code.startswith("PRM-R"):
            fs.add(it["faction"])
    return fs


def generate(num_packs: int, seed: int = 42) -> list[list[str]]:
    rng = random.Random(seed)
    com_c, unc_c, rare_c, guard_c = [], [], [], []
    packs = []
    pattern = ["R", "R", "G"]
    for i in range(num_packs):
        pack, used = [], set()
        for _ in range(4):
            c = _draw_unique(COMMON_CODES, com_c, used, rng)
            pack.append(c); used.add(c)
        for _ in range(2):
            c = _draw_unique(UNCOMMON_CODES, unc_c, used, rng)
            pack.append(c); used.add(c)
        if pattern[i % 3] == "G":
            c = _draw_unique(GUARDIAN_CODES, guard_c, used, rng)
        else:
            c = _draw_unique(RARE_CODES, rare_c, used, rng)
        pack.append(c); used.add(c)
        if len(_char_factions(pack)) < 2:
            existing = next(iter(_char_factions(pack)))
            alts = [x for x in COMMON_CODES if x not in used and get_card_by_code(x)["faction"] != existing]
            old = pack[0]; used.remove(old); com_c.append(old)
            nw = rng.choice(alts); pack[0] = nw; used.add(nw)
        # Slots 8-10: 2x universelle 3-Zonen-Ressourcenkarte + 1x Evolutionskarte
        pack.extend([RES_CODE, RES_CODE, EK_CODE])
        assert len(pack) == 10 and len(set(pack[:7])) == 7 and len(_char_factions(pack)) >= 2
        packs.append(pack)
    return packs


def verify(packs: list[list[str]], label: str) -> None:
    cnt = Counter(c for p in packs for c in p)
    total_unique = len(COMMON_CODES) + len(UNCOMMON_CODES) + len(RARE_CODES) + len(GUARDIAN_CODES) + len(RESOURCE_CODES)
    char_codes = COMMON_CODES + UNCOMMON_CODES + RARE_CODES
    print(f"=== {label}: {len(packs)} Packs ({len(packs)*10} Karten), Unique {len(cnt)}/{total_unique} ===")
    for nm, pool in [("Commons", COMMON_CODES), ("Uncommons", UNCOMMON_CODES), ("Rares", RARE_CODES), ("Hüter", GUARDIAN_CODES), ("Ress./EK", RESOURCE_CODES)]:
        vals = [cnt.get(x, 0) for x in pool]
        print(f"  {nm:<10}: min={min(vals):2d} max={max(vals):2d} seen={sum(1 for v in vals if v>0)}/{len(pool)}")
    if len(packs) >= 24:
        assert len(cnt) == total_unique, f"Erwartet {total_unique} Unique, fand {len(cnt)}"
    if len(packs) >= 60:
        assert all(cnt.get(x, 0) >= 3 for x in char_codes), "Playset unvollständig!"
        print(f"  Playset-Check: BESTANDEN (alle {len(char_codes)} Charaktere mind. 3x)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--packs", type=int, default=24)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    out_dir = PATHS["boosters_out"]
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.all:
        for old in out_dir.glob("packs_*.json"):
            old.unlink()
    targets = [(24, 42), (36, 42), (60, 42)] if args.all else [(args.packs, args.seed)]
    for n, sd in targets:
        packs = generate(n, sd)
        verify(packs, f"{n} Booster")
        (out_dir / f"packs_{n}.json").write_text(json.dumps(packs, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
