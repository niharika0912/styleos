"""
knowledge.py
============
The StyleOS domain knowledge base. This is the curated fashion-styling logic the
rule-based intelligence engine reasons over: aesthetic definitions, occasion
profiles, a color-harmony model, material affinities and the canonical wardrobe
"hero pieces". Keeping this as declarative data (rather than scattered through
the engine) makes the styling logic auditable and easy for a merchandising team
to tune.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Set

# ---------------------------------------------------------------------------
# Garment taxonomy
# ---------------------------------------------------------------------------

CATEGORIES: List[str] = [
    "tops", "bottoms", "dresses", "outerwear", "shoes", "bags", "accessories",
]

# An outfit slot map. Dress-based looks skip top/bottom.
SEPARATE_SLOTS = ["tops", "bottoms", "shoes"]
DRESS_SLOTS = ["dresses", "shoes"]
OPTIONAL_SLOTS = ["outerwear", "bags", "accessories"]


# ---------------------------------------------------------------------------
# Aesthetics
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Aesthetic:
    name: str
    keywords: Set[str]
    palette: Set[str]              # colors that reinforce the aesthetic
    materials: Set[str]            # materials that reinforce the aesthetic
    description: str


AESTHETICS: Dict[str, Aesthetic] = {
    "Old Money": Aesthetic(
        "Old Money",
        {"old money", "timeless", "tailored", "classic", "heritage", "refined"},
        {"camel", "cream", "ivory", "charcoal", "beige", "navy"},
        {"wool", "cashmere", "silk", "leather"},
        "Understated heritage dressing — tailoring, natural fibers and a muted, "
        "moneyed palette that signals quality over logos.",
    ),
    "Glam": Aesthetic(
        "Glam",
        {"glam", "evening", "statement", "sparkle", "luxe"},
        {"champagne", "champagne gold", "black", "gold"},
        {"sequin", "satin", "silk", "gold"},
        "High-shine, evening-ready dressing built for impact under light.",
    ),
    "Cool Girl": Aesthetic(
        "Cool Girl",
        {"cool girl", "edgy", "effortless", "off-duty"},
        {"black", "indigo", "charcoal", "light wash"},
        {"denim", "leather", "merino"},
        "Effortless, slightly undone dressing — denim, leather and a confident "
        "neutral palette.",
    ),
    "Sexy Elegant": Aesthetic(
        "Sexy Elegant",
        {"sexy elegant", "evening", "feminine", "refined"},
        {"black", "champagne", "dusty rose"},
        {"satin", "silk", "leather", "lace"},
        "Body-conscious silhouettes in luxe fabrics — sensual but never costume.",
    ),
    "Clean Girl": Aesthetic(
        "Clean Girl",
        {"clean girl", "minimalist", "crisp", "smart casual", "refined"},
        {"white", "warm white", "cream", "beige", "black"},
        {"cotton", "linen", "merino", "leather"},
        "Polished minimalism — crisp neutrals, clean lines and a quiet, groomed "
        "finish.",
    ),
    "Quiet Luxury": Aesthetic(
        "Quiet Luxury",
        {"quiet luxury", "refined", "timeless", "tailored", "luxe"},
        {"camel", "cream", "charcoal", "beige", "champagne"},
        {"cashmere", "wool", "silk", "leather"},
        "Investment dressing defined by fabric and cut rather than branding.",
    ),
    "Romantic": Aesthetic(
        "Romantic",
        {"romantic", "feminine", "soft", "pretty"},
        {"dusty rose", "cream", "champagne", "warm white", "ivory"},
        {"silk", "satin", "lace", "viscose"},
        "Soft, feminine dressing — fluid fabrics, blush tones and delicate detail.",
    ),
    "Minimalist": Aesthetic(
        "Minimalist",
        {"minimalist", "clean", "basic", "essential", "smart casual"},
        {"black", "white", "cream", "charcoal", "beige"},
        {"cotton", "wool", "leather", "merino"},
        "Reductive dressing — neutral palette, architectural lines, zero noise.",
    ),
    "Street Style": Aesthetic(
        "Street Style",
        {"street style", "edgy", "everyday", "relaxed", "off-duty"},
        {"black", "indigo", "light wash", "white"},
        {"denim", "leather", "cotton", "canvas"},
        "Urban, layered dressing with attitude — denim, sneakers and statement "
        "outerwear.",
    ),
    "Weekend Casual": Aesthetic(
        "Weekend Casual",
        {"weekend casual", "relaxed", "everyday", "cozy", "basic"},
        {"cream", "beige", "indigo", "light wash", "warm white"},
        {"cotton", "denim", "wool", "merino"},
        "Easy off-duty dressing — comfortable fabrics and an approachable palette.",
    ),
}


# ---------------------------------------------------------------------------
# Occasions
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Occasion:
    name: str
    keywords: Set[str]
    favored_aesthetics: Set[str]
    formality: int                 # 1 (very casual) .. 5 (formal)
    description: str


OCCASIONS: Dict[str, Occasion] = {
    "Office": Occasion(
        "Office", {"office", "tailored", "smart casual", "work"},
        {"Old Money", "Quiet Luxury", "Clean Girl", "Minimalist"}, 4,
        "Polished, tailored looks appropriate for a professional setting.",
    ),
    "Brunch": Occasion(
        "Brunch", {"brunch", "feminine", "summer", "relaxed"},
        {"Romantic", "Clean Girl", "Weekend Casual"}, 2,
        "Relaxed daytime dressing with a put-together, social ease.",
    ),
    "Date Night": Occasion(
        "Date Night", {"date", "evening", "feminine", "sexy elegant"},
        {"Sexy Elegant", "Romantic", "Glam"}, 4,
        "Alluring evening looks that balance confidence and refinement.",
    ),
    "Vacation": Occasion(
        "Vacation", {"vacation", "summer", "relaxed", "travel"},
        {"Clean Girl", "Weekend Casual", "Romantic"}, 2,
        "Breezy, comfortable dressing built for warm-weather travel.",
    ),
    "Travel": Occasion(
        "Travel", {"travel", "relaxed", "cozy", "classic"},
        {"Quiet Luxury", "Weekend Casual", "Minimalist"}, 3,
        "Comfortable yet pulled-together looks for transit days.",
    ),
    "Wedding Guest": Occasion(
        "Wedding Guest", {"wedding", "evening", "feminine", "elegant"},
        {"Romantic", "Glam", "Sexy Elegant", "Quiet Luxury"}, 5,
        "Elevated, celebratory dressing that respects a formal dress code.",
    ),
    "Party": Occasion(
        "Party", {"party", "evening", "statement", "glam"},
        {"Glam", "Sexy Elegant", "Cool Girl"}, 4,
        "High-energy evening looks designed to stand out.",
    ),
    "Dinner": Occasion(
        "Dinner", {"dinner", "evening", "refined", "elegant"},
        {"Quiet Luxury", "Sexy Elegant", "Old Money"}, 4,
        "Refined evening dressing for an upscale dinner setting.",
    ),
    "Everyday Casual": Occasion(
        "Everyday Casual", {"everyday", "basic", "relaxed", "off-duty"},
        {"Weekend Casual", "Street Style", "Minimalist", "Cool Girl"}, 1,
        "Comfortable, repeatable looks for daily wear.",
    ),
    "Photoshoot": Occasion(
        "Photoshoot", {"photoshoot", "statement", "editorial", "glam"},
        {"Glam", "Cool Girl", "Street Style", "Sexy Elegant"}, 3,
        "Visually striking, editorial-leaning looks built for the camera.",
    ),
}


# ---------------------------------------------------------------------------
# Color harmony model
# ---------------------------------------------------------------------------

# Map free-text color names to a coarse hue/neutral family for harmony scoring.
COLOR_FAMILY: Dict[str, str] = {
    "ivory": "neutral-light", "white": "neutral-light", "warm white": "neutral-light",
    "cream": "neutral-light", "beige": "neutral-warm", "camel": "neutral-warm",
    "champagne": "neutral-warm", "champagne gold": "metallic", "gold": "metallic",
    "charcoal": "neutral-dark", "black": "neutral-dark",
    "navy": "cool", "indigo": "cool", "light wash": "cool",
    "dusty rose": "warm-accent",
}

# Neutral families pair with everything; these are the explicitly "harmonious"
# accent/neutral combinations beyond the universal neutral rule.
HARMONY_BONUS_PAIRS: Set[frozenset] = {
    frozenset({"neutral-warm", "warm-accent"}),
    frozenset({"neutral-light", "warm-accent"}),
    frozenset({"metallic", "neutral-dark"}),
    frozenset({"metallic", "neutral-warm"}),
    frozenset({"cool", "neutral-light"}),
}

NEUTRAL_FAMILIES = {"neutral-light", "neutral-warm", "neutral-dark"}


def color_family(color: str) -> str:
    return COLOR_FAMILY.get((color or "").strip().lower(), "other")


# ---------------------------------------------------------------------------
# Hero pieces — closet basics used for Layer-3 styling
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class HeroPiece:
    name: str
    category: str
    pairs_with_aesthetics: Set[str]
    note: str


HERO_PIECES: List[HeroPiece] = [
    HeroPiece("Classic Blue Jeans", "bottoms",
              {"Cool Girl", "Street Style", "Weekend Casual", "Clean Girl"},
              "The universal anchor — dresses any statement top up or down."),
    HeroPiece("Crisp White Shirt", "tops",
              {"Clean Girl", "Minimalist", "Quiet Luxury", "Old Money"},
              "A blank canvas that sharpens bold bottoms and softens evening pieces."),
    HeroPiece("White Leather Sneakers", "shoes",
              {"Clean Girl", "Street Style", "Weekend Casual", "Cool Girl"},
              "Lowers the formality of tailored or feminine pieces for daytime wear."),
    HeroPiece("Tailored Black Blazer", "outerwear",
              {"Old Money", "Quiet Luxury", "Minimalist", "Sexy Elegant"},
              "Instant polish — structures slip dresses and casual separates alike."),
    HeroPiece("Little Black Dress", "dresses",
              {"Sexy Elegant", "Glam", "Minimalist", "Quiet Luxury"},
              "The fastest route to evening-ready; restyle with shoes and accessories."),
    HeroPiece("Camel Trench Coat", "outerwear",
              {"Old Money", "Quiet Luxury", "Clean Girl"},
              "A heritage topper that elevates everything beneath it."),
    HeroPiece("Black Leather Pumps", "shoes",
              {"Sexy Elegant", "Quiet Luxury", "Old Money", "Glam"},
              "Sharpens trousers and dresses for office-to-evening versatility."),
    HeroPiece("Gold Hoop Earrings", "accessories",
              {"Glam", "Cool Girl", "Clean Girl"},
              "A warm metallic finishing note that lifts an otherwise plain look."),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_keywords(raw: str) -> Set[str]:
    """Split a `style_keywords` cell into a normalized set of tokens."""
    if not raw:
        return set()
    return {k.strip().lower() for k in str(raw).replace(",", ";").split(";") if k.strip()}
