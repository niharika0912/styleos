## Live Demo

https://styleos.streamlit.app

---

<div align="center">

# StyleOS

### AI Fashion Intelligence Platform

*A digital stylist, merchandiser and trend analyst — in one platform.*

`Python` · `Streamlit` · `Pandas` · `Rule-Based Intelligence Engine`

</div>

---

## Product Overview

StyleOS is a fashion intelligence platform that transforms a flat product catalog into a curated, explainable styling system. It ingests a brand or marketplace catalog and automatically generates complete outfits, classifies each look into a fashion aesthetic and occasion, scores its quality across seven dimensions, and produces the merchandising and styling narratives a human stylist would write.

It is built for the teams that sit between product and customer — **fashion marketplaces, brands, merchandising teams, personal stylists, and AI fashion startups** — who need to turn inventory into editorial-quality looks at scale.

## Problem Statement

Online fashion catalogs are large, flat, and product-centric. Customers, however, buy *looks*, not isolated SKUs. The work of assembling cohesive outfits, identifying the aesthetic a piece belongs to, judging whether a look is "good", and writing the styling copy that sells it is manual, slow, and inconsistent — and it doesn't scale across thousands of products.

StyleOS closes that gap with a transparent intelligence engine: it curates outfits, explains *why* each one works, scores them objectively, and rolls everything up into trend signals a merchandising team can act on.

## Features

- **Catalog Ingestion** — Upload CSV or Excel catalogs; values are validated and normalized into a canonical schema (colour family, material affinity, style vocabulary).
- **Three-Layer Outfit Engine**
  - *Layer 1 — Within-Brand:* head-to-toe looks from a single house.
  - *Layer 2 — Cross-Brand:* best-of looks mixing the strongest pieces across brands.
  - *Layer 3 — Hero-Piece:* statement garments styled against wardrobe basics.
- **Aesthetic Detection** — Classifies looks into ten aesthetics (Old Money, Glam, Cool Girl, Sexy Elegant, Clean Girl, Quiet Luxury, Romantic, Minimalist, Street Style, Weekend Casual).
- **Occasion Detection** — Tags looks for ten occasions (Office, Brunch, Date Night, Vacation, Travel, Wedding Guest, Party, Dinner, Everyday Casual, Photoshoot).
- **Styling Intelligence** — Every outfit ships with an outfit summary, styling notes, pairing rationale, wearability notes, merchandising notes and a recommended hero piece.
- **Recommendation Engine** — Select any product to get complementary pieces, accessories, footwear, layering, occasions and aesthetics — each with explicit reasoning.
- **Outfit Quality Scoring** — A transparent 0–100 score built from seven weighted sub-scores: colour harmony, completeness, aesthetic consistency, occasion match, wearability, trend relevance and product compatibility.
- **Trend Intelligence Dashboard** — Aggregate volume, average score, dominant aesthetics and occasions, top hero pieces, popular colour combinations and plain-language insights.
- **Outfit Review Table** — A filterable, searchable register of every look, exportable to CSV.

## Architecture

StyleOS separates a pure, testable intelligence engine from a thin presentation layer. All styling logic is declarative and auditable.

```
styleos/
├── app.py                      # Streamlit entry point — orchestration only
├── data/
│   └── sample_catalog.csv      # 60-product sample catalog
├── scripts/
│   └── generate_dataset.py     # Regenerates the sample catalog
├── styleos/
│   ├── engine/                 # Pure intelligence layer (no UI dependencies)
│   │   ├── knowledge.py        # Aesthetics, occasions, colour model, hero pieces
│   │   ├── catalog.py          # Ingestion, validation, normalization
│   │   ├── classify.py         # Aesthetic & occasion classifiers
│   │   ├── scoring.py          # 7-dimension quality scoring engine
│   │   ├── styling.py          # Styling-notes narrative generation
│   │   ├── recommend.py        # Product recommendation engine
│   │   ├── outfit.py           # Three-layer outfit generation
│   │   └── trends.py           # Trend aggregation
│   └── ui/                     # Presentation layer
│       ├── theme.py            # CSS design system & palette tokens
│       └── components.py       # Reusable render helpers
└── requirements.txt
```

**Design principles**

- The `engine` package has zero UI dependencies and can be embedded in an API, batch job, or notebook.
- The knowledge base (`knowledge.py`) is declarative data, so a merchandiser can tune aesthetics, palettes and weights without touching engine logic.
- Scores are decomposed and surfaced, not hidden — every number is explainable.

## Tech Stack

| Layer | Technology |
|---|---|
| Application framework | Streamlit |
| Data processing | Pandas |
| File support | CSV, Excel (openpyxl) |
| Intelligence | Rule-based fashion engine (Python) |
| UI system | Custom CSS design system (Cormorant Garamond / Jost) |

## Installation

```bash
# 1. Clone
git clone https://github.com/<your-username>/styleos.git
cd styleos

# 2. (Recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
streamlit run app.py
```

Then open the local URL Streamlit prints (default `http://localhost:8501`).

1. From the sidebar, **Load Sample Catalog** or upload your own CSV/Excel file.
2. Explore **Outfit Studio** to see curated looks across all three layers.
3. Use **Recommendations** to style around any single product.
4. Review aggregate signals in **Trend Intelligence**.
5. Filter, search and export from the **Outfit Review** table.

### Catalog format

Your catalog must contain these columns (any column order; extra columns are ignored):

| Column | Example |
|---|---|
| `product_id` | `P001` |
| `product_name` | `Silk Charmeuse Blouse` |
| `brand` | `Maison Reverie` |
| `category` | `tops` |
| `color` | `ivory` |
| `material` | `silk` |
| `style_keywords` | `old money;quiet luxury;elegant` |
| `price` | `320.00` |
| `image_url` | `https://…/p001.jpg` |

To regenerate the sample catalog:

```bash
python scripts/generate_dataset.py
```

## Screenshots

> Add screenshots here once running locally.

| View | Preview |
|---|---|
| Outfit Studio | `docs/screenshot-studio.png` |
| Recommendations | `docs/screenshot-recommendations.png` |
| Trend Intelligence | `docs/screenshot-trends.png` |
| Outfit Review | `docs/screenshot-review.png` |

## Future Enhancements

- **Vision-based attribute extraction** from `image_url` to reduce reliance on supplied keywords.
- **Learned scoring weights** trained on engagement/conversion data to replace hand-tuned weights.
- **Personalization** — per-customer aesthetic profiles and body/fit preferences.
- **Inventory-aware merchandising** — bias curation toward overstocked or high-margin SKUs.
- **REST API** exposing the engine for marketplace and PIM integrations.
- **A/B-testable lookbook export** to CMS and email platforms.

---

<div align="center">
<sub>StyleOS · Fashion Intelligence Platform</sub>
</div>
