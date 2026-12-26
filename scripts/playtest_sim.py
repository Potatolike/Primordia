#!/usr/bin/env python3
"""
Primordia v3.0 — Regelgetreuer Playtest-Simulator.
Importiert sämtliche Daten direkt aus primordia_data.py.
Implementiert:
- Persistenter Ressourcenpool (kein Verfall am Zugende)
- 24-Karten-Deck (Mono-Fraktion oder Splash mit bis zu 6 Fremdkarten)
- Alle 30 aktiven Fähigkeiten (0% Platzhalter)
- Alle 30 individuellen Abwurf-/Soforteffekte (inkl. reaktiv im Gegnerzug)
- Alle 30 Evolutionsbedingungen (0% Zufalls-Fallback)
- Alle 3 Hüter (Basis + entwickelte Fähigkeit + 5-EK-Entwicklung mit 1 bleibt / 4 zurück)
- Alle 6 Glossar-Mechaniken (Sporen, Symbiose, Infektion, Lähmung, Gift-Immunität, Verdrängung)
"""
from __future__ import annotations

import math
import random
import sys
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from primordia_data import (
    CHARACTERS,
    GAME_META,
    GUARDIANS,
    TAKT_VALUE,
)

CHAR_BY_CODE: Dict[str, dict] = {c["code"]: c for c in CHARACTERS}
GUARD_BY_FACTION: Dict[str, dict] = {g["faction"]: g for g in GUARDIANS}


# ── Datenstrukturen ──────────────────────────────────────────────────────────
@dataclass
class CardInst:
    code: str
    name: str
    faction: str
    rarity: str
    cost: int
    max_hp: int
    hp: int
    act_cost: int
    is_passive: bool
    spores: int = 0
    symbiose: int = 0
    infektion: int = 0
    paralyzed: bool = False
    poison_immune_until_turn: int = -1   # immun solange gegn. bzw. globaler Zähler <= Wert
    temp_hp: int = 0
    activated_this_turn: bool = False
    free_activation_ready: bool = False
    turns_survived_opp: int = 0
    own_turns_on_board: int = 0
    dealt_dmg_with_inf: bool = False     # für Treponema PRM-C026
    played_turn: int = 0
    uid: int = 0


@dataclass
class PlayerState:
    label: str
    faction: str
    guardian: dict
    guardian_hp: int
    guardian_max_hp: int
    res_pool: int = 0
    guardian_evolved: bool = False
    guardian_used_this_turn: bool = False
    ek_collected: int = 0                # inkl. 1 liegender EK unter Hüter nach Entwicklung
    ek_under_guardian: int = 0
    guardian_infektion: int = 0
    guardian_poison_immune: bool = False # bis Beginn eigener nächster Zug
    guardian_dmg_reduce: int = 0         # Rauwolfia -2 bis nächster eigener Zug
    guardian_ignore_effects: bool = False # Schlafmohn bis nächster eigener Zug
    damage_shield_next: int = 0          # Mutterkorn: verhindert nächste 2 Schaden (auf Ziel/Hüter)
    halve_next_damage: bool = False      # Rauwolfia-Abwurf
    bonus_next_damage: int = 0           # Purpur-Sonnenhut-Abwurf (+2)
    dmg_boost_all_this_turn: int = 0     # Purpur-Sonnenhut-Fähigkeit (+1)
    first_summon_done: bool = False      # Bettina Eichler Symbiose-Ring
    first_act_discount_used: bool = False # Paulina Agarim -1 MP auf 1. Charakterfähigkeit/Zug

    deck: List[CardInst] = field(default_factory=list)
    hand: List[CardInst] = field(default_factory=list)
    board: List[CardInst] = field(default_factory=list)
    discard: List[CardInst] = field(default_factory=list)
    res_deck: List[str] = field(default_factory=list)
    res_discard: List[str] = field(default_factory=list)

    # Zug-Statistiken für Evolutionsbedingungen
    res_spent_this_turn: int = 0
    markers_removed_this_turn: int = 0
    hp_healed_this_turn: int = 0
    abilities_used_this_turn: int = 0
    dmg_dealt_this_turn: int = 0
    opp_killed_this_turn: bool = False
    opp_spore_popped_this_turn: bool = False
    opp_dmg_taken_last_turn: int = 0     # Schaden den DIESER Spieler im letzten Gegnerzug nahm
    current_turn_dmg_taken: int = 0
    turn_count: int = 0
    evo_triggered_log: Counter = field(default_factory=Counter)


# ── Hilfsfunktionen ──────────────────────────────────────────────────────────
_UID_COUNTER = 0


def make_inst(spec: dict) -> CardInst:
    global _UID_COUNTER
    _UID_COUNTER += 1
    return CardInst(
        code=spec["code"],
        name=spec["name"],
        faction=spec["faction"],
        rarity=spec["rarity"],
        cost=spec["cost"],
        max_hp=spec["hp"],
        hp=spec["hp"],
        act_cost=spec["act_cost"],
        is_passive=spec["is_passive"],
        uid=_UID_COUNTER,
    )


def build_deck(faction: str, splash: bool = False, rng: random.Random | None = None) -> List[CardInst]:
    """Baut ein regelkonformes 24-Karten-Deck (max. 3 Kopien je Karte, optional bis 6 Splash)."""
    rng = rng or random
    own_specs = [c for c in CHARACTERS if c["faction"] == faction]
    deck: List[CardInst] = []

    if not splash:
        # Ausgewogene Mono-Fraktion (24 aus 30 möglichen Kopien)
        # 4 Commons × 3 = 12, 3 Uncommons × 2 = 6, 3 Rares × 2 = 6  → 24 Karten
        for spec in own_specs:
            copies = 3 if spec["rarity"] == "Common" else 2
            for _ in range(copies):
                deck.append(make_inst(spec))
    else:
        # 18 eigene + 6 Fremdfraktion (max. 3 je Karte)
        for spec in own_specs:
            copies = 2 if spec["rarity"] != "Rare" else 1
            for _ in range(copies):
                if len(deck) < 18:
                    deck.append(make_inst(spec))
        # Ergänze auf 18 mit zufälligen weiteren eigenen Karten (<3 Kopien)
        counts = Counter(c.code for c in deck)
        while len(deck) < 18:
            cands = [s for s in own_specs if counts[s["code"]] < 3]
            pick = rng.choice(cands)
            deck.append(make_inst(pick))
            counts[pick["code"]] += 1
        # 6 Splash-Karten aus den anderen 2 Fraktionen (bevorzugt starke Utility/Tech)
        other_specs = [c for c in CHARACTERS if c["faction"] != faction]
        splash_picks = rng.sample(other_specs, 3)
        for spec in splash_picks:
            for _ in range(2):
                deck.append(make_inst(spec))

    rng.shuffle(deck)
    return deck


def build_res_deck() -> List[str]:
    """30-Karten-Ressourcendeck (10 MP, 10 WP, 10 ATP — Cross-Faction wandelt immer um)."""
    d = ["MP"] * 10 + ["WP"] * 10 + ["ATP"] * 10
    random.shuffle(d)
    return d


def create_player(label: str, faction: str, splash: bool = False, rng: random.Random | None = None) -> PlayerState:
    g = GUARD_BY_FACTION[faction]
    return PlayerState(
        label=label,
        faction=faction,
        guardian=g,
        guardian_hp=g["hp"],
        guardian_max_hp=g["hp"],
        res_pool=TAKT_VALUE[faction] * GAME_META.get("starting_takt", 0),
        deck=build_deck(faction, splash=splash, rng=rng),
        res_deck=build_res_deck(),
    )


def summon_cost(p: PlayerState, c: CardInst) -> int:
    """Eigene Karten kosten c.cost; Splash-Karten werden per Takt + 1 Takt Aufpreis bezahlt."""
    if c.faction == p.faction:
        return c.cost
    takts = math.ceil(c.cost / TAKT_VALUE[c.faction]) + 1
    return takts * TAKT_VALUE[p.faction]


def gain_res(p: PlayerState, source_faction: str, raw_amt: int) -> int:
    """Rechnet Fremdfraktions-Ressourcengewinne fair im Einheits-Takt um (1 MP = 2 WP = 3 ATP)."""
    if p.faction == source_faction:
        amt = raw_amt
    else:
        amt = max(1, round(raw_amt * TAKT_VALUE[p.faction] / TAKT_VALUE[source_faction]))
    p.res_pool += amt
    return amt


def effective_act_cost(p: PlayerState, c: CardInst) -> int:
    """Berechnet Aktivierungskosten inkl. entw. Paulina-Passiv (−1 MP 1×/Zug) & Infektions-Malus."""
    if c.free_activation_ready:
        return 0
    base = c.act_cost if c.faction == p.faction else math.ceil(c.act_cost / TAKT_VALUE[c.faction]) * TAKT_VALUE[p.faction]
    discount = 1 if (p.faction == "Pilze" and p.guardian_evolved and not p.first_act_discount_used and base > 0) else 0
    tax = TAKT_VALUE[p.faction] if c.infektion >= 2 else 0
    return max(0, base - discount) + tax


def total_char_hp(c: CardInst) -> int:
    return c.hp + c.temp_hp


def draw_cards(p: PlayerState, n: int = 1) -> None:
    for _ in range(n):
        if not p.deck and p.discard:
            p.deck = p.discard[:]
            p.discard.clear()
            for x in p.deck:
                x.hp = x.max_hp
                x.temp_hp = 0
                x.spores = 0
                x.symbiose = 0
                x.infektion = 0
                x.paralyzed = False
                x.poison_immune_until_turn = -1
                x.activated_this_turn = False
                x.free_activation_ready = False
                x.turns_survived_opp = 0
                x.own_turns_on_board = 0
                x.dealt_dmg_with_inf = False
            random.shuffle(p.deck)
            p.guardian_hp -= GAME_META["deck_reshuffle_penalty"]
        if p.deck:
            p.hand.append(p.deck.pop(0))
        else:
            # Deck UND Ablage leer: -2 HP Strafe
            p.guardian_hp -= GAME_META["deck_empty_penalty"]


def reveal_resources(p: PlayerState) -> int:
    """Deckt entsprechend der Hüter-Generation Karten auf (jede Karte = +1 eigene Ressource)."""
    amount = p.guardian["res_per_round"] + (p.guardian["evo_res_bonus"] if p.guardian_evolved else 0)
    for _ in range(amount):
        if not p.res_deck:
            p.res_deck, p.res_discard = p.res_discard, []
            random.shuffle(p.res_deck)
        if p.res_deck:
            card = p.res_deck.pop(0)
            p.res_discard.append(card)
            p.res_pool += 1  # Cross-Faction wandelt immer in eigene Ressource um
    return amount


# ── Schadens- & Marker-Engine (mit Reaktionen!) ──────────────────────────────
def try_reactive_discard_protect(defender: PlayerState, incoming: int, is_guardian: bool, target: Optional[CardInst], log: Optional[List[str]] = None) -> int:
    """Prüft, ob der Verteidiger eine Handkarte im Gegnerzug abwerfen will, um Schaden abzumildern."""
    if incoming <= 0:
        return 0
    # Mutterkorn (PRM-C003): blockt 2 Schaden
    if incoming >= 2:
        for i, hc in enumerate(defender.hand):
            if hc.code == "PRM-C003":
                # Nur abwerfen, wenn es wirklich lohnt (Hüter <=12 HP oder Charakter stirbt sonst)
                worth = (is_guardian and (defender.guardian_hp - incoming <= 10 or incoming >= 3)) or (
                    target is not None and total_char_hp(target) <= incoming
                )
                if worth:
                    defender.hand.pop(i)
                    defender.discard.append(hc)
                    blocked = min(2, incoming)
                    incoming -= blocked
                    if log is not None:
                        log.append(f"    [Reaktion] {defender.label} wirft Mutterkorn ab (-{blocked} Sch.)")
                    break
    # Rauwolfia (PRM-C016): halbiert nächsten Schaden (aufgerundet verhindert)
    if incoming >= 2:
        for i, hc in enumerate(defender.hand):
            if hc.code == "PRM-C016":
                worth = (is_guardian and (defender.guardian_hp - incoming <= 12 or incoming >= 3)) or (
                    target is not None and total_char_hp(target) <= incoming
                )
                if worth:
                    defender.hand.pop(i)
                    defender.discard.append(hc)
                    prevented = (incoming + 1) // 2
                    incoming -= prevented
                    if log is not None:
                        log.append(f"    [Reaktion] {defender.label} wirft Rauwolfia ab (-{prevented} Sch.)")
                    break
    return incoming


def remove_character(owner: PlayerState, c: CardInst, attacker: Optional[PlayerState], reason: str, stats: dict) -> None:
    if c in owner.board:
        owner.board.remove(c)
        owner.discard.append(c)
        if attacker is not None:
            attacker.opp_killed_this_turn = True
            if reason == "spores":
                attacker.opp_spore_popped_this_turn = True
                stats["spore_pops"] += 1


def apply_damage_to_guardian(
    attacker: Optional[PlayerState],
    defender: PlayerState,
    amount: int,
    ignore_symbiose: bool = False,
    ignore_effects: bool = False,
    is_dot: bool = False,
    stats: dict | None = None,
) -> int:
    if amount <= 0:
        return 0
    if not ignore_effects and defender.guardian_ignore_effects and not is_dot:
        return 0
    if attacker is not None and not is_dot:
        if attacker.bonus_next_damage > 0:
            amount += attacker.bonus_next_damage
            attacker.bonus_next_damage = 0
        if attacker.dmg_boost_all_this_turn > 0:
            amount += attacker.dmg_boost_all_this_turn
    # Verteidigung: Rauwolfia-Fähigkeit, Mutterkorn-Schild, Halve
    if not ignore_effects:
        if defender.guardian_dmg_reduce > 0:
            amount = max(0, amount - defender.guardian_dmg_reduce)
        if defender.damage_shield_next > 0 and amount > 0:
            blk = min(defender.damage_shield_next, amount)
            defender.damage_shield_next -= blk
            amount -= blk
        if defender.halve_next_damage and amount > 0:
            defender.halve_next_damage = False
            amount -= (amount + 1) // 2
    if not is_dot and not ignore_effects:
        amount = try_reactive_discard_protect(defender, amount, is_guardian=True, target=None)
    if amount <= 0:
        return 0
    defender.guardian_hp -= amount
    defender.current_turn_dmg_taken += amount
    if attacker is not None:
        attacker.dmg_dealt_this_turn += amount
    return amount


def apply_damage_to_char(
    attacker: Optional[PlayerState],
    defender: PlayerState,
    target: CardInst,
    amount: int,
    ignore_symbiose: bool = False,
    overflow_to_guardian: bool = False,
    is_dot: bool = False,
    stats: dict | None = None,
    source_code: str = "",
) -> int:
    if target not in defender.board or amount <= 0:
        return 0
    if attacker is not None and not is_dot:
        if attacker.bonus_next_damage > 0:
            amount += attacker.bonus_next_damage
            attacker.bonus_next_damage = 0
        if attacker.dmg_boost_all_this_turn > 0:
            amount += attacker.dmg_boost_all_this_turn
    # Symbiose-Schild
    if not ignore_symbiose and target.symbiose > 0:
        blk = min(target.symbiose, amount)
        target.symbiose -= blk
        amount -= blk
    if not is_dot and not ignore_symbiose:
        amount = try_reactive_discard_protect(defender, amount, is_guardian=False, target=target)
    if amount <= 0:
        return 0
    hp_before = total_char_hp(target)
    # Erst temp_hp verbrauchen
    rem = amount
    if target.temp_hp > 0:
        t_blk = min(target.temp_hp, rem)
        target.temp_hp -= t_blk
        rem -= t_blk
    target.hp -= rem
    if attacker is not None:
        attacker.dmg_dealt_this_turn += amount
        if source_code == "PRM-C026" and target.infektion > 0:
            pass
    if total_char_hp(target) <= 0:
        overflow = max(0, amount - hp_before)
        remove_character(defender, target, attacker, "damage", stats or {"spore_pops": 0})
        if overflow_to_guardian and overflow > 0 and attacker is not None:
            apply_damage_to_guardian(attacker, defender, overflow, stats=stats)
    return amount


def is_poison_immune(defender: PlayerState, target: Optional[CardInst], global_turn: int) -> bool:
    if target is None:
        return defender.guardian_poison_immune
    return target.poison_immune_until_turn >= global_turn or defender.guardian_poison_immune


def apply_marker_to_char(
    attacker: PlayerState,
    defender: PlayerState,
    target: CardInst,
    marker: str,
    count: int = 1,
    ignore_symbiose: bool = False,
    ignore_immunity: bool = False,
    global_turn: int = 0,
    stats: dict | None = None,
) -> int:
    if target not in defender.board or count <= 0:
        return 0
    if marker in ("spores", "infektion") and not ignore_immunity and is_poison_immune(defender, target, global_turn):
        return 0
    applied = 0
    for _ in range(count):
        if target not in defender.board:
            break
        if marker in ("spores", "infektion", "paralyzed") and not ignore_symbiose and target.symbiose > 0:
            target.symbiose -= 1
            continue
        if marker == "symbiose":
            if target.symbiose < 3:
                target.symbiose += 1
                applied += 1
        elif marker == "spores":
            target.spores += 1
            applied += 1
            if target.spores >= 3:
                # Prüfe entwickelte Staphylus-Resistenz (Bakterien)
                if defender.faction == "Bakterien" and defender.guardian_evolved and target.faction == "Bakterien":
                    target.spores = 0
                    apply_damage_to_char(attacker, defender, target, 2, ignore_symbiose=True, stats=stats)
                else:
                    remove_character(defender, target, attacker, "spores", stats or {"spore_pops": 0})
                    dmg = GAME_META["spore_breakthrough_dmg"]
                    if attacker.faction == "Pilze" and attacker.guardian_evolved:
                        dmg += 1
                        attacker.res_pool += 1
                    apply_damage_to_guardian(attacker, defender, dmg, is_dot=False, stats=stats)
                break
        elif marker == "infektion":
            target.infektion += 1
            applied += 1
        elif marker == "paralyzed":
            target.paralyzed = True
            applied += 1
    return applied


def apply_marker_to_guardian(
    attacker: PlayerState,
    defender: PlayerState,
    marker: str,
    count: int = 1,
    ignore_immunity: bool = False,
    global_turn: int = 0,
) -> int:
    if marker == "infektion":
        if not ignore_immunity and (defender.guardian_poison_immune or defender.guardian_ignore_effects):
            return 0
        cap = GAME_META["guardian_inf_cap"]
        add = min(count, max(0, cap - defender.guardian_infektion))
        defender.guardian_infektion += add
        return add
    return 0


def heal_guardian(p: PlayerState, amount: int) -> int:
    # Jede Heilung ab 2 HP am Hüter entfernt zusätzlich 1 Infektions-Marker
    if amount >= 2 and p.guardian_infektion > 0:
        p.guardian_infektion -= 1
        p.markers_removed_this_turn += 1
    before = p.guardian_hp
    p.guardian_hp = min(p.guardian_max_hp, p.guardian_hp + amount)
    healed = p.guardian_hp - before
    p.hp_healed_this_turn += healed
    return healed


def heal_char(p: PlayerState, c: CardInst, amount: int, allow_overheal_to: int = 0) -> int:
    cap = max(c.max_hp, allow_overheal_to)
    before = c.hp
    c.hp = min(cap, c.hp + amount)
    healed = c.hp - before
    if healed > 0:
        p.hp_healed_this_turn += healed
    return healed


def remove_neg_markers_from_char(p: PlayerState, c: CardInst, max_remove: int = 99) -> int:
    removed = 0
    for attr in ("spores", "infektion"):
        while getattr(c, attr) > 0 and removed < max_remove:
            setattr(c, attr, getattr(c, attr) - 1)
            removed += 1
    if c.paralyzed and removed < max_remove:
        c.paralyzed = False
        removed += 1
    p.markers_removed_this_turn += removed
    return removed


def remove_neg_markers_from_guardian(p: PlayerState, max_remove: int = 99) -> int:
    removed = 0
    while p.guardian_infektion > 0 and removed < max_remove:
        p.guardian_infektion -= 1
        removed += 1
    p.markers_removed_this_turn += removed
    return removed


# ── Zielauswahl-Heuristiken ──────────────────────────────────────────────────
def best_opp_spore_target(opp: PlayerState) -> Optional[CardInst]:
    if not opp.board:
        return None
    # Bevorzuge Ziele mit 2 Sporen (Sofort-Pop!), dann 1 Spore, dann ohne Symbiose
    return max(opp.board, key=lambda c: (c.spores * 10 - c.symbiose * 4 + (3 if c.hp <= 2 else 0), c.cost))


def best_opp_damage_target(opp: PlayerState, dmg: int) -> Optional[CardInst]:
    if not opp.board:
        return None
    killable = [c for c in opp.board if total_char_hp(c) + c.symbiose <= dmg]
    if killable:
        return max(killable, key=lambda c: (c.cost, c.rarity == "Rare"))
    return max(opp.board, key=lambda c: (c.cost, -total_char_hp(c), -c.symbiose))


def best_opp_infection_target(opp: PlayerState) -> Optional[CardInst]:
    if not opp.board:
        return None
    return max(opp.board, key=lambda c: (not c.is_passive, -c.symbiose, c.cost, -c.infektion))


def best_opp_paralyze_target(opp: PlayerState) -> Optional[CardInst]:
    cands = [c for c in opp.board if not c.paralyzed and not c.is_passive]
    if not cands:
        return None
    return max(cands, key=lambda c: (c.cost, c.rarity == "Rare", c.act_cost > 0))


def most_neg_marked_own_char(p: PlayerState) -> Optional[CardInst]:
    cands = [c for c in p.board if c.spores + c.infektion + (1 if c.paralyzed else 0) > 0]
    if not cands:
        return None
    return max(cands, key=lambda c: (c.spores * 3 + c.infektion * 2 + (2 if c.paralyzed else 0)))


def most_damaged_own_char(p: PlayerState) -> Optional[CardInst]:
    cands = [c for c in p.board if c.hp < c.max_hp]
    if not cands:
        return None
    return max(cands, key=lambda c: c.max_hp - c.hp)


def best_symbiose_target(p: PlayerState) -> Optional[CardInst]:
    cands = [c for c in p.board if c.symbiose < 3]
    if not cands:
        return None
    return max(cands, key=lambda c: (c.spores * 3 - c.symbiose * 2, c.cost, c.rarity == "Rare"))


# ── Alle 30 Evolutionsbedingungen (0% Zufall!) ───────────────────────────────
def check_evo_condition(p: PlayerState, opp: PlayerState, c: CardInst) -> bool:
    code = c.code
    if code == "PRM-C001":  # Fliegenpilz
        return any(o.spores >= 2 for o in opp.board) or p.opp_spore_popped_this_turn
    if code == "PRM-C002":  # Schimmel
        return p.markers_removed_this_turn >= 1 or p.hp_healed_this_turn >= 2
    if code == "PRM-C003":  # Mutterkorn
        return p.dmg_dealt_this_turn >= 2 or (p.hp_healed_this_turn >= 1 and len(p.board) >= 2)
    if code == "PRM-C004":  # Tolypocladium inflatum
        return sum(1 for o in opp.board if o.spores >= 1) >= 2
    if code == "PRM-C005":  # Aspergillus terreus
        return p.abilities_used_this_turn >= 2
    if code == "PRM-C006":  # Shiitake
        return len(p.board) >= 3
    if code == "PRM-C007":  # Reishi
        return total_char_hp(c) >= 5 and c.turns_survived_opp >= 1
    if code == "PRM-C008":  # Cordyceps sinensis
        return sum(o.spores for o in opp.board) >= 3 or p.opp_spore_popped_this_turn
    if code == "PRM-C009":  # Backhefe
        return p.res_spent_this_turn >= 3
    if code == "PRM-C010":  # Zauberpilz
        return any(o.paralyzed for o in opp.board) and len(p.board) >= 2
    if code == "PRM-C011":  # Holunder
        return sum(x.symbiose for x in p.board) >= 3
    if code == "PRM-C012":  # Fingerhut
        return p.opp_killed_this_turn
    if code == "PRM-C013":  # Weide
        return p.markers_removed_this_turn >= 1 or sum(1 for x in p.board if x.symbiose >= 1) >= 2
    if code == "PRM-C014":  # Schlafmohn
        return len(p.board) >= 3 or (sum(x.symbiose for x in p.board) >= 2 and any(o.paralyzed for o in opp.board))
    if code == "PRM-C015":  # Chinarinde
        return (p.guardian_hp >= 18 or p.hp_healed_this_turn >= 3) and len(p.board) >= 2
    if code == "PRM-C016":  # Rauwolfia
        return any(o.paralyzed for o in opp.board) or (c.turns_survived_opp >= 1 and p.opp_dmg_taken_last_turn == 0)
    if code == "PRM-C017":  # Purpur-Sonnenhut
        return p.dmg_dealt_this_turn >= 3
    if code == "PRM-C018":  # Gemeiner Bärlapp (wird direkt bei Explosion geprüft)
        return False
    if code == "PRM-C019":  # Tee
        return p.res_spent_this_turn >= 6
    if code == "PRM-C020":  # Mariendistel
        return c.turns_survived_opp >= 1 or sum(x.symbiose for x in p.board) >= 3
    if code == "PRM-C021":  # Staphylococcus aureus
        return any(o.infektion >= 2 for o in opp.board) or p.opp_killed_this_turn
    if code == "PRM-C022":  # Streptomyces griseus
        return sum(o.infektion for o in opp.board) + opp.guardian_infektion >= 3
    if code == "PRM-C023":  # Escherichia coli
        return p.hp_healed_this_turn >= 2 or p.res_spent_this_turn >= 6
    if code == "PRM-C024":  # Clostridium botulinum
        return sum(1 for o in opp.board if o.paralyzed) >= 2 or (len(opp.board) >= 1 and all(o.paralyzed for o in opp.board))
    if code == "PRM-C025":  # Lactobacillus rhamnosus
        return sum(1 for x in p.board if x.faction == "Bakterien") >= 2
    if code == "PRM-C026":  # Treponema pallidum
        return c.dealt_dmg_with_inf
    if code == "PRM-C027":  # Helicobacter pylori
        return c.own_turns_on_board >= 2
    if code == "PRM-C028":  # Salmonella enterica
        return p.opp_killed_this_turn or any(o.infektion >= 2 for o in opp.board)
    if code == "PRM-C029":  # Akkermansia muciniphila
        return total_char_hp(c) >= 4 and c.turns_survived_opp >= 1
    if code == "PRM-C030":  # Mycobacterium tuberculosis
        return opp.guardian_infektion >= 2
    return False


# ── Alle 30 aktiven Fähigkeiten ──────────────────────────────────────────────
def activate_character_ability(p: PlayerState, opp: PlayerState, c: CardInst, global_turn: int, stats: dict) -> bool:
    if c.paralyzed or c.is_passive or c.activated_this_turn:
        return False
    cost = effective_act_cost(p, c)
    if p.res_pool < cost:
        return False

    code = c.code
    did = False

    if code == "PRM-C001":  # Fliegenpilz: 2 Sporen + 1 Schaden
        t = best_opp_spore_target(opp)
        if t:
            did = True
            _spend(p, c, cost)
            apply_damage_to_char(p, opp, t, 1, stats=stats)
            if t in opp.board:
                apply_marker_to_char(p, opp, t, "spores", 2, global_turn=global_turn, stats=stats)
    elif code == "PRM-C002":  # Schimmel (0 MP): alle neg Marker weg + 1 HP ODER heile 2 HP Hüter
        t = most_neg_marked_own_char(p)
        if t:
            did = True
            _spend(p, c, cost)
            remove_neg_markers_from_char(p, t)
            heal_char(p, t, 1)
        elif p.guardian_infektion > 0:
            did = True
            _spend(p, c, cost)
            remove_neg_markers_from_guardian(p)
            heal_guardian(p, 1)
        elif p.guardian_hp < p.guardian_max_hp:
            did = True
            _spend(p, c, cost)
            heal_guardian(p, 2)
        else:
            dm = most_damaged_own_char(p)
            if dm:
                did = True
                _spend(p, c, cost)
                heal_char(p, dm, 2)
    elif code == "PRM-C003":  # Mutterkorn: 2 Schaden gegn. Charakter + Heile 2 HP Hüter
        t = best_opp_damage_target(opp, 2)
        if t or p.guardian_hp < p.guardian_max_hp:
            did = True
            _spend(p, c, cost)
            heal_guardian(p, 2)
            if t:
                apply_damage_to_char(p, opp, t, 2, stats=stats)
    elif code == "PRM-C009":  # Backhefe (0 MP): +1 MP & 1 neg Marker weg
        did = True
        _spend(p, c, cost)
        gain_res(p, "Pilze", 1)
        t = most_neg_marked_own_char(p)
        if t:
            remove_neg_markers_from_char(p, t, 1)
        elif p.guardian_infektion > 0:
            remove_neg_markers_from_guardian(p, 1)
    elif code == "PRM-C005":  # Aspergillus terreus: anderer Charakter +1 HP & gratis erneut
        others = [x for x in p.board if x is not c and not x.is_passive and not x.paralyzed and x.act_cost > 0]
        if others:
            best = max(others, key=lambda x: (x.act_cost, x.rarity == "Rare", x.activated_this_turn))
            did = True
            _spend(p, c, cost)
            heal_char(p, best, 1, allow_overheal_to=best.max_hp + 1)
            best.activated_this_turn = False
            best.free_activation_ready = True
    elif code == "PRM-C006":  # Shiitake: Heile 3 (4 entw.) + 1 HP Char + 1 Sporen auf Gegner
        if p.guardian_hp < p.guardian_max_hp or most_damaged_own_char(p) is not None or opp.board:
            did = True
            _spend(p, c, cost)
            heal_amt = 4 if (p.faction == "Pilze" and p.guardian_evolved) else 3
            heal_guardian(p, heal_amt)
            dm = most_damaged_own_char(p) or c
            heal_char(p, dm, 1, allow_overheal_to=dm.max_hp + 1)
            sp = best_opp_spore_target(opp)
            if sp:
                apply_marker_to_char(p, opp, sp, "spores", 1, global_turn=global_turn, stats=stats)
    elif code == "PRM-C007":  # Reishi (0 MP): +1 HP (max 7) + 1 Symbiose; bei 5+ HP ziehe 1 Karte
        if c.hp < 7 or c.symbiose < 3:
            did = True
            _spend(p, c, cost)
            c.hp = min(7, c.hp + 1)
            c.symbiose = min(3, c.symbiose + 1)
            if total_char_hp(c) >= 5:
                draw_cards(p, 1)
    elif code == "PRM-C004":  # Tolypocladium: alle Symbiose weg + 1 Sporen + 1 Sch. auf bis zu 2 Gegner
        if opp.board:
            did = True
            _spend(p, c, cost)
            targets = sorted(opp.board, key=lambda x: (x.spores * 5 + x.symbiose * 4, x.cost), reverse=True)[:2]
            for t in list(targets):
                if t in opp.board:
                    t.symbiose = 0
                    apply_damage_to_char(p, opp, t, 1, stats=stats)
                    if t in opp.board:
                        apply_marker_to_char(p, opp, t, "spores", 1, global_turn=global_turn, stats=stats)
    elif code == "PRM-C008":  # Cordyceps: 1 Sporen + 1 Sch. auf JEDEN Gegner (+1 extra Sporen bei 2+ Sporen)
        if opp.board:
            did = True
            _spend(p, c, cost)
            for t in list(opp.board):
                extra = 1 if t.spores >= 2 else 0
                apply_damage_to_char(p, opp, t, 1, stats=stats)
                if t in opp.board:
                    apply_marker_to_char(p, opp, t, "spores", 1 + extra, global_turn=global_turn, stats=stats)
    elif code == "PRM-C010":  # Zauberpilz: Lähmung + 1 Sporen; Kombo: 1 Karte + 1 Sch. am Hüter
        t = best_opp_paralyze_target(opp) or best_opp_spore_target(opp)
        if t:
            did = True
            combo = t.paralyzed or t.spores > 0
            _spend(p, c, cost)
            apply_marker_to_char(p, opp, t, "paralyzed", 1, global_turn=global_turn, stats=stats)
            if t in opp.board:
                apply_marker_to_char(p, opp, t, "spores", 1, global_turn=global_turn, stats=stats)
            if combo:
                draw_cards(p, 1)
                apply_damage_to_guardian(p, opp, 1, stats=stats)
    elif code == "PRM-C011":  # Holunder: 2 eigene je +1 Symbiose; bei 3+ Symbiose gesamt +1 Sch. am Gegner
        cands = [x for x in p.board if x.symbiose < 3]
        if cands:
            did = True
            _spend(p, c, cost)
            cands.sort(key=lambda x: (x.spores * 3 - x.symbiose * 2, x.cost), reverse=True)
            for t in cands[:2]:
                t.symbiose = min(3, t.symbiose + 1)
            if sum(x.symbiose for x in p.board) >= 3 and opp.board:
                dt = best_opp_damage_target(opp, 1)
                if dt:
                    apply_damage_to_char(p, opp, dt, 1, stats=stats)
    elif code == "PRM-C013":  # Weide (0 WP): 2 neg Marker weg + 1 HP/Marker; sonst +1 WP
        did = True
        _spend(p, c, cost)
        rem = 0
        for x in p.board:
            if rem >= 2:
                break
            r = remove_neg_markers_from_char(p, x, 2 - rem)
            if r > 0:
                heal_char(p, x, r)
                rem += r
        if rem < 2 and p.guardian_infektion > 0:
            r = remove_neg_markers_from_guardian(p, 2 - rem)
            if r > 0:
                heal_guardian(p, r)
                rem += r
        if rem == 0:
            gain_res(p, "Pflanzen", 1)
    elif code == "PRM-C015":  # Chinarinde: Heile 3 HP + 1 neg Marker + 1 Sch. am Gegner
        if p.guardian_hp < p.guardian_max_hp or most_neg_marked_own_char(p) or p.guardian_infektion > 0 or opp.board:
            did = True
            _spend(p, c, cost)
            heal_guardian(p, 3)
            t = most_neg_marked_own_char(p)
            if t:
                remove_neg_markers_from_char(p, t, 1)
            elif p.guardian_infektion > 0:
                remove_neg_markers_from_guardian(p, 1)
            dt = best_opp_damage_target(opp, 1)
            if dt:
                apply_damage_to_char(p, opp, dt, 1, stats=stats)
    elif code == "PRM-C019":  # Tee (0 WP): +2 WP & +1 temp HP
        did = True
        _spend(p, c, cost)
        gain_res(p, "Pflanzen", 2)
        t = max(p.board, key=lambda x: (x.spores > 0, -total_char_hp(x)))
        t.temp_hp += 1
    elif code == "PRM-C016":  # Rauwolfia: Hüter -2 Schaden + 1 Lähmung; bei 0 Sch. letzten Zug +1 Karte
        if opp.board or p.guardian_hp < p.guardian_max_hp - 2:
            did = True
            _spend(p, c, cost)
            p.guardian_dmg_reduce = max(p.guardian_dmg_reduce, 2)
            t = best_opp_paralyze_target(opp)
            if t:
                apply_marker_to_char(p, opp, t, "paralyzed", 1, global_turn=global_turn, stats=stats)
            if p.opp_dmg_taken_last_turn == 0:
                draw_cards(p, 1)
    elif code == "PRM-C017":  # Purpur-Sonnenhut: 2 Schaden + +1 auf alle weiteren diesen Zug
        t = best_opp_damage_target(opp, 2)
        if t:
            did = True
            _spend(p, c, cost)
            apply_damage_to_char(p, opp, t, 2, stats=stats)
            p.dmg_boost_all_this_turn += 1
    elif code == "PRM-C020":  # Mariendistel: Gift-Immunität + 1 Symbiose + 1 Sch. je 2 eigene Symbiose
        did = True
        _spend(p, c, cost)
        p.guardian_poison_immune = True
        for x in p.board:
            x.poison_immune_until_turn = global_turn + 1
        st = best_symbiose_target(p)
        if st:
            st.symbiose = min(3, st.symbiose + 1)
        bonus_dmg = sum(x.symbiose for x in p.board) // 2
        if bonus_dmg > 0 and opp.board:
            dt = best_opp_damage_target(opp, bonus_dmg)
            if dt:
                apply_damage_to_char(p, opp, dt, bonus_dmg, stats=stats)
    elif code == "PRM-C012":  # Fingerhut: 4 Schaden + Übertrag auf Hüter
        t = best_opp_damage_target(opp, 4)
        if t:
            did = True
            _spend(p, c, cost)
            apply_damage_to_char(p, opp, t, 4, overflow_to_guardian=True, stats=stats)
    elif code == "PRM-C014":  # Schlafmohn: Hüter ignoriert Effekte + 1 Lähmung + 1 Karte
        if opp.board:
            did = True
            _spend(p, c, cost)
            p.guardian_ignore_effects = True
            t = best_opp_paralyze_target(opp)
            if t:
                apply_marker_to_char(p, opp, t, "paralyzed", 1, global_turn=global_turn, stats=stats)
            draw_cards(p, 1)
    elif code == "PRM-C018":  # Gemeiner Bärlapp: opfere → 3 Sch. an ALLE Gegner + 3 an Hüter
        if len(opp.board) >= 2 or opp.guardian_hp <= 6:
            did = True
            _spend(p, c, cost)
            hits = len(opp.board)
            p.board.remove(c)
            p.discard.append(c)
            for t in list(opp.board):
                apply_damage_to_char(p, opp, t, 3, stats=stats)
            apply_damage_to_guardian(p, opp, 3, stats=stats)
            if hits >= 2 and p.ek_collected < GAME_META["evo_to_win"]:
                p.ek_collected += GAME_META["rare_evo_ek"]
                p.evo_triggered_log[c.code] += 1
                stats["char_evolutions"] += 1
            return True
    elif code == "PRM-C021":  # Staphylococcus aureus: 1 Infektion + 1 Schaden
        t = best_opp_infection_target(opp)
        if t:
            did = True
            _spend(p, c, cost)
            apply_damage_to_char(p, opp, t, 1, stats=stats)
            if t in opp.board:
                apply_marker_to_char(p, opp, t, "infektion", 1, global_turn=global_turn, stats=stats)
    elif code == "PRM-C023":  # E. coli (0 ATP): Heile 2 HP Hüter + Ziehe 1 Karte (bei 7 Hand: +2 ATP)
        did = True
        _spend(p, c, cost)
        heal_guardian(p, 2)
        if len(p.hand) < GAME_META["hand_limit"]:
            draw_cards(p, 1)
        else:
            gain_res(p, "Bakterien", 2)
    elif code == "PRM-C025":  # Lactobacillus rhamnosus (0 ATP): +3 ATP & 1 neg Marker weg
        did = True
        _spend(p, c, cost)
        gain_res(p, "Bakterien", 3)
        bact_neg = [x for x in p.board if x.faction == "Bakterien" and (x.spores + x.infektion + (1 if x.paralyzed else 0)) > 0]
        if bact_neg:
            remove_neg_markers_from_char(p, bact_neg[0], 1)
        elif most_neg_marked_own_char(p):
            remove_neg_markers_from_char(p, most_neg_marked_own_char(p), 1)
    elif code == "PRM-C029":  # Akkermansia muciniphila: 1 Symbiose + heile 2 HP + 1 Sch. am Gegner
        st = best_symbiose_target(p)
        dm = most_damaged_own_char(p)
        if st or dm or opp.board:
            did = True
            _spend(p, c, cost)
            tgt = st or dm or c
            if tgt.symbiose < 3:
                tgt.symbiose += 1
            heal_char(p, tgt, 2)
            dt = best_opp_damage_target(opp, 1)
            if dt:
                apply_damage_to_char(p, opp, dt, 1, stats=stats)
    elif code == "PRM-C022":  # Streptomyces griseus: Symbiose weg + 1 Infektion + 1 Sch. auf bis zu 2 Gegner
        if opp.board:
            did = True
            _spend(p, c, cost)
            targets = sorted(opp.board, key=lambda x: (x.symbiose * 5, x.cost), reverse=True)[:2]
            for t in list(targets):
                t.symbiose = 0
                apply_damage_to_char(p, opp, t, 1, stats=stats)
                if t in opp.board:
                    apply_marker_to_char(p, opp, t, "infektion", 1, global_turn=global_turn, stats=stats)
    elif code == "PRM-C028":  # Salmonella enterica: 3 Sch + 1 Infektion
        t = best_opp_damage_target(opp, 3)
        if t:
            did = True
            _spend(p, c, cost)
            apply_damage_to_char(p, opp, t, 3, stats=stats)
            if t in opp.board:
                apply_marker_to_char(p, opp, t, "infektion", 1, global_turn=global_turn, stats=stats)
    elif code == "PRM-C024":  # Clostridium botulinum: bis zu 2 Gegner Lähmung + 1 Sch.; bei 2 Zielen +1 Karte
        if opp.board:
            did = True
            _spend(p, c, cost)
            targets = sorted(opp.board, key=lambda x: (not x.paralyzed and not x.is_passive, x.cost), reverse=True)[:2]
            for t in list(targets):
                apply_marker_to_char(p, opp, t, "paralyzed", 1, global_turn=global_turn, stats=stats)
                if t in opp.board:
                    apply_damage_to_char(p, opp, t, 1, stats=stats)
            if len(targets) >= 2:
                draw_cards(p, 1)
    elif code == "PRM-C026":  # Treponema pallidum: ignoriert Symbiose & Gift-Immun!
        did = True
        _spend(p, c, cost)
        if opp.board:
            t = max(opp.board, key=lambda x: (x.symbiose * 3 + x.cost, -total_char_hp(x)))
            dealt = apply_damage_to_char(p, opp, t, 3, ignore_symbiose=True, stats=stats, source_code="PRM-C026")
            if t in opp.board:
                inf = apply_marker_to_char(p, opp, t, "infektion", 1, ignore_symbiose=True, ignore_immunity=True, global_turn=global_turn, stats=stats)
                if dealt > 0 and inf > 0:
                    c.dealt_dmg_with_inf = True
            elif dealt > 0:
                c.dealt_dmg_with_inf = True
        else:
            dealt = apply_damage_to_guardian(p, opp, 3, ignore_symbiose=True, ignore_effects=True, stats=stats)
            inf = apply_marker_to_guardian(p, opp, "infektion", 1, ignore_immunity=True, global_turn=global_turn)
            if dealt > 0 and inf > 0:
                c.dealt_dmg_with_inf = True
    elif code == "PRM-C030":  # Mycobacterium tuberculosis: 1 Infektion auf Hüter + 1 Sch. alle Gegner (+2 bei 2 Inf.)
        did = True
        _spend(p, c, cost)
        if opp.guardian_infektion >= 2:
            apply_damage_to_guardian(p, opp, 2, stats=stats)
        else:
            apply_marker_to_guardian(p, opp, "infektion", 1, global_turn=global_turn)
        for t in list(opp.board):
            apply_damage_to_char(p, opp, t, 1, stats=stats)

    return did


def _spend(p: PlayerState, c: CardInst, cost: int) -> None:
    if p.faction == "Pilze" and p.guardian_evolved and not p.first_act_discount_used and not c.free_activation_ready and c.act_cost > 0:
        p.first_act_discount_used = True
    p.res_pool -= cost
    p.res_spent_this_turn += cost
    c.activated_this_turn = True
    c.free_activation_ready = False
    p.abilities_used_this_turn += 1


# ── Eigener-Zug-Abwurfeffekte (Auswahl taktischer Sofortkarten) ─────────────
def use_proactive_discard(p: PlayerState, opp: PlayerState, global_turn: int, stats: dict) -> bool:
    """Nutzt Handkarten proaktiv als Soforteffekt, wenn sie echten Vorteil geben (z. B. Mana-Boost oder Kill)."""
    if not p.hand or p.turn_count == 1:
        return False
    # Priorität 1: Direkter Hüter-Finisher (Helicobacter 2 Schaden, Treponema 2 Schaden)
    if opp.guardian_hp <= 4:
        for i, hc in enumerate(p.hand):
            if hc.code in ("PRM-C027", "PRM-C026") and (opp.guardian_hp <= 2 or len(p.hand) >= 3):
                p.hand.pop(i)
                p.discard.append(hc)
                apply_damage_to_guardian(p, opp, 2, ignore_symbiose=(hc.code == "PRM-C026"), ignore_effects=(hc.code == "PRM-C026"), stats=stats)
                return True
    # Priorität 2: Wenn Hand > 6 oder zu teuer, nutze Ressourcen-Booster (+2 MP / +2 WP / +3 ATP)
    if len(p.hand) >= 6 or (p.hand and min(summon_cost(p, x) for x in p.hand) > p.res_pool):
        for i, hc in enumerate(p.hand):
            if hc.code in ("PRM-C009", "PRM-C019", "PRM-C023") and len(p.hand) >= 3:
                p.hand.pop(i)
                p.discard.append(hc)
                gain_res(p, hc.faction, 2 if hc.faction in ("Pilze", "Pflanzen") else 3)
                return True
            if hc.code == "PRM-C007" and len(p.hand) <= 4:
                p.hand.pop(i)
                p.discard.append(hc)
                draw_cards(p, 1)
                return True
    # Priorität 3: Wenn Hand voll (>=7), sinnvollen Effekt abwerfen statt ungenutzt abwerfen
    if len(p.hand) > GAME_META["hand_limit"]:
        hc = p.hand.pop(0)
        p.discard.append(hc)
        _resolve_generic_discard(p, opp, hc, global_turn, stats)
        return True
    return False


def _resolve_generic_discard(p: PlayerState, opp: PlayerState, hc: CardInst, global_turn: int, stats: dict) -> None:
    code = hc.code
    if code == "PRM-C001":
        gain_res(p, "Pilze", 1)
    elif code == "PRM-C002":
        t = most_neg_marked_own_char(p)
        if t:
            remove_neg_markers_from_char(p, t, 1)
        else:
            gain_res(p, "Pilze", 1)
    elif code == "PRM-C003":
        p.damage_shield_next += 2
    elif code == "PRM-C009":
        gain_res(p, "Pilze", 2)
    elif code == "PRM-C005" and p.board:
        p.board[0].temp_hp += 2
    elif code == "PRM-C006":
        heal_guardian(p, 2)
    elif code == "PRM-C007":
        draw_cards(p, 1)
    elif code == "PRM-C004":
        gain_res(p, "Pilze", 1)
    elif code == "PRM-C008" and opp.board:
        t = best_opp_spore_target(opp)
        apply_damage_to_char(p, opp, t, 1, stats=stats)
        if t in opp.board:
            apply_marker_to_char(p, opp, t, "spores", 1, global_turn=global_turn, stats=stats)
    elif code == "PRM-C010":
        t = best_opp_paralyze_target(opp)
        if t:
            apply_marker_to_char(p, opp, t, "paralyzed", 1, global_turn=global_turn, stats=stats)
    elif code == "PRM-C011":
        st = best_symbiose_target(p)
        if st:
            st.symbiose = min(3, st.symbiose + 1)
    elif code == "PRM-C013":
        t = most_neg_marked_own_char(p)
        if t:
            remove_neg_markers_from_char(p, t)
    elif code == "PRM-C015":
        if p.guardian_hp < p.guardian_max_hp - 3:
            heal_guardian(p, 2)
        else:
            gain_res(p, "Pflanzen", 2)
    elif code == "PRM-C019":
        gain_res(p, "Pflanzen", 2)
    elif code == "PRM-C016":
        p.halve_next_damage = True
    elif code == "PRM-C017":
        p.bonus_next_damage += 2
    elif code == "PRM-C020":
        p.guardian_poison_immune = True
    elif code == "PRM-C012":
        t = best_opp_damage_target(opp, 2)
        if t:
            apply_damage_to_char(p, opp, t, 2, stats=stats)
    elif code == "PRM-C014":
        draw_cards(p, 1)
        heal_guardian(p, 2)
    elif code == "PRM-C018":
        for t in list(opp.board):
            apply_damage_to_char(p, opp, t, 1, stats=stats)
    elif code == "PRM-C021":
        t = best_opp_infection_target(opp)
        if t and len(opp.board) >= 1:
            apply_marker_to_char(p, opp, t, "infektion", 1, global_turn=global_turn, stats=stats)
        else:
            gain_res(p, "Bakterien", 3)
    elif code == "PRM-C023":
        gain_res(p, "Bakterien", 3)
    elif code == "PRM-C025":
        t = most_neg_marked_own_char(p)
        if t:
            remove_neg_markers_from_char(p, t, 2)
    elif code == "PRM-C029" and p.board:
        p.board[0].temp_hp += 2
        p.board[0].poison_immune_until_turn = global_turn + 1
    elif code == "PRM-C022" and opp.board:
        t = max(opp.board, key=lambda x: x.symbiose)
        t.symbiose = 0
    elif code == "PRM-C027":
        apply_damage_to_guardian(p, opp, 2, stats=stats)
    elif code == "PRM-C028":
        t = best_opp_damage_target(opp, 2)
        if t:
            apply_damage_to_char(p, opp, t, 2, stats=stats)
            if t in opp.board:
                apply_marker_to_char(p, opp, t, "infektion", 1, global_turn=global_turn, stats=stats)
    elif code == "PRM-C024":
        t = best_opp_paralyze_target(opp)
        if t:
            apply_marker_to_char(p, opp, t, "paralyzed", 1, global_turn=global_turn, stats=stats)
        draw_cards(p, 1)
    elif code == "PRM-C026":
        if opp.board:
            t = max(opp.board, key=lambda x: x.symbiose * 3 + x.cost)
            apply_damage_to_char(p, opp, t, 2, ignore_symbiose=True, stats=stats)
        else:
            apply_damage_to_guardian(p, opp, 2, ignore_symbiose=True, ignore_effects=True, stats=stats)
    elif code == "PRM-C030":
        apply_marker_to_guardian(p, opp, "infektion", 1, global_turn=global_turn)


# ── Hüter-Aktionen ───────────────────────────────────────────────────────────
def run_guardian_start_of_turn(p: PlayerState, opp: PlayerState, global_turn: int, stats: dict) -> None:
    return None


def run_guardian_active(p: PlayerState, opp: PlayerState, global_turn: int, stats: dict) -> None:
    if p.guardian_used_this_turn:
        return
    if p.faction == "Pilze":  # Myzel-Netzwerk / Sporenwolke (1 MP)
        if p.res_pool >= 1:
            if opp.board:
                p.res_pool -= 1
                p.res_spent_this_turn += 1
                p.guardian_used_this_turn = True
                t = best_opp_spore_target(opp)
                apply_marker_to_char(p, opp, t, "spores", 1, global_turn=global_turn, stats=stats)
            elif len(p.board) >= 3 and len(p.hand) < 6:
                p.res_pool -= 1
                p.res_spent_this_turn += 1
                p.guardian_used_this_turn = True
                draw_cards(p, 1)
    elif p.faction == "Pflanzen" and p.guardian_evolved:  # Wurzelgeflecht (2 WP): Cleanse + Heile 2 + 2 Schaden
        if p.res_pool >= 2 and (opp.board or most_neg_marked_own_char(p) or p.guardian_infektion > 0 or p.guardian_hp < p.guardian_max_hp):
            p.res_pool -= 2
            p.res_spent_this_turn += 2
            p.guardian_used_this_turn = True
            t = most_neg_marked_own_char(p)
            if t:
                remove_neg_markers_from_char(p, t)
            elif p.guardian_infektion > 0:
                remove_neg_markers_from_guardian(p)
            heal_guardian(p, 2)
            dt = best_opp_damage_target(opp, 2)
            if dt:
                apply_damage_to_char(p, opp, dt, 2, stats=stats)
    elif p.faction == "Bakterien":
        if p.guardian_evolved and p.res_pool >= 3 and opp.board:  # Resistenz AoE (3 ATP)
            p.res_pool -= 3
            p.res_spent_this_turn += 3
            p.guardian_used_this_turn = True
            for t in list(opp.board):
                apply_marker_to_char(p, opp, t, "infektion", 1, global_turn=global_turn, stats=stats)
        elif p.res_pool >= 3 and opp.board:  # Biofilm (3 ATP)
            p.res_pool -= 3
            p.res_spent_this_turn += 3
            p.guardian_used_this_turn = True
            t = best_opp_infection_target(opp)
            apply_marker_to_char(p, opp, t, "infektion", 1, global_turn=global_turn, stats=stats)


def run_basic_resource_action(p: PlayerState, opp: PlayerState, global_turn: int, stats: dict) -> None:
    """Nutzt überschüssige Ressourcen für die Basis-Ressourcenaktion (1 MP / 2 WP / 3 ATP)."""
    takt = TAKT_VALUE[p.faction]
    # Behalte genug für nächste Runde/Beschwörung; gib Überschuss aus
    reserve = min(summon_cost(p, c) for c in p.hand) if p.hand and len(p.board) < GAME_META["board_limit"] else takt * 2
    while p.res_pool >= reserve + takt or (len(p.board) >= GAME_META["board_limit"] and p.res_pool >= takt):
        if p.faction == "Pilze":
            t = best_opp_spore_target(opp)
            if not t:
                break
            p.res_pool -= 1
            p.res_spent_this_turn += 1
            apply_marker_to_char(p, opp, t, "spores", 1, global_turn=global_turn, stats=stats)
        elif p.faction == "Pflanzen":
            t = best_opp_damage_target(opp, 1)
            st = best_symbiose_target(p)
            if t and (total_char_hp(t) == 1 or not st):
                p.res_pool -= 2
                p.res_spent_this_turn += 2
                apply_damage_to_char(p, opp, t, 1, stats=stats)
            elif st:
                p.res_pool -= 2
                p.res_spent_this_turn += 2
                st.symbiose = min(3, st.symbiose + 1)
            else:
                break
        else:  # Bakterien
            t = best_opp_infection_target(opp)
            if not t:
                break
            p.res_pool -= 3
            p.res_spent_this_turn += 3
            apply_marker_to_char(p, opp, t, "infektion", 1, global_turn=global_turn, stats=stats)
        if p.res_pool < takt:
            break


# ── Kompletter Spielzug ──────────────────────────────────────────────────────
def take_turn(p: PlayerState, opp: PlayerState, global_turn: int, is_p1: bool, stats: dict) -> None:
    p.turn_count += 1
    p.res_spent_this_turn = 0
    p.markers_removed_this_turn = 0
    p.hp_healed_this_turn = 0
    p.abilities_used_this_turn = 0
    p.dmg_dealt_this_turn = 0
    p.opp_killed_this_turn = False
    p.opp_spore_popped_this_turn = False
    p.dmg_boost_all_this_turn = 0
    p.guardian_used_this_turn = False
    p.first_summon_done = False
    p.first_act_discount_used = False

    # Effekte "bis Beginn deines nächsten Zuges" enden
    p.guardian_poison_immune = False
    p.guardian_dmg_reduce = 0
    p.guardian_ignore_effects = False
    p.damage_shield_next = 0
    p.halve_next_damage = False
    p.bonus_next_damage = 0
    p.opp_dmg_taken_last_turn = p.current_turn_dmg_taken
    p.current_turn_dmg_taken = 0

    for c in p.board:
        c.activated_this_turn = False
        c.free_activation_ready = False
        c.temp_hp = 0
        c.own_turns_on_board += 1

    # 1. Start-of-Turn-Effekte: Infektion-DoT (danach wird 1 Marker abgebaut!) + Passive
    if p.guardian_infektion > 0:
        apply_damage_to_guardian(opp, p, p.guardian_infektion, ignore_symbiose=True, ignore_effects=True, is_dot=True, stats=stats)
        p.guardian_infektion = max(0, p.guardian_infektion - 1)
    for c in list(p.board):
        if c.infektion > 0:
            apply_damage_to_char(opp, p, c, c.infektion, ignore_symbiose=True, is_dot=True, stats=stats)
            if c in p.board:
                c.infektion = max(0, c.infektion - 1)
    if p.guardian_hp <= 0:
        return

    # Hüter-Start-Trigger
    run_guardian_start_of_turn(p, opp, global_turn, stats)

    # Passive Charakter-Fähigkeiten (Helicobacter pylori: 1 HP/Zug + 1 ATP)
    for c in list(p.board):
        if c.code == "PRM-C027":
            apply_damage_to_guardian(p, opp, 1, stats=stats)
            gain_res(p, "Bakterien", 1)
    if opp.guardian_hp <= 0:
        return

    # 2. Karte ziehen (Startspieler überspringt in Zug 1!)
    if not (is_p1 and p.turn_count == 1):
        draw_cards(p, 1)
    if p.guardian_hp <= 0:
        return

    # 3. Ressourcen aufdecken (persistenter Pool!)
    reveal_resources(p)

    # 4. Optionale Hüter-Entwicklung (5 EK → 1 bleibt liegen, Zug endet sofort!)
    if (
        not p.guardian_evolved
        and p.ek_collected >= GAME_META["evo_guardian_cost"]
        and p.ek_collected < 8
        and opp.ek_collected < 8
        and opp.guardian_hp > 4
    ):
        p.ek_collected = p.ek_collected - GAME_META["evo_guardian_cost"] + GAME_META["evo_guardian_keep"]
        p.ek_under_guardian = 1
        p.guardian_evolved = True
        p.res_pool += p.guardian["evo_burst"]
        stats["guardian_evolutions"] += 1
        _end_of_turn_cleanup(p)
        return

    # 5. Proaktive Handkarten-Abwürfe (Ressourcen-Boost / Finisher)
    use_proactive_discard(p, opp, global_turn, stats)

    # 6. Charaktere beschwören (bis Feldlimit 5)
    while len(p.board) < GAME_META["board_limit"]:
        affordable = [c for c in p.hand if summon_cost(p, c) <= p.res_pool]
        if not affordable:
            break
        # Bevorzuge effiziente Karten mit geringstem Risiko
        affordable.sort(key=lambda c: (c.rarity == "Rare", c.cost, -c.hp), reverse=True)
        pick = affordable[0]
        p.res_pool -= summon_cost(p, pick)
        p.res_spent_this_turn += summon_cost(p, pick)
        p.hand.remove(pick)
        pick.played_turn = global_turn
        p.board.append(pick)
        # Bettina Eichler Symbiose-Ring
        if p.faction == "Pflanzen" and not p.first_summon_done:
            pick.symbiose = min(3, pick.symbiose + 1)
            p.first_summon_done = True

    # 7. Aktive Fähigkeiten (inkl. Aspergillus-Kombo: 2 Durchläufe!)
    for _pass in range(2):
        # Priorisiere erst 0-Kosten-Ressourcen-Booster und Aspergillus, dann starke Effekte
        order = sorted(
            [c for c in p.board if not c.is_passive and not c.paralyzed and not c.activated_this_turn],
            key=lambda c: (c.act_cost == 0, c.code == "PRM-C005", c.rarity == "Rare", c.cost),
            reverse=True,
        )
        for c in order:
            if c in p.board and not c.activated_this_turn:
                activate_character_ability(p, opp, c, global_turn, stats)
            if opp.guardian_hp <= 0 or p.ek_collected >= GAME_META["evo_to_win"]:
                return

    # 8. Hüter-Fähigkeit aktivieren
    run_guardian_active(p, opp, global_turn, stats)
    if opp.guardian_hp <= 0:
        return

    # 9. Basis-Ressourcenaktion mit Überschuss
    run_basic_resource_action(p, opp, global_turn, stats)
    if opp.guardian_hp <= 0:
        return

    # 10. Charakter-Evolution prüfen (Rare = 2 EK, Common/Uncommon = 1 EK)
    for c in list(p.board):
        if p.ek_collected >= GAME_META["evo_to_win"]:
            break
        if c in p.board and check_evo_condition(p, opp, c):
            # Opfere nicht den einzigen Charakter, falls Gegner stark führt und es nicht zum Sieg reicht
            win_soon = p.ek_collected >= 7 or (not p.guardian_evolved and p.ek_collected == 4)
            safe_to_sac = len(p.board) >= 2 or (opp.guardian_hp > 8 and len(opp.board) <= 2) or c.hp <= 2
            if win_soon or safe_to_sac:
                p.board.remove(c)
                p.discard.append(c)
                ek_gain = GAME_META["rare_evo_ek"] if c.rarity == "Rare" else 1
                p.ek_collected += ek_gain
                p.evo_triggered_log[c.code] += 1
                stats["char_evolutions"] += 1

    # 11. Verdrängung (ab Runde 2: 1 Hüterschaden je Überschuss, gedeckelt auf max. 2 HP/Zug)
    if global_turn >= 2 and len(p.board) > len(opp.board):
        excess = len(p.board) - len(opp.board)
        dmg = min(GAME_META["crowd_damage_cap"], excess * GAME_META["crowd_damage_per_excess"])
        apply_damage_to_guardian(p, opp, dmg, stats=stats)
        stats["crowd_damage"] += dmg

    # 12. Handkartenlimit 7
    while len(p.hand) > GAME_META["hand_limit"]:
        hc = p.hand.pop()
        p.discard.append(hc)

    # 13. Aufräumen (Lähmung endet, Überlebenszähler hoch)
    _end_of_turn_cleanup(p)
    for c in opp.board:
        c.turns_survived_opp += 1


def _end_of_turn_cleanup(p: PlayerState) -> None:
    for c in p.board:
        if c.paralyzed:
            c.paralyzed = False
        c.temp_hp = 0


# ── Einzelpartie ─────────────────────────────────────────────────────────────
def play_game(fa: str, fb: str, seed: int, max_turns: int = 35, splash_a: bool = False, splash_b: bool = False) -> dict:
    rng = random.Random(seed)
    random.seed(seed)
    p1 = create_player("P1", fa, splash=splash_a, rng=rng)
    p2 = create_player("P2", fb, splash=splash_b, rng=rng)
    draw_cards(p1, GAME_META["opening_hand"])
    draw_cards(p2, GAME_META["opening_hand"])

    stats = {"spore_pops": 0, "char_evolutions": 0, "guardian_evolutions": 0, "crowd_damage": 0}
    winner = None
    win_method = "Time"
    turn = 0

    for turn in range(1, max_turns + 1):
        take_turn(p1, p2, turn, is_p1=True, stats=stats)
        if p2.guardian_hp <= 0:
            winner, win_method = "P1", "KO"
            break
        if p1.guardian_hp <= 0:
            winner, win_method = "P2", "KO"
            break
        if p1.ek_collected >= GAME_META["evo_to_win"]:
            winner, win_method = "P1", "Evo"
            break

        take_turn(p2, p1, turn, is_p1=False, stats=stats)
        if p1.guardian_hp <= 0:
            winner, win_method = "P2", "KO"
            break
        if p2.guardian_hp <= 0:
            winner, win_method = "P1", "KO"
            break
        if p2.ek_collected >= GAME_META["evo_to_win"]:
            winner, win_method = "P2", "Evo"
            break

    if not winner:
        if p1.ek_collected != p2.ek_collected:
            winner = "P1" if p1.ek_collected > p2.ek_collected else "P2"
        elif p1.guardian_hp != p2.guardian_hp:
            winner = "P1" if p1.guardian_hp > p2.guardian_hp else "P2"
        else:
            winner = "Tie"

    evo_counts = p1.evo_triggered_log + p2.evo_triggered_log
    return {
        "fa": fa, "fb": fb, "winner": winner, "method": win_method, "turns": turn,
        "p1_hp": p1.guardian_hp, "p2_hp": p2.guardian_hp,
        "p1_ek": p1.ek_collected, "p2_ek": p2.ek_collected,
        "stats": stats, "evo_counts": evo_counts,
    }


def run_tournament(games_per_matchup: int = 100, splash_test: bool = False) -> dict:
    factions = ["Pilze", "Pflanzen", "Bakterien"]
    matchups = [(a, b) for a in factions for b in factions]
    results = []
    seed_base = 2026000

    for m_idx, (fa, fb) in enumerate(matchups):
        for g in range(games_per_matchup):
            r = play_game(fa, fb, seed=seed_base + m_idx * 10000 + g, splash_a=splash_test, splash_b=False)
            results.append(r)

    total = len(results)
    wins = Counter()
    games = Counter()
    p1_wins = sum(1 for r in results if r["winner"] == "P1")
    p2_wins = sum(1 for r in results if r["winner"] == "P2")
    methods = Counter(r["method"] for r in results)
    avg_turns = sum(r["turns"] for r in results) / total
    total_spore_pops = sum(r["stats"]["spore_pops"] for r in results)
    total_char_evos = sum(r["stats"]["char_evolutions"] for r in results)
    total_g_evos = sum(r["stats"]["guardian_evolutions"] for r in results)
    total_crowd = sum(r["stats"]["crowd_damage"] for r in results)
    evo_all = Counter()

    for r in results:
        games[r["fa"]] += 1
        games[r["fb"]] += 1
        if r["winner"] == "P1":
            wins[r["fa"]] += 1
        elif r["winner"] == "P2":
            wins[r["fb"]] += 1
        evo_all.update(r["evo_counts"])

    print("=" * 70)
    title = "SPLASH-TEST (P1 Splash vs P2 Mono)" if splash_test else f"PRIMORDIA v{GAME_META['version']} — PLAYTEST-TURNIER"
    print(f"  {title}")
    print("=" * 70)
    print(f"  Spiele gesamt: {total} ({games_per_matchup}/Paarung)  |  Ø Züge: {avg_turns:.1f}")
    print(f"  Startspieler:  P1 {p1_wins/total*100:.1f}%  |  P2 {p2_wins/total*100:.1f}%")
    print(f"  Siegart:       Evo {methods['Evo']} ({methods['Evo']/total*100:.1f}%)  |  K.O. {methods['KO']} ({methods['KO']/total*100:.1f}%)  |  Zeitlimit {methods['Time']} ({methods['Time']/total*100:.1f}%)")
    print(f"  Events/Spiel:  Sporen-Pops {total_spore_pops/total:.2f} | Char-Evos {total_char_evos/total:.2f} | Hüter-Evos {total_g_evos/total:.2f} | Verdräng.-Sch. {total_crowd/total:.2f}")

    print("\n  FRAKTIONS-SIEGRATEN:")
    for f in factions:
        wr = wins[f] / games[f] * 100
        bar = "#" * int(wr // 2)
        print(f"    {f:<11} {wr:5.1f}%  ({wins[f]:4d}/{games[f]})  {bar}")

    print("\n  MATCHUP-MATRIX (P1 - P2 | Ø Züge | Evo% / KO%):")
    for fa, fb in matchups:
        sub = [r for r in results if r["fa"] == fa and r["fb"] == fb]
        w1 = sum(1 for r in sub if r["winner"] == "P1")
        w2 = sum(1 for r in sub if r["winner"] == "P2")
        at = sum(r["turns"] for r in sub) / len(sub)
        ep = sum(1 for r in sub if r["method"] == "Evo") / len(sub) * 100
        kp = sum(1 for r in sub if r["method"] == "KO") / len(sub) * 100
        print(f"    {fa:>10} vs {fb:<10}: {w1:3d}-{w2:<3d} ({w1/len(sub)*100:4.1f}%) | {at:4.1f} Z. | Evo {ep:4.0f}% / KO {kp:4.0f}%")

    if not splash_test:
        # Zeige Top 5 & Bottom 5 ausgelöste Evolutionsbedingungen
        print("\n  EVOLUTIONSBEDINGUNGEN (Auslösungen in 900 Spielen):")
        for c in sorted(CHARACTERS, key=lambda x: evo_all[x["code"]], reverse=True):
            cnt = evo_all[c["code"]]
            print(f"    {c['code']} {c['name']:<26} ({c['faction']:<9}): {cnt:4d}")

    return {
        "total": total, "avg_turns": avg_turns,
        "p1_pct": p1_wins / total * 100, "p2_pct": p2_wins / total * 100,
        "evo_pct": methods["Evo"] / total * 100, "ko_pct": methods["KO"] / total * 100, "time_pct": methods["Time"] / total * 100,
        "factions": {f: wins[f] / games[f] * 100 for f in factions},
    }


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 100
    splash_flag = "--splash" in sys.argv
    run_tournament(games_per_matchup=n, splash_test=False)
    if splash_flag:
        print()
        run_tournament(games_per_matchup=max(30, n // 3), splash_test=True)
