"""
classify.py
===========
Scoring functions that classify an individual product or a full outfit into the
StyleOS aesthetic and occasion taxonomies. Classification is evidence-based:
keyword matches, palette reinforcement and material affinity each contribute to
a weighted score, and the engine keeps the score so downstream consumers can
reason about confidence rather than just the label.
"""
from __future__ import annotations

from typing import Dict, List, Set, Tuple

import pandas as pd

from .knowledge import (
    AESTHETICS,
    OCCASIONS,
    color_family,
)

# Scoring weights for aesthetic evidence.
W_KEYWORD = 3.0
W_PALETTE = 1.0
W_MATERIAL = 1.0


def _product_tokens(product: pd.Series) -> Set[str]:
    tokens = set(product.get("keyword_set", set()) or set())
    return tokens


def score_aesthetics(products: List[pd.Series]) -> Dict[str, float]:
    """Return a {aesthetic: score} map aggregated across the given products."""
    scores: Dict[str, float] = {name: 0.0 for name in AESTHETICS}
    for product in products:
        tokens = _product_tokens(product)
        color = color_family(product.get("color", ""))
        raw_color = str(product.get("color", "")).lower()
        material = str(product.get("material", "")).lower()
        for name, aes in AESTHETICS.items():
            if tokens & aes.keywords:
                scores[name] += W_KEYWORD * len(tokens & aes.keywords)
            if raw_color in aes.palette or color in aes.palette:
                scores[name] += W_PALETTE
            if material in aes.materials:
                scores[name] += W_MATERIAL
    return scores


def classify_aesthetic(products: List[pd.Series]) -> Tuple[str, float]:
    """Return the dominant aesthetic and a 0-1 confidence."""
    scores = score_aesthetics(products)
    if not any(scores.values()):
        return "Minimalist", 0.0
    best = max(scores, key=scores.get)
    total = sum(scores.values()) or 1.0
    return best, round(scores[best] / total, 3)


def aesthetic_consistency(products: List[pd.Series]) -> float:
    """
    0-1 measure of how tightly the pieces agree on one aesthetic. High when the
    dominant aesthetic dominates the total score; low when evidence is scattered.
    """
    scores = score_aesthetics(products)
    total = sum(scores.values())
    if total <= 0:
        return 0.4
    return round(max(scores.values()) / total, 3)


def score_occasions(products: List[pd.Series]) -> Dict[str, float]:
    """Aggregate occasion fit scores across products."""
    dom_aes, _ = classify_aesthetic(products)
    scores: Dict[str, float] = {name: 0.0 for name in OCCASIONS}
    all_tokens: Set[str] = set()
    for product in products:
        all_tokens |= _product_tokens(product)
    for name, occ in OCCASIONS.items():
        if all_tokens & occ.keywords:
            scores[name] += 2.0 * len(all_tokens & occ.keywords)
        if dom_aes in occ.favored_aesthetics:
            scores[name] += 2.0
    return scores


def classify_occasion(products: List[pd.Series]) -> Tuple[str, float]:
    """Return the best-fit occasion and a 0-1 confidence."""
    scores = score_occasions(products)
    if not any(scores.values()):
        return "Everyday Casual", 0.0
    best = max(scores, key=scores.get)
    total = sum(scores.values()) or 1.0
    return best, round(scores[best] / total, 3)
