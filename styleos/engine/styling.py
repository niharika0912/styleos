"""
styling.py
==========
The styling-intelligence layer. Turns the structured signals from the engine
(aesthetic, occasion, color families, hero piece) into the human-readable
narratives a stylist or merchandiser would write: an outfit summary, styling
notes, a pairing rationale, wearability guidance, merchandising notes and a
recommended hero piece. The goal is that every outfit can explain *why* it works.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

import pandas as pd

from .knowledge import (
    AESTHETICS,
    HERO_PIECES,
    OCCASIONS,
    HeroPiece,
    color_family,
)


@dataclass
class StylingNotes:
    summary: str
    styling_notes: str
    pairing_explanation: str
    wearability_notes: str
    merchandising_notes: str
    recommended_hero: str


def _piece_phrase(p: pd.Series) -> str:
    return f"the {p['color']} {p['product_name'].lower()} by {p['brand']}"


def _list_phrase(items: List[str]) -> str:
    items = [i for i in items if i]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def recommend_hero(aesthetic: str, slots_filled: List[str]) -> Optional[HeroPiece]:
    """Pick the hero piece that best complements the aesthetic and fills a gap."""
    candidates = [h for h in HERO_PIECES if aesthetic in h.pairs_with_aesthetics]
    if not candidates:
        candidates = list(HERO_PIECES)
    # Prefer a hero piece in a slot the outfit hasn't already filled.
    gap = [h for h in candidates if h.category not in slots_filled]
    pool = gap or candidates
    return pool[0] if pool else None


def build_styling_notes(
    products: List[pd.Series],
    aesthetic: str,
    occasion: str,
    score,
    slots_filled: List[str],
) -> StylingNotes:
    aes = AESTHETICS[aesthetic]
    occ = OCCASIONS[occasion]
    hero = recommend_hero(aesthetic, slots_filled)

    anchor = next(
        (p for p in products if p["category"] in ("dresses", "tops")), products[0]
    )
    names = [_piece_phrase(p) for p in products]

    summary = (
        f"A {aesthetic.lower()} look anchored by {_piece_phrase(anchor)}, "
        f"styled for {occasion.lower()}. {aes.description}"
    )

    families = {color_family(p.get("color", "")) for p in products}
    neutral_led = families & {"neutral-light", "neutral-warm", "neutral-dark"}
    palette_note = (
        "A neutral-led palette keeps the look cohesive and easy to accessorize."
        if neutral_led
        else "The tonal palette stays within one mood for a deliberate, edited feel."
    )
    styling_notes = (
        f"Lean into the {aesthetic.lower()} direction with restrained finishing. "
        f"{palette_note} Keep proportions intentional — let the standout piece lead "
        f"and let the rest support it."
    )

    pairing_explanation = (
        f"These pieces pair because they share a consistent {aesthetic.lower()} "
        f"vocabulary and {('a harmonious, neutral-anchored palette' if neutral_led else 'a tightly held tonal range')}. "
        f"Together they read as one considered look rather than separate items: "
        f"{_list_phrase(names)}."
    )

    formality_word = {1: "very relaxed", 2: "relaxed", 3: "smart", 4: "polished", 5: "formal"}[occ.formality]
    wearability_notes = (
        f"Wearability scores {score.sub_scores['wearability']:.0f}/100 for {occasion.lower()} — "
        f"a {formality_word} register. "
        + (
            "Comfortable enough for an active day with the right shoe choice."
            if occ.formality <= 2
            else "Best reserved for moments where a more elevated finish is expected."
        )
    )

    merchandising_notes = (
        f"Position as a {aesthetic.lower()} '{occasion}' edit. "
        f"Cross-sell the complementary categories (footwear and accessories) to lift "
        f"basket size; the look's quality score of {score.total}/100 ({score.grade}) "
        f"makes it a credible hero outfit for a landing module or lookbook story."
    )

    recommended_hero = (
        f"{hero.name} — {hero.note}" if hero else "No additional hero piece needed."
    )

    return StylingNotes(
        summary=summary,
        styling_notes=styling_notes,
        pairing_explanation=pairing_explanation,
        wearability_notes=wearability_notes,
        merchandising_notes=merchandising_notes,
        recommended_hero=recommended_hero,
    )
