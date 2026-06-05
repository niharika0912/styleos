"""
scoring.py
==========
The outfit quality scoring engine. Produces a transparent 0-100 score built from
seven weighted sub-scores so a merchandiser can see *why* an outfit rated the way
it did, not just the headline number.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations
from typing import Dict, List

import pandas as pd

from .classify import aesthetic_consistency, classify_aesthetic, classify_occasion
from .knowledge import (
    HARMONY_BONUS_PAIRS,
    NEUTRAL_FAMILIES,
    OCCASIONS,
    color_family,
)

# Sub-score weights (must sum to 1.0).
WEIGHTS: Dict[str, float] = {
    "color_harmony": 0.18,
    "completeness": 0.18,
    "aesthetic_consistency": 0.16,
    "occasion_match": 0.14,
    "wearability": 0.12,
    "trend_relevance": 0.12,
    "compatibility": 0.10,
}

# Trend weighting — aesthetics currently driving search/sales demand.
TREND_WEIGHTS: Dict[str, float] = {
    "Quiet Luxury": 1.0, "Clean Girl": 0.95, "Old Money": 0.9,
    "Cool Girl": 0.8, "Sexy Elegant": 0.75, "Glam": 0.7,
    "Romantic": 0.7, "Minimalist": 0.7, "Street Style": 0.65,
    "Weekend Casual": 0.6,
}


@dataclass
class QualityScore:
    total: int
    sub_scores: Dict[str, float]
    grade: str

    def as_dict(self) -> Dict[str, float]:
        out = {"total": self.total, "grade": self.grade}
        out.update({k: round(v, 1) for k, v in self.sub_scores.items()})
        return out


def _color_harmony(products: List[pd.Series]) -> float:
    families = [color_family(p.get("color", "")) for p in products]
    families = [f for f in families if f != "other"]
    if len(families) < 2:
        return 0.7
    pairs = list(combinations(families, 2))
    if not pairs:
        return 0.7
    good = 0
    for a, b in pairs:
        if a in NEUTRAL_FAMILIES or b in NEUTRAL_FAMILIES:
            good += 1
        elif a == b:
            good += 1
        elif frozenset({a, b}) in HARMONY_BONUS_PAIRS:
            good += 1
    return good / len(pairs)


def _completeness(slots_filled: List[str]) -> float:
    has_anchor = ("dresses" in slots_filled) or (
        "tops" in slots_filled and "bottoms" in slots_filled
    )
    score = 0.0
    score += 0.45 if has_anchor else 0.0
    score += 0.25 if "shoes" in slots_filled else 0.0
    score += 0.12 if "outerwear" in slots_filled else 0.0
    score += 0.10 if "bags" in slots_filled else 0.0
    score += 0.08 if "accessories" in slots_filled else 0.0
    return min(score, 1.0)


def _wearability(products: List[pd.Series], occasion: str) -> float:
    """Penalize pieces whose formality clashes badly with the occasion."""
    formality_by_material = {
        "sequin": 5, "satin": 4, "silk": 4, "lace": 4, "leather": 3,
        "wool": 3, "cashmere": 4, "merino": 3, "viscose": 3,
        "cotton": 2, "linen": 2, "denim": 1, "canvas": 1, "raffia": 1,
    }
    target = OCCASIONS[occasion].formality
    if not products:
        return 0.6
    deltas = []
    for p in products:
        mat = str(p.get("material", "")).lower()
        f = formality_by_material.get(mat, 3)
        deltas.append(abs(f - target))
    avg_delta = sum(deltas) / len(deltas)
    return max(0.0, 1.0 - (avg_delta / 4.0))


def _trend_relevance(aesthetic: str) -> float:
    return TREND_WEIGHTS.get(aesthetic, 0.6)


def _compatibility(products: List[pd.Series]) -> float:
    """Reward shared style vocabulary across pieces (pairing cohesion)."""
    token_sets = [set(p.get("keyword_set", set()) or set()) for p in products]
    token_sets = [t for t in token_sets if t]
    if len(token_sets) < 2:
        return 0.7
    pairs = list(combinations(token_sets, 2))
    overlaps = [1.0 if (a & b) else 0.0 for a, b in pairs]
    base = sum(overlaps) / len(pairs)
    return 0.4 + 0.6 * base  # floor so cohesive-but-distinct pieces aren't punished


def _grade(total: int) -> str:
    if total >= 90:
        return "Exceptional"
    if total >= 80:
        return "Strong"
    if total >= 70:
        return "Solid"
    if total >= 55:
        return "Workable"
    return "Needs work"


def score_outfit(products: List[pd.Series], slots_filled: List[str]) -> QualityScore:
    aesthetic, _ = classify_aesthetic(products)
    occasion, _ = classify_occasion(products)

    sub = {
        "color_harmony": _color_harmony(products),
        "completeness": _completeness(slots_filled),
        "aesthetic_consistency": aesthetic_consistency(products),
        "occasion_match": min(1.0, classify_occasion(products)[1] * 2.2),
        "wearability": _wearability(products, occasion),
        "trend_relevance": _trend_relevance(aesthetic),
        "compatibility": _compatibility(products),
    }
    total = sum(WEIGHTS[k] * v for k, v in sub.items()) * 100
    total_int = int(round(total))
    return QualityScore(
        total=total_int,
        sub_scores={k: v * 100 for k, v in sub.items()},
        grade=_grade(total_int),
    )
