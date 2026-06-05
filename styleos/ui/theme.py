"""
theme.py
========
The StyleOS visual system. Injects a custom CSS layer that overrides Streamlit's
default chrome to read as a premium fashion-tech SaaS surface — editorial serif
display type, a cream / champagne / charcoal palette, soft cards, a slim sidebar
and quiet motion. The layout is deliberately constrained and centered so the
content reads well on a standard laptop screen.
"""
from __future__ import annotations

import streamlit as st

# Palette tokens (single source of truth, mirrored into CSS variables).
PALETTE = {
    "cream": "#F7F3EC",
    "soft_beige": "#EDE4D6",
    "champagne": "#D9C2A0",
    "champagne_gold": "#C8A96A",
    "charcoal": "#2B2724",
    "warm_white": "#FBF9F5",
    "dusty_rose": "#C9A6A0",
    "ink": "#1C1916",
    "muted": "#8A8175",
    "line": "#E6DCCB",
}


def _css() -> str:
    p = PALETTE
    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400&family=Jost:wght@300;400;500;600&display=swap');

    :root {{
        --cream: {p['cream']};
        --soft-beige: {p['soft_beige']};
        --champagne: {p['champagne']};
        --gold: {p['champagne_gold']};
        --charcoal: {p['charcoal']};
        --warm-white: {p['warm_white']};
        --dusty-rose: {p['dusty_rose']};
        --ink: {p['ink']};
        --muted: {p['muted']};
        --line: {p['line']};
    }}

    .stApp {{
        background:
            radial-gradient(1100px 520px at 100% -8%, rgba(200,169,106,0.09), transparent 60%),
            radial-gradient(820px 460px at -10% 112%, rgba(201,166,160,0.10), transparent 55%),
            var(--cream);
        color: var(--ink);
        font-family: 'Jost', sans-serif;
    }}

    /* Hide only the menu + Deploy toolbar — NOT the whole header.
       Streamlit puts the collapsed-sidebar expand arrow inside the header,
       so hiding the header entirely would make a closed sidebar unrecoverable. */
    #MainMenu, footer, div[data-testid="stToolbar"], div[data-testid="stDecoration"] {{
        visibility: hidden;
    }}
    /* Keep the header itself present but transparent, so its sidebar controls
       (collapse / expand) remain visible and clickable. */
    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: auto !important;
    }}
    /* Make the sidebar collapse/expand controls clearly visible and on-brand. */
    [data-testid="stExpandSidebarButton"],
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] {{
        visibility: visible !important;
        opacity: 1 !important;
        color: var(--ink) !important;
    }}
    [data-testid="stExpandSidebarButton"] {{
        background: var(--warm-white) !important;
        border: 1px solid var(--line) !important;
        border-radius: 10px !important;
        color: var(--ink) !important;
        box-shadow: 0 6px 18px -10px rgba(43,39,36,0.4) !important;
    }}
    [data-testid="stExpandSidebarButton"] svg,
    [data-testid="stSidebarCollapseButton"] svg {{ color: var(--ink) !important; }}

    /* ---- Fallback 'Catalog Controls' opener (top-left of main area) ---- */
    .so-open-sidebar {{
        display: none;                 /* hidden by default; shown when collapsed */
        position: fixed; top: 14px; left: 14px; z-index: 1000;
        align-items: center; gap: 8px;
        padding: 9px 16px 9px 12px; border-radius: 999px;
        background: var(--charcoal); color: var(--warm-white);
        font-family: 'Jost', sans-serif; font-size: 0.7rem; font-weight: 500;
        letter-spacing: 1.2px; text-transform: uppercase; cursor: pointer;
        box-shadow: 0 10px 26px -12px rgba(43,39,36,0.55);
        transition: background .18s ease, transform .18s ease;
        user-select: none;
    }}
    .so-open-sidebar:hover {{ background: var(--gold); color: var(--ink); transform: translateY(-1px); }}
    .so-open-sidebar .ico {{
        font-size: 1.1rem; line-height: 1; font-weight: 700;
        transform: translateY(-1px);
    }}
    /* Show the opener only while the sidebar is collapsed. In collapsed state
       Streamlit mounts a 'stExpandSidebarButton' in the header; we key off it. */
    body:has([data-testid="stExpandSidebarButton"]) .so-open-sidebar {{
        display: inline-flex;
    }}

    /* Constrained, centered main column — reads well on a laptop */
    .block-container {{
        padding-top: 1.1rem !important;
        padding-bottom: 3rem !important;
        max-width: 1080px !important;
        margin: 0 auto !important;
    }}

    /* ---- Slim sidebar ---- */
    section[data-testid="stSidebar"] {{
        width: 270px !important;
        min-width: 270px !important;
    }}
    section[data-testid="stSidebar"] > div {{
        background: linear-gradient(180deg, var(--warm-white), var(--soft-beige));
        border-right: 1px solid var(--line);
        padding-top: 1.2rem;
    }}
    section[data-testid="stSidebar"] .block-container {{ padding-top: 1rem; }}

    /* ---- Typography ---- */
    h1, h2, h3, h4 {{
        font-family: 'Cormorant Garamond', serif;
        color: var(--ink);
        letter-spacing: 0.3px;
        font-weight: 600;
        margin-bottom: 0.4rem;
    }}
    h1 {{ font-size: 2.7rem; line-height: 1.06; }}
    h2 {{ font-size: 1.9rem; }}
    h3 {{ font-size: 1.35rem; margin-top: 0.6rem; }}
    p, label, span, div, .stMarkdown {{ font-family: 'Jost', sans-serif; }}

    /* ---- Brand lockup (sidebar) ---- */
    .so-brand {{
        font-family: 'Cormorant Garamond', serif;
        font-size: 1.7rem; font-weight: 700; letter-spacing: 2px;
        color: var(--ink); line-height: 1; text-align: center;
    }}
    .so-brand .os {{ color: var(--gold); }}
    .so-tag {{
        font-family: 'Jost', sans-serif; font-size: 0.58rem;
        letter-spacing: 3.5px; text-transform: uppercase; color: var(--muted);
        margin-top: 6px; text-align: center;
    }}

    /* ---- Sidebar step tracker ---- */
    .so-step {{
        display: flex; align-items: flex-start; gap: 11px;
        padding: 11px 13px; border-radius: 12px; margin-bottom: 8px;
        border: 1px solid transparent; transition: all .18s ease;
    }}
    .so-step.active {{ background: var(--warm-white); border-color: var(--line); }}
    .so-step.done   {{ opacity: 0.85; }}
    .so-step .num {{
        width: 24px; height: 24px; border-radius: 50%; flex-shrink: 0;
        display: flex; align-items: center; justify-content: center;
        font-size: 0.72rem; font-weight: 600;
        background: var(--soft-beige); color: var(--muted);
        border: 1px solid var(--line);
    }}
    .so-step.active .num {{ background: var(--gold); color: var(--warm-white); border-color: var(--gold); }}
    .so-step.done .num   {{ background: var(--charcoal); color: var(--warm-white); border-color: var(--charcoal); }}
    .so-step .body .t {{ font-size: 0.82rem; font-weight: 500; color: var(--ink); line-height: 1.2; }}
    .so-step .body .d {{ font-size: 0.68rem; color: var(--muted); margin-top: 3px; line-height: 1.3; }}

    /* ---- Hero ---- */
    .so-hero {{
        border: 1px solid var(--line); border-radius: 18px;
        background: linear-gradient(135deg, var(--warm-white) 0%, var(--cream) 100%);
        padding: 32px 38px; margin-bottom: 18px;
        box-shadow: 0 18px 48px -32px rgba(43,39,36,0.32);
    }}
    .so-eyebrow {{
        font-size: 0.62rem; letter-spacing: 4px; text-transform: uppercase;
        color: var(--gold); font-weight: 600;
    }}
    .so-hero h1 {{ margin: 12px 0 8px 0; }}
    .so-hero p {{ color: var(--muted); font-size: 0.98rem; max-width: 660px; line-height: 1.55; margin: 0; }}

    /* ---- Page heading + helper line under tab headings ---- */
    .so-pagehead {{ margin: 0 0 2px; }}
    .so-pagehead .eyebrow {{
        font-size: 0.6rem; letter-spacing: 4px; text-transform: uppercase;
        color: var(--gold); font-weight: 600; margin-bottom: 8px;
    }}
    .so-pagehead h2 {{
        font-size: 2.15rem; line-height: 1.08; margin: 0 0 8px;
    }}
    .so-help {{
        color: var(--muted); font-size: 0.92rem; line-height: 1.55;
        max-width: 680px; margin: 0 0 24px 0;
    }}

    /* ---- Metric cards ---- */
    .so-metrics {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 4px 0 6px; }}
    .so-metric {{
        background: var(--warm-white); border: 1px solid var(--line);
        border-radius: 14px; padding: 18px 20px; text-align: left;
    }}
    .so-metric .v {{
        font-family: 'Cormorant Garamond', serif; font-size: 2.0rem;
        color: var(--ink); font-weight: 700; line-height: 1;
    }}
    .so-metric .l {{
        font-size: 0.6rem; letter-spacing: 2px; text-transform: uppercase;
        color: var(--muted); margin-top: 9px;
    }}

    /* ---- Cards ---- */
    .so-card {{
        background: var(--warm-white); border: 1px solid var(--line);
        border-radius: 16px; padding: 22px 24px; margin-bottom: 16px;
        transition: transform .18s ease, box-shadow .18s ease;
    }}
    .so-card:hover {{
        transform: translateY(-2px);
        box-shadow: 0 22px 46px -34px rgba(43,39,36,0.42);
    }}
    .so-card-head {{
        display: flex; justify-content: space-between; align-items: flex-start;
        gap: 16px; border-bottom: 1px solid var(--line); padding-bottom: 12px; margin-bottom: 14px;
    }}
    .so-card-title {{ font-family: 'Cormorant Garamond', serif; font-size: 1.45rem; font-weight: 600; line-height: 1.1; }}

    /* ---- Step cards (home workflow) ---- */
    .so-steps3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin: 6px 0 4px; }}
    .so-stepcard {{
        background: var(--warm-white); border: 1px solid var(--line);
        border-radius: 16px; padding: 24px 22px; position: relative;
    }}
    .so-stepcard .badge {{
        width: 34px; height: 34px; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-family: 'Cormorant Garamond', serif; font-size: 1.1rem; font-weight: 700;
        background: var(--gold); color: var(--warm-white); margin-bottom: 14px;
    }}
    .so-stepcard h4 {{ font-size: 1.2rem; margin: 0 0 6px; }}
    .so-stepcard p {{ color: var(--muted); font-size: 0.85rem; line-height: 1.5; margin: 0; }}

    /* ---- Feature grid (home) ---- */
    .so-features {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px; }}
    .so-feature {{
        background: var(--warm-white); border: 1px solid var(--line);
        border-radius: 14px; padding: 18px 20px;
    }}
    .so-feature .ft {{ font-family: 'Cormorant Garamond', serif; font-size: 1.15rem; font-weight: 600; }}
    .so-feature .fd {{ color: var(--muted); font-size: 0.84rem; line-height: 1.5; margin-top: 4px; }}

    /* ---- Chips ---- */
    .so-chip {{
        display: inline-block; font-size: 0.64rem; letter-spacing: 1.4px;
        text-transform: uppercase; padding: 5px 12px; border-radius: 999px;
        border: 1px solid var(--line); background: var(--cream);
        color: var(--ink); margin: 0 6px 6px 0;
    }}
    .so-chip.gold {{ background: var(--gold); border-color: var(--gold); color: var(--warm-white); }}
    .so-chip.rose {{ background: var(--dusty-rose); border-color: var(--dusty-rose); color: var(--warm-white); }}
    .so-chip.ink  {{ background: var(--charcoal); border-color: var(--charcoal); color: var(--warm-white); }}

    /* ---- Score ring ---- */
    .so-score {{
        width: 70px; height: 70px; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-family: 'Cormorant Garamond', serif; font-size: 1.6rem; font-weight: 700;
        color: var(--ink); flex-shrink: 0;
    }}

    /* ---- Note blocks ---- */
    .so-note {{ margin: 11px 0; }}
    .so-note .k {{
        font-size: 0.6rem; letter-spacing: 2px; text-transform: uppercase;
        color: var(--gold); font-weight: 600;
    }}
    .so-note .t {{ color: var(--ink); font-size: 0.9rem; line-height: 1.55; margin-top: 2px; }}

    /* ---- Sub-score bars ---- */
    .so-bar-row {{ display: flex; align-items: center; gap: 12px; margin: 6px 0; }}
    .so-bar-label {{ width: 150px; font-size: 0.74rem; color: var(--muted); text-transform: capitalize; flex-shrink: 0; }}
    .so-bar-track {{ flex: 1; height: 7px; background: var(--soft-beige); border-radius: 999px; overflow: hidden; }}
    .so-bar-fill {{ height: 100%; background: linear-gradient(90deg, var(--champagne), var(--gold)); border-radius: 999px; }}
    .so-bar-val {{ width: 34px; text-align: right; font-size: 0.74rem; color: var(--ink); flex-shrink: 0; }}

    /* ---- Empty state ---- */
    .so-empty {{
        border: 1px dashed var(--champagne); border-radius: 16px;
        background: var(--warm-white); padding: 40px 32px; text-align: center;
    }}
    .so-empty .ic {{ font-size: 1.8rem; color: var(--gold); }}
    .so-empty h3 {{ margin: 10px 0 6px; }}
    .so-empty p {{ color: var(--muted); font-size: 0.9rem; max-width: 460px; margin: 0 auto; line-height: 1.5; }}

    /* ---- Buttons ---- */
    .stButton > button {{
        background: var(--charcoal); color: var(--warm-white);
        border: none; border-radius: 999px; padding: 0.6rem 1.5rem;
        font-family: 'Jost', sans-serif; font-weight: 500; letter-spacing: 1px;
        text-transform: uppercase; font-size: 0.7rem; transition: all .18s ease;
        width: 100%;
    }}
    .stButton > button:hover {{ background: var(--gold); color: var(--ink); transform: translateY(-1px); }}
    .stDownloadButton > button {{
        background: var(--warm-white); color: var(--ink);
        border: 1px solid var(--charcoal); border-radius: 999px;
        font-size: 0.7rem; letter-spacing: 1px; text-transform: uppercase; font-weight: 500;
    }}
    .stDownloadButton > button:hover {{ background: var(--charcoal); color: var(--warm-white); }}

    /* ---- Tabs: a single cohesive nav bar anchored to the content ---- */
    .stTabs {{ margin-top: 0.2rem; }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 2px;
        border-bottom: 1px solid var(--line);
        margin-bottom: 26px;
        flex-wrap: nowrap;            /* keep nav on one line — no orphan tab */
        overflow-x: auto;
        scrollbar-width: none;
    }}
    .stTabs [data-baseweb="tab-list"]::-webkit-scrollbar {{ display: none; }}
    .stTabs [data-baseweb="tab"] {{
        font-family: 'Jost', sans-serif; letter-spacing: 1.4px; text-transform: uppercase;
        font-size: 0.7rem; color: var(--muted); background: transparent;
        padding: 10px 16px; border-radius: 8px 8px 0 0; white-space: nowrap;
        margin-bottom: -1px;          /* sit the active underline ON the border */
    }}
    .stTabs [data-baseweb="tab"]:hover {{ color: var(--ink); }}
    .stTabs [aria-selected="true"] {{
        color: var(--ink); border-bottom: 2px solid var(--gold); font-weight: 600;
    }}
    /* Streamlit draws a highlight bar under tablist — hide it, we use our own */
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {{ background: transparent !important; height: 0 !important; }}

    /* Inputs — tighter label-to-control rhythm for a cohesive filter block */
    .stSelectbox label, .stMultiSelect label, .stTextInput label, .stSlider label {{
        font-size: 0.66rem !important; letter-spacing: 1.5px; text-transform: uppercase;
        color: var(--muted) !important; font-weight: 600;
        margin-bottom: 0.15rem !important;
    }}
    .stSelectbox, .stMultiSelect, .stTextInput {{ margin-bottom: 0.2rem; }}
    /* Selectbox / multiselect control surface */
    div[data-baseweb="select"] > div {{
        border-color: var(--line) !important;
        border-radius: 10px !important;
        background: var(--warm-white) !important;
    }}
    .stTextInput input {{
        border-color: var(--line) !important; border-radius: 10px !important;
        background: var(--warm-white) !important;
    }}
    /* Give the slider room so its value never collides with the label */
    .stSlider {{ padding-top: 0.1rem; }}
    .stSlider [data-baseweb="slider"] {{ margin-top: 0.2rem; }}

    /* Tighten Streamlit's default vertical rhythm so the page feels intentional */
    div[data-testid="stVerticalBlock"] {{ gap: 0.7rem; }}
    div[data-testid="stHorizontalBlock"] {{ gap: 0.9rem; }}
    /* A filter-section kicker (e.g. "Filter Outfits") sits tight to its controls */
    .so-note + div[data-testid="stHorizontalBlock"] {{ margin-top: 0.1rem; }}

    .so-divider {{ height: 1px; background: var(--line); margin: 20px 0; border: none; }}
    .so-muted {{ color: var(--muted); font-size: 0.84rem; line-height: 1.5; }}

    /* Responsive: stack grids on narrow laptops */
    @media (max-width: 920px) {{
        .so-metrics, .so-steps3, .so-features {{ grid-template-columns: 1fr 1fr; }}
    }}
    </style>
    """


def inject() -> None:
    st.markdown(_css(), unsafe_allow_html=True)


def score_color(score: int) -> str:
    """Map a 0-100 score to a palette colour for the score ring border."""
    if score >= 85:
        return PALETTE["champagne_gold"]
    if score >= 75:
        return PALETTE["champagne"]
    if score >= 60:
        return PALETTE["dusty_rose"]
    return PALETTE["muted"]
