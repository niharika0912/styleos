"""
catalog.py
==========
Catalog ingestion: load a CSV/Excel product file, validate required columns,
normalize values into the canonical schema the engine expects, and expose a
small `Catalog` wrapper with convenience accessors.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

import pandas as pd

from .knowledge import CATEGORIES, parse_keywords

REQUIRED_COLUMNS = [
    "product_id", "product_name", "brand", "category", "color",
    "material", "style_keywords", "price", "image_url",
]

# Map common category spellings onto the canonical taxonomy.
CATEGORY_ALIASES = {
    "top": "tops", "shirt": "tops", "blouse": "tops",
    "bottom": "bottoms", "pants": "bottoms", "trousers": "bottoms",
    "skirt": "bottoms", "jeans": "bottoms",
    "dress": "dresses", "gown": "dresses",
    "outerwear": "outerwear", "coat": "outerwear", "jacket": "outerwear",
    "blazer": "outerwear",
    "shoe": "shoes", "footwear": "shoes",
    "bag": "bags", "handbag": "bags", "purse": "bags",
    "accessory": "accessories", "accessories": "accessories", "jewelry": "accessories",
}


class CatalogError(ValueError):
    """Raised when an uploaded catalog cannot be validated."""


@dataclass
class Catalog:
    df: pd.DataFrame

    def __len__(self) -> int:
        return len(self.df)

    @property
    def brands(self) -> List[str]:
        return sorted(self.df["brand"].dropna().unique().tolist())

    def by_category(self, category: str) -> pd.DataFrame:
        return self.df[self.df["category"] == category]

    def by_brand(self, brand: str) -> pd.DataFrame:
        return self.df[self.df["brand"] == brand]

    def get(self, product_id: str) -> Optional[pd.Series]:
        hit = self.df[self.df["product_id"] == product_id]
        return None if hit.empty else hit.iloc[0]


def _normalize_category(value: str) -> str:
    v = str(value).strip().lower()
    if v in CATEGORIES:
        return v
    return CATEGORY_ALIASES.get(v, v)


def load_catalog(file, *, source_name: str = "upload") -> Catalog:
    """
    Read a product file (CSV or Excel) into a validated, normalized Catalog.

    `file` may be a path string or a file-like object (e.g. a Streamlit upload).
    """
    name = getattr(file, "name", str(file)).lower()
    try:
        if name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(file)
        else:
            df = pd.read_csv(file)
    except Exception as exc:  # noqa: BLE001 - surface a clean message to the UI
        raise CatalogError(f"Could not read {source_name}: {exc}") from exc

    df.columns = [str(c).strip().lower() for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise CatalogError(
            "Catalog is missing required columns: " + ", ".join(missing)
        )

    df = df[REQUIRED_COLUMNS].copy()

    # Normalize text fields.
    for col in ["product_id", "product_name", "brand", "color", "material", "image_url"]:
        df[col] = df[col].astype(str).str.strip()
    df["category"] = df["category"].apply(_normalize_category)
    df["style_keywords"] = df["style_keywords"].fillna("").astype(str)
    df["keyword_set"] = df["style_keywords"].apply(parse_keywords)

    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0.0).round(2)

    df = df.dropna(subset=["product_id", "product_name"])
    df = df[df["product_id"] != ""]
    df = df.drop_duplicates(subset=["product_id"]).reset_index(drop=True)

    if df.empty:
        raise CatalogError("No valid products found in the catalog.")

    return Catalog(df=df)
