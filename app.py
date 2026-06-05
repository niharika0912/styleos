"""
app.py
======
StyleOS — AI Fashion Intelligence Platform.

Entry point. Run with:  streamlit run app.py

The interface is organized as a guided, three-step journey:

  Step 1 — Load a catalog (upload CSV/Excel or load the sample).
  Step 2 — Generate outfits & recommendations from the catalog.
  Step 3 — Review outfit quality, trend signals and styling notes.

A slim sidebar tracks where the user is in that journey. All heavy logic lives
in `styleos.engine`; this file is thin orchestration plus presentation.
"""
from __future__ import annotations

import logging
import os
import sys

import pandas as pd
import streamlit as st

# Allow `streamlit run app.py` from the project root.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from styleos.engine.catalog import Catalog, CatalogError, load_catalog
from styleos.engine.outfit import generate_all, outfits_to_dataframe
from styleos.engine.recommend import recommend_for_product
from styleos.engine.trends import build_trend_report
from styleos.ui import components as C
from styleos.ui import theme

# Lightweight logging — surfaces in the terminal running `streamlit run`.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s · StyleOS · %(levelname)s · %(message)s",
)
log = logging.getLogger("styleos")

st.set_page_config(
    page_title="StyleOS — Fashion Intelligence",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)
theme.inject()

SAMPLE_PATH = os.path.join(os.path.dirname(__file__), "data", "sample_catalog.csv")


# --------------------------------------------------------------------------- #
# State
# --------------------------------------------------------------------------- #
def _ensure_state() -> None:
    st.session_state.setdefault("catalog", None)
    st.session_state.setdefault("outfits", None)
    st.session_state.setdefault("source", None)
    # Identity of the last upload we ingested, so reruns don't re-ingest the
    # same still-attached file (which would wipe generated outfits).
    st.session_state.setdefault("upload_key", None)


def _set_catalog(catalog, source: str) -> None:
    st.session_state.catalog = catalog
    st.session_state.source = source
    st.session_state.outfits = None  # a *new* catalog invalidates old outfits


def _generate(catalog) -> list:
    """
    Run the three-layer outfit engine. No Streamlit caching here on purpose:
    the cache key for a Catalog object is unreliable, and the previous cached
    implementation interacted badly with reruns. Generation is fast enough
    (sub-second on a few-hundred-product catalog) to run directly, and the
    result is held in session_state rather than a cache.
    """
    outfits = generate_all(catalog)
    log.info("Generated %d outfits from %d products.", len(outfits), len(catalog))
    return outfits


def _ensure_outfits(catalog):
    """
    Generate-and-store on first need; reuse what's already in session. Returns
    the outfit list, or None if generation failed (an error is shown to the
    user and logged).
    """
    if st.session_state.outfits is None:
        try:
            with st.spinner("Curating outfits…"):
                st.session_state.outfits = _generate(catalog)
        except Exception as exc:  # noqa: BLE001
            log.exception("Outfit generation failed")
            st.error(
                "Outfit generation failed for this catalog. This usually means "
                "the data is missing the variety needed to build looks (e.g. no "
                f"tops, bottoms or dresses). Details: {exc}"
            )
            return None
    return st.session_state.outfits


def _current_step() -> int:
    if st.session_state.catalog is None:
        return 1
    if st.session_state.outfits is None:
        return 2
    return 3


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
def sidebar() -> None:
    with st.sidebar:
        C.brand_lockup()
        st.markdown('<hr class="so-divider"/>', unsafe_allow_html=True)

        # Journey tracker
        C.step_tracker(
            current=_current_step(),
            has_catalog=st.session_state.catalog is not None,
            has_outfits=st.session_state.outfits is not None,
        )

        st.markdown('<hr class="so-divider"/>', unsafe_allow_html=True)

        # Step 1 controls
        st.markdown(
            '<div class="so-note"><div class="k">Step 1 · Catalog</div></div>',
            unsafe_allow_html=True,
        )
        upload = st.file_uploader(
            "Upload CSV or Excel",
            type=["csv", "xlsx", "xls"],
            help="Required columns: product_id, product_name, brand, category, "
                 "color, material, style_keywords, price, image_url.",
        )
        if upload is not None:
            # A stable identity for this specific file. Only re-ingest when the
            # user attaches a *different* file — otherwise reruns (e.g. clicking
            # Generate) would keep re-loading the same file and reset state.
            upload_key = (upload.name, getattr(upload, "size", None))
            if upload_key != st.session_state.upload_key:
                try:
                    cat = load_catalog(upload, source_name=upload.name)
                    _set_catalog(cat, upload.name)
                    st.session_state.upload_key = upload_key
                    log.info("Ingested upload '%s' (%d products).", upload.name, len(cat))
                    st.success(f"Loaded {len(cat)} products.")
                except CatalogError as exc:
                    # Expected, user-fixable validation problem.
                    log.warning("Catalog validation failed for '%s': %s", upload.name, exc)
                    st.error(f"Could not load this file: {exc}")
                except Exception as exc:  # noqa: BLE001 - never fail silently
                    log.exception("Unexpected error loading '%s'", upload.name)
                    st.error(
                        "An unexpected error occurred while reading this file. "
                        f"Details: {exc}"
                    )
        else:
            # File was removed from the uploader — forget its identity.
            st.session_state.upload_key = None

        if st.button("Load Sample Catalog"):
            cat = load_catalog(SAMPLE_PATH, source_name="StyleOS sample catalog")
            _set_catalog(cat, "Sample catalog (60 products)")
            st.session_state.upload_key = None
            log.info("Loaded sample catalog (%d products).", len(cat))
            st.rerun()

        cat = st.session_state.catalog
        if cat is not None:
            st.markdown(
                f'<div class="so-muted" style="margin-top:10px;">'
                f'<strong style="color:var(--ink);">Active:</strong> {st.session_state.source}<br>'
                f'{len(cat)} products · {len(cat.brands)} brands</div>',
                unsafe_allow_html=True,
            )
            if st.button("Clear Catalog"):
                _set_catalog(None, None)
                st.session_state.catalog = None
                st.session_state.upload_key = None
                st.rerun()

        st.markdown('<hr class="so-divider"/>', unsafe_allow_html=True)
        st.markdown(
            '<div class="so-muted" style="font-size:0.72rem;">StyleOS v1.1 · '
            'Rule-based fashion intelligence engine.</div>',
            unsafe_allow_html=True,
        )


# --------------------------------------------------------------------------- #
# Home / Welcome
# --------------------------------------------------------------------------- #
def view_home(catalog) -> None:
    C.hero(
        "AI Fashion Intelligence Platform",
        "Welcome to StyleOS",
        "StyleOS turns a flat product catalog into curated, explainable outfits. "
        "It acts as a digital stylist, merchandiser and trend analyst — generating "
        "complete looks, detecting their aesthetic and occasion, scoring quality, "
        "and writing the styling notes a professional would.",
    )

    st.markdown("### How it works — three simple steps")
    C.step_cards([
        ("1", "Load a Catalog",
         "Upload your CSV or Excel product file from the sidebar, or load the "
         "built-in 60-product sample to explore instantly."),
        ("2", "Generate",
         "StyleOS curates complete outfits across three layers and builds "
         "per-product styling recommendations — automatically."),
        ("3", "Review",
         "Explore outfit quality scores, trend signals and styling notes, then "
         "export the results for your merchandising workflow."),
    ])

    st.markdown('<hr class="so-divider"/>', unsafe_allow_html=True)

    if catalog is None:
        C.empty_state(
            "◆",
            "No catalog loaded yet",
            "Use the sidebar to load the sample catalog or upload your own file. "
            "Once a catalog is active, the Studio, Recommendations, Trends and "
            "Review tabs unlock automatically.",
        )
        st.write("")
        c1, c2, c3 = st.columns([1, 1.4, 1])
        with c2:
            if st.button("Load the Sample Catalog to Begin"):
                cat = load_catalog(SAMPLE_PATH, source_name="StyleOS sample catalog")
                _set_catalog(cat, "Sample catalog (60 products)")
                st.rerun()
    else:
        st.markdown("### What you can do now")
        C.feature_grid([
            ("Catalog", "Browse and search your normalized product inventory."),
            ("Outfit Studio", "See complete looks across within-brand, cross-brand and hero-piece layers."),
            ("Recommendations", "Pick any product to get complementary pieces, footwear, layering and accessories — with reasons."),
            ("Trend Intelligence", "Read aggregate signals: top aesthetics, occasions, colour stories and quality distribution."),
        ])
        st.write("")
        c1, c2, c3 = st.columns([1, 1.4, 1])
        with c2:
            if st.button("Generate Outfits Now"):
                _ensure_outfits(catalog)
                st.rerun()


# --------------------------------------------------------------------------- #
# Catalog
# --------------------------------------------------------------------------- #
def view_catalog(catalog) -> None:
    C.page_head(
        "Catalog",
        "Your product inventory, normalized into the StyleOS schema. Each item is "
        "parsed for colour family, material and style vocabulary so the engine can "
        "reason about how it behaves in a look. Filter and search below.",
        eyebrow="Inventory",
    )
    C.metric_row([
        (str(len(catalog)), "Products"),
        (str(len(catalog.brands)), "Brands"),
        (str(catalog.df["category"].nunique()), "Categories"),
        (f"${catalog.df['price'].mean():.0f}", "Avg Price"),
    ])
    st.write("")

    cols = st.columns([2, 2, 2])
    with cols[0]:
        cat_filter = st.multiselect("Category", sorted(catalog.df["category"].unique()))
    with cols[1]:
        brand_filter = st.multiselect("Brand", catalog.brands)
    with cols[2]:
        search = st.text_input("Search", placeholder="Search product names…")

    df = catalog.df.copy()
    if cat_filter:
        df = df[df["category"].isin(cat_filter)]
    if brand_filter:
        df = df[df["brand"].isin(brand_filter)]
    if search:
        df = df[df["product_name"].str.contains(search, case=False, na=False)]

    st.dataframe(
        df[["product_id", "product_name", "brand", "category", "color", "material", "price"]],
        use_container_width=True, hide_index=True,
    )


# --------------------------------------------------------------------------- #
# Outfit Studio
# --------------------------------------------------------------------------- #
def view_studio(catalog) -> None:
    C.page_head(
        "Outfit Studio",
        "Complete looks curated across three layers — Within-Brand (one house), "
        "Cross-Brand (best-of mixing) and Hero-Piece (a statement item styled "
        "against basics). Every look is classified, scored 0–100 and explained. "
        "Use the filters below to combine a styling layer with one or more vibes.",
        eyebrow="Curation",
    )

    if st.session_state.outfits is None:
        C.empty_state(
            "✦",
            "No outfits generated yet",
            "Click below to curate outfits from your catalog. This runs the "
            "three-layer generation engine and usually takes a moment.",
        )
        st.write("")
        c1, c2, c3 = st.columns([1, 1.2, 1])
        with c2:
            if st.button("Generate Outfits"):
                _ensure_outfits(catalog)
                st.rerun()
        return

    outfits = st.session_state.outfits
    st.markdown(
        f'<div class="so-muted" style="margin:-8px 0 18px;">'
        f'{len(outfits)} outfits curated · average score '
        f'{sum(o.score.total for o in outfits) / len(outfits):.0f}/100. '
        f'Each card explains why the look works and how it scored.</div>',
        unsafe_allow_html=True,
    )

    # Options drawn from what was actually generated, so a filter is never empty.
    layer_order = ["Within-Brand", "Cross-Brand", "Hero-Piece"]
    layer_opts = [l for l in layer_order if any(o.layer == l for o in outfits)]
    aesthetic_opts = sorted({o.aesthetic for o in outfits})

    # A "Clear Filters" press resets the widget state before they render.
    if st.session_state.get("studio_clear"):
        st.session_state["studio_layer_filter"] = []
        st.session_state["studio_aesthetic_filter"] = []
        st.session_state["studio_clear"] = False

    st.markdown(
        '<div class="so-note"><div class="k">Filter Outfits</div></div>',
        unsafe_allow_html=True,
    )
    fcols = st.columns([3, 3, 1.4])
    with fcols[0]:
        layer_filter = st.multiselect(
            "Styling Layer", layer_opts, key="studio_layer_filter",
            placeholder="All layers",
            help="Within-Brand (one house), Cross-Brand (mixed), Hero-Piece (statement + basics).",
        )
    with fcols[1]:
        aesthetic_filter = st.multiselect(
            "Vibe / Aesthetic", aesthetic_opts, key="studio_aesthetic_filter",
            placeholder="All vibes",
            help="Combine with the layer filter — e.g. Cross-Brand + Glam.",
        )
    with fcols[2]:
        st.markdown('<div style="height:1.65rem;"></div>', unsafe_allow_html=True)
        if st.button("Clear Filters"):
            st.session_state["studio_clear"] = True
            st.rerun()

    # Apply filters (empty selection = no constraint on that dimension).
    filtered = [
        o for o in outfits
        if (not layer_filter or o.layer in layer_filter)
        and (not aesthetic_filter or o.aesthetic in aesthetic_filter)
    ]

    active = bool(layer_filter or aesthetic_filter)
    count_line = f"Showing {len(filtered)} of {len(outfits)} outfits"
    if active:
        bits = []
        if layer_filter:
            bits.append(" / ".join(layer_filter))
        if aesthetic_filter:
            bits.append(" / ".join(aesthetic_filter))
        count_line += " · " + " + ".join(bits)
    st.markdown(
        f'<div class="so-muted" style="margin:14px 0 16px;">{count_line}</div>',
        unsafe_allow_html=True,
    )

    if not filtered:
        C.empty_state(
            "✦",
            "No outfits match these filters",
            "No curated look fits this combination of layer and vibe. Try removing "
            "a vibe or layer, or clear the filters to see everything again.",
        )
        return

    grid = st.columns(2)
    for i, o in enumerate(filtered):
        with grid[i % 2]:
            C.outfit_card(o)


# --------------------------------------------------------------------------- #
# Recommendations
# --------------------------------------------------------------------------- #
def view_recommendations(catalog) -> None:
    C.page_head(
        "Recommendation Engine",
        "Pick any product and StyleOS returns the pieces that complete the look — "
        "complementary garments, footwear, layering and accessories — plus the "
        "occasions and aesthetics it suits. Every suggestion includes the reason "
        "behind it and a match score.",
        eyebrow="Styling Engine",
    )

    options = {
        f"{r['product_name']} · {r['brand']} ({r['product_id']})": r["product_id"]
        for _, r in catalog.df.iterrows()
    }
    label = st.selectbox(
        "Select a product to style around", list(options.keys()),
        help="StyleOS will build a styling bundle around this piece.",
    )
    pid = options[label]
    bundle = recommend_for_product(catalog, pid)
    anchor = bundle["anchor"]

    st.markdown('<div class="so-note"><div class="k">Selected Piece</div></div>', unsafe_allow_html=True)
    C.product_mini(anchor)

    st.markdown(
        f'<div style="margin:10px 0 18px;">'
        f'<span class="so-chip gold">Aesthetics: '
        + " · ".join(a["name"] for a in bundle["aesthetics"]) + "</span>"
        f'<span class="so-chip rose">Occasions: '
        + " · ".join(o["name"] for o in bundle["occasions"]) + "</span></div>",
        unsafe_allow_html=True,
    )

    sections = [
        ("Complementary Pieces", "complementary"),
        ("Footwear", "footwear"),
        ("Layering", "layering"),
        ("Accessories", "accessories"),
    ]
    cols = st.columns(2)
    for idx, (title, key) in enumerate(sections):
        with cols[idx % 2]:
            st.markdown(f"### {title}")
            recs = bundle[key]
            if not recs:
                st.markdown('<div class="so-muted">No strong matches in this catalog.</div>', unsafe_allow_html=True)
            for r in recs:
                C.product_mini(r.product, score=r.score, reason=r.reason)


# --------------------------------------------------------------------------- #
# Trend Intelligence
# --------------------------------------------------------------------------- #
def view_trends(catalog) -> None:
    C.page_head(
        "Trend Intelligence",
        "Aggregate signals from every curated look. Read which aesthetics and "
        "occasions dominate, which colour stories recur, how quality is distributed, "
        "and the plain-language takeaways for your edit.",
        eyebrow="Analytics",
    )

    outfits = _ensure_outfits(catalog)
    if not outfits:
        C.empty_state(
            "✦", "Nothing to analyze yet",
            "Generate outfits first (in Outfit Studio) and trend signals will "
            "appear here automatically.",
        )
        return
    report = build_trend_report(outfits)

    C.metric_row([
        (str(report.total_outfits), "Outfits Generated"),
        (f"{report.average_score:.0f}", "Avg Quality Score"),
        (report.aesthetics[0][0] if report.aesthetics else "—", "Top Aesthetic"),
        (report.occasions[0][0] if report.occasions else "—", "Top Occasion"),
    ])
    st.write("")

    st.markdown("### Key Insights")
    C.insight_list(report.insights)

    left, right = st.columns(2)
    with left:
        C.ranked_bars(report.aesthetics, title="Aesthetic Distribution")
        C.ranked_bars(report.hero_pieces, title="Most Used Hero Pieces")
    with right:
        C.ranked_bars(report.occasions, title="Occasion Distribution")
        C.ranked_bars(report.color_combos, title="Popular Colour Combinations")

    C.ranked_bars(list(report.score_distribution.items()), title="Quality Score Distribution")


# --------------------------------------------------------------------------- #
# Outfit Review
# --------------------------------------------------------------------------- #
def view_review(catalog) -> None:
    C.page_head(
        "Outfit Review",
        "A filterable register of every generated outfit, with scores, "
        "classifications and styling notes. Narrow the set with the filters, then "
        "export the result to CSV for planning or merchandising.",
        eyebrow="Register",
    )

    outfits = _ensure_outfits(catalog)
    if not outfits:
        C.empty_state(
            "✦", "No outfits to review yet",
            "Generate outfits first (in Outfit Studio) and they'll be listed "
            "here for filtering and export.",
        )
        return
    df = outfits_to_dataframe(outfits)

    st.markdown(
        '<div class="so-note" style="margin-bottom:2px;"><div class="k">Filter &amp; Search</div></div>',
        unsafe_allow_html=True,
    )
    cols = st.columns([2, 2, 2, 2])
    with cols[0]:
        layer_f = st.multiselect("Layer", sorted(df["layer"].unique()))
    with cols[1]:
        aes_f = st.multiselect("Aesthetic", sorted(df["aesthetic"].unique()))
    with cols[2]:
        occ_f = st.multiselect("Occasion", sorted(df["occasion"].unique()))
    with cols[3]:
        min_score = st.slider("Min Score", 0, 100, 0, 5)

    search = st.text_input("Search products in outfits", placeholder="e.g. blazer, silk, sneakers")

    view = df.copy()
    if layer_f:
        view = view[view["layer"].isin(layer_f)]
    if aes_f:
        view = view[view["aesthetic"].isin(aes_f)]
    if occ_f:
        view = view[view["occasion"].isin(occ_f)]
    view = view[view["quality_score"] >= min_score]
    if search:
        view = view[view["products"].str.contains(search, case=False, na=False)]

    st.markdown(
        f'<div class="so-muted" style="margin:6px 0 10px;">Showing {len(view)} of {len(df)} outfits</div>',
        unsafe_allow_html=True,
    )
    st.dataframe(
        view[["outfit_id", "layer", "products", "aesthetic", "occasion", "quality_score", "grade"]],
        use_container_width=True, hide_index=True,
    )

    with st.expander("View styling notes & hero recommendations"):
        st.dataframe(
            view[["outfit_id", "styling_notes", "recommended_hero"]],
            use_container_width=True, hide_index=True,
        )

    st.download_button(
        "Export filtered outfits (CSV)", data=view.to_csv(index=False).encode("utf-8"),
        file_name="styleos_outfits.csv", mime="text/csv",
    )


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> None:
    _ensure_state()
    C.sidebar_opener()  # visible fallback to reopen the sidebar if collapsed
    sidebar()
    catalog = st.session_state.catalog

    if catalog is None:
        # Pre-catalog: show only Home so the next action is unmistakable.
        view_home(catalog)
        return

    tabs = st.tabs([
        "Home", "Catalog", "Outfit Studio", "Recommendations",
        "Trend Intelligence", "Outfit Review",
    ])
    with tabs[0]:
        view_home(catalog)
    with tabs[1]:
        view_catalog(catalog)
    with tabs[2]:
        view_studio(catalog)
    with tabs[3]:
        view_recommendations(catalog)
    with tabs[4]:
        view_trends(catalog)
    with tabs[5]:
        view_review(catalog)


if __name__ == "__main__":
    main()
