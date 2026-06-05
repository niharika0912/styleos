"""
components.py
=============
Reusable HTML render helpers built on top of the StyleOS theme. Keeping the
markup here keeps `app.py` declarative and readable.
"""
from __future__ import annotations

from typing import List, Tuple

import streamlit as st

from .theme import PALETTE, score_color


# --------------------------------------------------------------------------- #
# Brand + navigation
# --------------------------------------------------------------------------- #
def brand_lockup() -> None:
    st.markdown(
        """
        <div class="so-brand">Style<span class="os">OS</span></div>
        <div class="so-tag">Fashion Intelligence</div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_opener() -> None:
    """
    A visible, on-brand fallback control that re-opens the sidebar if a user has
    collapsed it. It only appears while the sidebar is collapsed (driven by the
    body[data-sidebar-state] attribute Streamlit sets) and, when clicked, fires
    Streamlit's own native expand control — we drive the real control rather than
    hiding it or faking the behaviour.
    """
    st.markdown(
        """
        <div id="so-open-sidebar" class="so-open-sidebar" role="button" tabindex="0"
             title="Open catalog controls">
            <span class="ico">›</span>
            <span class="lbl">Catalog&nbsp;Controls</span>
        </div>
        <script>
        (function() {
          const doc = window.parent.document;
          function findExpand() {
            return doc.querySelector('[data-testid="stExpandSidebarButton"]')
                || doc.querySelector('[data-testid="stSidebarCollapsedControl"] button')
                || doc.querySelector('[data-testid="collapsedControl"] button')
                || doc.querySelector('[data-testid="collapsedControl"]');
          }
          function wire() {
            const btn = doc.getElementById('so-open-sidebar');
            if (!btn || btn.dataset.wired) return;
            btn.dataset.wired = '1';
            btn.addEventListener('click', function() {
              const el = findExpand();
              if (el) el.click();
            });
          }
          wire();
          // Re-wire after Streamlit re-renders.
          const obs = new MutationObserver(wire);
          obs.observe(doc.body, {childList: true, subtree: true});
        })();
        </script>
        """,
        unsafe_allow_html=True,
    )


def step_tracker(current: int, has_catalog: bool, has_outfits: bool) -> None:
    """Render the 3-step journey tracker in the sidebar."""
    steps = [
        ("Load Catalog", "Upload or load sample products"),
        ("Generate", "Curate outfits & recommendations"),
        ("Review", "Quality, trends & styling notes"),
    ]
    done = {1: has_catalog, 2: has_outfits, 3: False}
    html = ['<div style="margin-top:4px;">']
    for i, (title, desc) in enumerate(steps, start=1):
        cls = "so-step"
        if done.get(i):
            cls += " done"
        if i == current:
            cls += " active"
        html.append(
            f'<div class="{cls}"><div class="num">{i}</div>'
            f'<div class="body"><div class="t">{title}</div>'
            f'<div class="d">{desc}</div></div></div>'
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# Headings
# --------------------------------------------------------------------------- #
def hero(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="so-hero">
            <div class="so-eyebrow">{eyebrow}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_head(title: str, helper: str, eyebrow: str = "") -> None:
    """A tab heading with an optional gold kicker and a helper line beneath it."""
    eyebrow_html = f'<div class="eyebrow">{eyebrow}</div>' if eyebrow else ""
    st.markdown(
        f'<div class="so-pagehead">{eyebrow_html}<h2>{title}</h2></div>'
        f'<div class="so-help">{helper}</div>',
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------- #
# Layout pieces
# --------------------------------------------------------------------------- #
def metric_row(items: List[Tuple[str, str]]) -> None:
    cells = "".join(
        f'<div class="so-metric"><div class="v">{v}</div><div class="l">{l}</div></div>'
        for v, l in items
    )
    st.markdown(f'<div class="so-metrics">{cells}</div>', unsafe_allow_html=True)


def step_cards(steps: List[Tuple[str, str, str]]) -> None:
    """Three workflow cards: (number, title, description)."""
    cells = "".join(
        f'<div class="so-stepcard"><div class="badge">{n}</div>'
        f'<h4>{t}</h4><p>{d}</p></div>'
        for n, t, d in steps
    )
    st.markdown(f'<div class="so-steps3">{cells}</div>', unsafe_allow_html=True)


def feature_grid(features: List[Tuple[str, str]]) -> None:
    cells = "".join(
        f'<div class="so-feature"><div class="ft">{t}</div><div class="fd">{d}</div></div>'
        for t, d in features
    )
    st.markdown(f'<div class="so-features">{cells}</div>', unsafe_allow_html=True)


def empty_state(icon: str, title: str, message: str) -> None:
    st.markdown(
        f'<div class="so-empty"><div class="ic">{icon}</div>'
        f'<h3>{title}</h3><p>{message}</p></div>',
        unsafe_allow_html=True,
    )


def chips(values: List[str], variant: str = "") -> str:
    cls = f"so-chip {variant}".strip()
    return "".join(f'<span class="{cls}">{v}</span>' for v in values)


# --------------------------------------------------------------------------- #
# Scoring visuals
# --------------------------------------------------------------------------- #
def subscore_bars(sub_scores: dict) -> str:
    rows = []
    for key, val in sub_scores.items():
        label = key.replace("_", " ")
        rows.append(
            f'<div class="so-bar-row">'
            f'<div class="so-bar-label">{label}</div>'
            f'<div class="so-bar-track"><div class="so-bar-fill" style="width:{val:.0f}%"></div></div>'
            f'<div class="so-bar-val">{val:.0f}</div></div>'
        )
    return "".join(rows)


def outfit_card(outfit) -> None:
    s = outfit.score
    ring = score_color(s.total)
    notes = outfit.notes
    products_html = chips(outfit.product_names)
    bars = subscore_bars(s.sub_scores)

    st.markdown(
        f"""
        <div class="so-card">
            <div class="so-card-head">
                <div>
                    <div class="so-card-title">{outfit.outfit_id} · {outfit.aesthetic}</div>
                    <div class="so-muted">{outfit.layer} · styled for {outfit.occasion}</div>
                </div>
                <div class="so-score" style="border: 3px solid {ring};">{s.total}</div>
            </div>
            <div style="margin-bottom:12px;">
                <span class="so-chip gold">{outfit.aesthetic}</span>
                <span class="so-chip rose">{outfit.occasion}</span>
                <span class="so-chip ink">{s.grade}</span>
            </div>
            <div style="margin-bottom:14px;">{products_html}</div>
            <div class="so-note"><div class="k">Outfit Summary</div><div class="t">{notes.summary}</div></div>
            <div class="so-note"><div class="k">Why It Works</div><div class="t">{notes.pairing_explanation}</div></div>
            <div class="so-note"><div class="k">Styling Notes</div><div class="t">{notes.styling_notes}</div></div>
            <div class="so-note"><div class="k">Wearability</div><div class="t">{notes.wearability_notes}</div></div>
            <div class="so-note"><div class="k">Merchandising</div><div class="t">{notes.merchandising_notes}</div></div>
            <div class="so-note"><div class="k">Recommended Hero Piece</div><div class="t">{notes.recommended_hero}</div></div>
            <hr class="so-divider"/>
            <div class="so-note"><div class="k">Quality Breakdown</div></div>
            {bars}
        </div>
        """,
        unsafe_allow_html=True,
    )


def product_mini(product, score: float = None, reason: str = "") -> None:
    score_html = (
        f'<span class="so-chip gold">match {score:.0%}</span>' if score is not None else ""
    )
    reason_html = f'<div class="so-muted" style="margin-top:6px;">{reason}</div>' if reason else ""
    st.markdown(
        f"""
        <div class="so-card" style="padding:16px 18px; margin-bottom:10px;">
            <div style="display:flex; justify-content:space-between; align-items:baseline; gap:12px;">
                <div>
                    <div style="font-family:'Cormorant Garamond',serif; font-size:1.15rem; font-weight:600;">
                        {product['product_name']}
                    </div>
                    <div class="so-muted">{product['brand']} · {product['category']} · {product['color']} · ${product['price']:.0f}</div>
                </div>
                {score_html}
            </div>
            {reason_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def insight_list(insights: List[str]) -> None:
    items = "".join(
        f'<div class="so-note"><div class="t">— {i}</div></div>' for i in insights
    )
    st.markdown(f'<div class="so-card">{items}</div>', unsafe_allow_html=True)


def ranked_bars(pairs: List[Tuple[str, int]], title: str = "") -> None:
    if not pairs:
        st.markdown('<div class="so-card so-muted">No data yet.</div>', unsafe_allow_html=True)
        return
    top = max(v for _, v in pairs) or 1
    head = f'<div class="so-note"><div class="k">{title}</div></div>' if title else ""
    rows = []
    for name, val in pairs:
        pct = (val / top) * 100
        rows.append(
            f'<div class="so-bar-row">'
            f'<div class="so-bar-label" style="width:175px;">{name}</div>'
            f'<div class="so-bar-track"><div class="so-bar-fill" style="width:{pct:.0f}%"></div></div>'
            f'<div class="so-bar-val">{val}</div></div>'
        )
    st.markdown(f'<div class="so-card">{head}{"".join(rows)}</div>', unsafe_allow_html=True)
