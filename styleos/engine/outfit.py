"""
outfit.py
=========
The outfit generation engine. Assembles complete looks across three layers:

  Layer 1 — Within-brand: cohesive head-to-toe looks from a single house.
  Layer 2 — Cross-brand: best-of looks mixing the strongest pieces across brands.
  Layer 3 — Hero-piece: a statement garment styled against wardrobe basics.

Each generated outfit is classified, scored and annotated with styling
intelligence so the rest of the platform can consume a single rich object.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product as iproduct
from typing import Dict, List, Optional

import pandas as pd

from .catalog import Catalog
from .classify import classify_aesthetic, classify_occasion
from .scoring import QualityScore, score_outfit
from .styling import StylingNotes, build_styling_notes


@dataclass
class Outfit:
    outfit_id: str
    layer: str
    products: List[pd.Series]
    aesthetic: str
    occasion: str
    score: QualityScore
    notes: StylingNotes

    @property
    def product_ids(self) -> List[str]:
        return [p["product_id"] for p in self.products]

    @property
    def product_names(self) -> List[str]:
        return [p["product_name"] for p in self.products]

    @property
    def slots_filled(self) -> List[str]:
        return [p["category"] for p in self.products]


def _finalize(outfit_id: str, layer: str, pieces: List[pd.Series]) -> Outfit:
    slots = [p["category"] for p in pieces]
    aesthetic, _ = classify_aesthetic(pieces)
    occasion, _ = classify_occasion(pieces)
    score = score_outfit(pieces, slots)
    notes = build_styling_notes(pieces, aesthetic, occasion, score, slots)
    return Outfit(outfit_id, layer, pieces, aesthetic, occasion, score, notes)


def _best_by_keyword_overlap(pool: pd.DataFrame, anchor: pd.Series) -> Optional[pd.Series]:
    """Pick the pool row that best matches the anchor's style vocabulary/palette."""
    if pool.empty:
        return None
    a_tokens = set(anchor.get("keyword_set", set()) or set())
    best_row, best_score = None, -1.0
    for _, row in pool.iterrows():
        tokens = set(row.get("keyword_set", set()) or set())
        s = len(a_tokens & tokens) * 2
        if str(row.get("color", "")).lower() == str(anchor.get("color", "")).lower():
            s += 1
        if s > best_score:
            best_row, best_score = row, s
    return best_row


def _assemble(catalog: Catalog, scope: pd.DataFrame, anchor: pd.Series) -> List[pd.Series]:
    """Build a complete look around an anchor garment, drawn from `scope`."""
    pieces: List[pd.Series] = [anchor]
    used = {anchor["product_id"]}

    def add(category: str, source: pd.DataFrame) -> None:
        pool = source[(source["category"] == category) & (~source["product_id"].isin(used))]
        pick = _best_by_keyword_overlap(pool, anchor)
        if pick is not None:
            pieces.append(pick)
            used.add(pick["product_id"])

    if anchor["category"] == "dresses":
        add("shoes", scope)
    else:
        if anchor["category"] != "tops":
            add("tops", scope)
        if anchor["category"] != "bottoms":
            add("bottoms", scope)
        add("shoes", scope)

    # Optional layers — pull from full catalog so looks always feel complete.
    add("outerwear", scope if not scope.empty else catalog.df)
    add("bags", catalog.df)
    add("accessories", catalog.df)
    return pieces


def generate_within_brand(catalog: Catalog, max_outfits: int = 6) -> List[Outfit]:
    outfits: List[Outfit] = []
    counter = 1
    for brand in catalog.brands:
        scope = catalog.by_brand(brand)
        anchors = pd.concat([
            scope[scope["category"] == "dresses"],
            scope[scope["category"] == "tops"],
        ])
        if anchors.empty:
            continue
        anchor = anchors.iloc[0]
        pieces = _assemble(catalog, scope, anchor)
        if len(pieces) >= 2:
            outfits.append(_finalize(f"L1-{counter:02d}", "Within-Brand", pieces))
            counter += 1
        if len(outfits) >= max_outfits:
            break
    return outfits


def generate_cross_brand(catalog: Catalog, max_outfits: int = 6) -> List[Outfit]:
    outfits: List[Outfit] = []
    counter = 1
    anchors = pd.concat([
        catalog.by_category("dresses"),
        catalog.by_category("tops"),
    ]).reset_index(drop=True)
    step = max(1, len(anchors) // max_outfits)
    for i in range(0, len(anchors), step):
        anchor = anchors.iloc[i]
        pieces = _assemble(catalog, catalog.df, anchor)
        if len(pieces) >= 3:
            outfits.append(_finalize(f"L2-{counter:02d}", "Cross-Brand", pieces))
            counter += 1
        if len(outfits) >= max_outfits:
            break
    return outfits


def generate_hero_piece(catalog: Catalog, max_outfits: int = 6) -> List[Outfit]:
    """Style the catalog's strongest statement pieces against the full closet."""
    outfits: List[Outfit] = []
    counter = 1
    # Statement pieces: highest-priced non-basic items make natural heroes.
    heroes = catalog.df.sort_values("price", ascending=False)
    seen_cats: set = set()
    for _, anchor in heroes.iterrows():
        # Vary the hero category for a diverse set.
        if anchor["category"] in seen_cats and len(seen_cats) < 5:
            continue
        seen_cats.add(anchor["category"])
        pieces = _assemble(catalog, catalog.df, anchor)
        if len(pieces) >= 3:
            outfits.append(_finalize(f"L3-{counter:02d}", "Hero-Piece", pieces))
            counter += 1
        if len(outfits) >= max_outfits:
            break
    return outfits


def generate_all(
    catalog: Catalog,
    *,
    within: int = 6,
    cross: int = 6,
    hero: int = 6,
) -> List[Outfit]:
    return (
        generate_within_brand(catalog, within)
        + generate_cross_brand(catalog, cross)
        + generate_hero_piece(catalog, hero)
    )


def outfits_to_dataframe(outfits: List[Outfit]) -> pd.DataFrame:
    """Flatten outfits into the review-table schema."""
    columns = [
        "outfit_id", "layer", "products", "product_ids", "aesthetic",
        "occasion", "quality_score", "grade", "styling_notes", "recommended_hero",
    ]
    if not outfits:
        return pd.DataFrame(columns=columns)
    rows = []
    for o in outfits:
        rows.append({
            "outfit_id": o.outfit_id,
            "layer": o.layer,
            "products": ", ".join(o.product_names),
            "product_ids": ", ".join(o.product_ids),
            "aesthetic": o.aesthetic,
            "occasion": o.occasion,
            "quality_score": o.score.total,
            "grade": o.score.grade,
            "styling_notes": o.notes.styling_notes,
            "recommended_hero": o.notes.recommended_hero,
        })
    return pd.DataFrame(rows, columns=columns)
