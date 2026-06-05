"""
recommend.py
============
The product recommendation engine. Given a single selected product it returns
complementary products, accessories, footwear and layering pieces, plus the
occasions and aesthetics the product supports — each with an explicit reason.
Scoring blends shared style vocabulary, palette harmony and brand affinity.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import pandas as pd

from .catalog import Catalog
from .classify import classify_aesthetic, classify_occasion
from .knowledge import (
    AESTHETICS,
    NEUTRAL_FAMILIES,
    OCCASIONS,
    color_family,
)


@dataclass
class Recommendation:
    product: pd.Series
    score: float
    reason: str


def _affinity(anchor: pd.Series, candidate: pd.Series) -> Tuple[float, List[str]]:
    """Return a 0-1 affinity score and the reasons that produced it."""
    reasons: List[str] = []
    score = 0.0

    a_tokens = set(anchor.get("keyword_set", set()) or set())
    c_tokens = set(candidate.get("keyword_set", set()) or set())
    shared = a_tokens & c_tokens
    if shared:
        score += min(0.5, 0.18 * len(shared))
        reasons.append(f"shares the {', '.join(sorted(shared))} sensibility")

    a_fam = color_family(anchor.get("color", ""))
    c_fam = color_family(candidate.get("color", ""))
    if c_fam in NEUTRAL_FAMILIES or a_fam in NEUTRAL_FAMILIES:
        score += 0.25
        reasons.append("its palette grounds the look in an easy neutral")
    elif a_fam == c_fam:
        score += 0.2
        reasons.append("a tonal colour match")

    if anchor.get("brand") == candidate.get("brand"):
        score += 0.1
        reasons.append(f"same house ({candidate['brand']}) for a coherent story")

    return min(score, 1.0), reasons


def _top(anchor: pd.Series, pool: pd.DataFrame, n: int) -> List[Recommendation]:
    recs: List[Recommendation] = []
    for _, cand in pool.iterrows():
        if cand["product_id"] == anchor["product_id"]:
            continue
        s, reasons = _affinity(anchor, cand)
        if s <= 0:
            continue
        reason = "Pairs well because it " + (
            "; ".join(reasons) if reasons else "complements the piece"
        ) + "."
        recs.append(Recommendation(product=cand, score=round(s, 3), reason=reason))
    recs.sort(key=lambda r: r.score, reverse=True)
    return recs[:n]


def recommend_for_product(
    catalog: Catalog, product_id: str, *, n_each: int = 3
) -> Dict[str, object]:
    """
    Build a full recommendation bundle for the selected product:
    complementary products, accessories, footwear, layering, occasions, aesthetics.
    """
    anchor = catalog.get(product_id)
    if anchor is None:
        raise KeyError(f"Unknown product_id: {product_id}")

    anchor_cat = anchor["category"]

    # Complementary products: garments in the categories needed to complete a look.
    complement_cats = {
        "tops": ["bottoms", "outerwear"],
        "bottoms": ["tops", "outerwear"],
        "dresses": ["outerwear"],
        "outerwear": ["tops", "bottoms", "dresses"],
        "shoes": ["dresses", "bottoms"],
        "bags": ["dresses", "outerwear"],
        "accessories": ["dresses", "tops"],
    }.get(anchor_cat, ["tops", "bottoms"])
    complement_pool = catalog.df[catalog.df["category"].isin(complement_cats)]

    bundle = {
        "anchor": anchor,
        "complementary": _top(anchor, complement_pool, n_each),
        "accessories": _top(anchor, catalog.by_category("accessories"), n_each),
        "footwear": _top(anchor, catalog.by_category("shoes"), n_each),
        "layering": _top(anchor, catalog.by_category("outerwear"), n_each),
    }

    # Occasions & aesthetics the anchor itself supports, with reasoning.
    aes_scores = []
    a_tokens = set(anchor.get("keyword_set", set()) or set())
    a_fam = color_family(anchor.get("color", ""))
    a_mat = str(anchor.get("material", "")).lower()
    for name, aes in AESTHETICS.items():
        s = 0
        if a_tokens & aes.keywords:
            s += 3 * len(a_tokens & aes.keywords)
        if str(anchor.get("color", "")).lower() in aes.palette or a_fam in aes.palette:
            s += 1
        if a_mat in aes.materials:
            s += 1
        if s:
            aes_scores.append((name, s))
    aes_scores.sort(key=lambda x: x[1], reverse=True)
    bundle["aesthetics"] = [
        {"name": n, "reason": AESTHETICS[n].description} for n, _ in aes_scores[:3]
    ] or [{"name": "Minimalist", "reason": AESTHETICS["Minimalist"].description}]

    occ_scores = []
    dom_aes = aes_scores[0][0] if aes_scores else "Minimalist"
    for name, occ in OCCASIONS.items():
        s = 0
        if a_tokens & occ.keywords:
            s += 2 * len(a_tokens & occ.keywords)
        if dom_aes in occ.favored_aesthetics:
            s += 2
        if s:
            occ_scores.append((name, s))
    occ_scores.sort(key=lambda x: x[1], reverse=True)
    bundle["occasions"] = [
        {"name": n, "reason": OCCASIONS[n].description} for n, _ in occ_scores[:3]
    ] or [{"name": "Everyday Casual", "reason": OCCASIONS["Everyday Casual"].description}]

    return bundle
