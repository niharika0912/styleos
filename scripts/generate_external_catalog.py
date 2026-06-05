"""
Generate a fresh external StyleOS catalog (~180 products) with no overlap with
the bundled sample. Products are composed from curated, schema-valid building
blocks so that aesthetics, occasions and colour-harmony all resolve against the
engine's known vocabulary — guaranteeing rich outfit generation and trends.

Output: styleos_external_catalog_200_products.csv
"""
from __future__ import annotations

import csv
import random

random.seed(42)  # reproducible

# Engine-known colours (so colour-harmony scoring fires) + a few extra realistic
# tones that simply fall into the "other" family (still valid, just neutral).
ENGINE_COLORS = [
    "ivory", "white", "warm white", "cream", "beige", "camel", "champagne",
    "champagne gold", "charcoal", "black", "navy", "indigo", "light wash",
    "dusty rose",
]
EXTRA_COLORS = ["sage", "taupe", "burgundy", "espresso", "stone", "blush", "ecru"]

# Fictional houses — none from the sample (Maison Reverie, Atelier Nord, Lune
# Studio, Velvet Hour, Solene).
BRANDS = [
    "Marlowe & Crane", "Verdana Atelier", "Cassien Paris", "House of Aveline",
    "Norrland Studio", "Lúm Collective", "Eloise Saint", "Brixton Hale",
    "Maison Dovere", "Theory of Linen", "Calier", "Sable & Stone",
]

# Aesthetic profiles: requested aesthetic name -> keyword set drawn from the
# engine vocabulary so classification actually resolves to a real label.
# (Streetwear -> Street Style, plus Business Casual and Resort mapped sensibly.)
AESTHETIC_PROFILES = {
    "Old Money": ["old money", "timeless", "tailored", "classic", "heritage", "refined"],
    "Quiet Luxury": ["quiet luxury", "refined", "timeless", "tailored", "luxe"],
    "Glam": ["glam", "evening", "statement", "sparkle", "luxe"],
    "Cool Girl": ["cool girl", "edgy", "effortless", "off-duty"],
    "Clean Girl": ["clean girl", "minimalist", "crisp", "smart casual", "refined"],
    "Minimalist": ["minimalist", "clean", "essential", "smart casual"],
    "Streetwear": ["street style", "edgy", "everyday", "relaxed", "off-duty"],
    "Romantic": ["romantic", "feminine", "soft", "pretty"],
    "Business Casual": ["smart casual", "tailored", "office", "work", "refined"],
    "Resort": ["vacation", "summer", "relaxed", "travel"],
}

# Occasion keyword add-ons that complement aesthetics (optional spice).
OCCASION_TAGS = {
    "Old Money": ["office", "dinner", "classic"],
    "Quiet Luxury": ["office", "dinner", "refined"],
    "Glam": ["party", "evening", "photoshoot"],
    "Cool Girl": ["everyday", "off-duty", "photoshoot"],
    "Clean Girl": ["office", "brunch", "smart casual"],
    "Minimalist": ["everyday", "office", "smart casual"],
    "Streetwear": ["everyday", "off-duty"],
    "Romantic": ["brunch", "wedding", "date"],
    "Business Casual": ["office", "work"],
    "Resort": ["vacation", "travel", "summer"],
}

# Category-specific name parts + plausible materials, keyed loosely by aesthetic
# fit. (name_prefixes, materials)
CATEGORY_BANK = {
    "tops": {
        "nouns": ["Blouse", "Shirt", "Knit Top", "Camisole", "Turtleneck",
                  "Henley", "Tank", "Sweater", "Tee", "Polo", "Cardigan Top",
                  "Wrap Top", "Tunic"],
        "adjs": ["Silk", "Poplin", "Ribbed", "Cashmere", "Linen", "Cotton",
                 "Merino", "Satin", "Boxy", "Cropped", "Oversized", "Draped"],
        "materials": ["silk", "cotton", "linen", "cashmere", "merino", "satin",
                      "viscose", "wool"],
    },
    "bottoms": {
        "nouns": ["Trousers", "Jeans", "Midi Skirt", "Wide-Leg Pants",
                  "Cigarette Pants", "Pleated Skirt", "Shorts", "Culottes",
                  "Slip Skirt", "Tailored Pants", "Cargo Pants", "Maxi Skirt"],
        "adjs": ["Tailored", "High-Rise", "Pleated", "Wide-Leg", "Straight",
                 "Linen", "Wool", "Satin", "Leather", "Cropped", "Relaxed"],
        "materials": ["wool", "denim", "satin", "linen", "cotton", "leather",
                      "viscose"],
    },
    "dresses": {
        "nouns": ["Slip Dress", "Shirt Dress", "Midi Dress", "Wrap Dress",
                  "Column Dress", "Cocktail Dress", "Maxi Dress", "Knit Dress",
                  "Blazer Dress", "Sundress", "Tea Dress"],
        "adjs": ["Bias-Cut", "Poplin", "Floral", "Tailored", "Knit", "Sequined",
                 "Linen", "Satin", "Silk", "Pleated"],
        "materials": ["silk", "cotton", "viscose", "wool", "merino", "sequin",
                      "linen", "satin"],
    },
    "outerwear": {
        "nouns": ["Wool Coat", "Blazer", "Leather Jacket", "Trench Coat",
                  "Cardigan", "Trucker Jacket", "Bomber Jacket", "Overcoat",
                  "Quilted Jacket", "Cape Coat", "Field Jacket"],
        "adjs": ["Double-Breasted", "Tailored", "Cropped", "Oversized", "Boucle",
                 "Denim", "Satin", "Longline", "Belted"],
        "materials": ["wool", "leather", "cotton", "denim", "satin", "cashmere"],
    },
    "shoes": {
        "nouns": ["Leather Pumps", "Sneakers", "Heeled Sandals", "Knee Boots",
                  "Ballet Flats", "Loafers", "Espadrilles", "Slingbacks",
                  "Mule Heels", "Ankle Boots", "Slides", "Derbies"],
        "adjs": ["Pointed", "Minimalist", "Strappy", "Chunky", "Sculptural",
                 "Square-Toe", "Platform", "Kitten-Heel"],
        "materials": ["leather", "suede", "satin", "canvas"],
    },
    "bags": {
        "nouns": ["Top-Handle Bag", "Shoulder Bag", "Tote Bag", "Crossbody Bag",
                  "Hobo Bag", "Evening Clutch", "Bucket Bag", "Mini Bag",
                  "Structured Satchel", "Drawstring Pouch"],
        "adjs": ["Structured", "Quilted", "Woven", "Suede", "Soft", "Boxy",
                 "Chain", "Slouchy"],
        "materials": ["leather", "suede", "satin", "raffia", "canvas"],
    },
    "accessories": {
        "nouns": ["Hoop Earrings", "Silk Scarf", "Leather Belt", "Pearl Necklace",
                  "Sunglasses", "Beanie", "Stacked Rings", "Felt Hat",
                  "Statement Cuff", "Pendant Necklace", "Hair Clip", "Watch"],
        "adjs": ["Gold", "Twill", "Slim", "Drop", "Oversized", "Cashmere",
                 "Wide-Brim", "Sculptural", "Vintage"],
        "materials": ["gold", "silk", "leather", "pearl", "acetate", "wool",
                      "cashmere"],
    },
}

# Aesthetic -> palette bias so colours reinforce the look (engine rewards this).
PALETTE_BIAS = {
    "Old Money": ["camel", "cream", "ivory", "charcoal", "navy", "beige"],
    "Quiet Luxury": ["camel", "cream", "charcoal", "beige", "champagne", "taupe"],
    "Glam": ["champagne", "champagne gold", "black", "gold", "burgundy"],
    "Cool Girl": ["black", "indigo", "charcoal", "light wash"],
    "Clean Girl": ["white", "warm white", "cream", "beige", "black"],
    "Minimalist": ["black", "white", "cream", "charcoal", "beige", "stone"],
    "Streetwear": ["black", "indigo", "light wash", "white", "charcoal"],
    "Romantic": ["dusty rose", "cream", "champagne", "warm white", "ivory", "blush"],
    "Business Casual": ["charcoal", "navy", "beige", "cream", "black", "stone"],
    "Resort": ["cream", "warm white", "beige", "sage", "ivory", "stone"],
}

# Per-aesthetic price band (USD) to keep prices realistic.
PRICE_BANDS = {
    "Old Money": (220, 720), "Quiet Luxury": (240, 780), "Glam": (180, 620),
    "Cool Girl": (95, 480), "Clean Girl": (70, 340), "Minimalist": (80, 360),
    "Streetwear": (60, 420), "Romantic": (90, 380), "Business Casual": (110, 460),
    "Resort": (60, 320),
}

# Target counts per category (sums to 180) — balanced, anchor-heavy where it
# helps outfit generation (tops/bottoms/dresses/shoes).
CATEGORY_TARGETS = {
    "tops": 36, "bottoms": 34, "dresses": 26, "outerwear": 24,
    "shoes": 24, "bags": 18, "accessories": 18,
}

AESTHETICS = list(AESTHETIC_PROFILES.keys())


def pick_color(aesthetic: str) -> str:
    # 75% on-palette, 25% wildcard (engine-known or extra) for natural variety.
    if random.random() < 0.75:
        return random.choice(PALETTE_BIAS[aesthetic])
    return random.choice(ENGINE_COLORS + EXTRA_COLORS)


def make_keywords(aesthetic: str) -> str:
    base = AESTHETIC_PROFILES[aesthetic]
    kws = random.sample(base, k=min(len(base), random.randint(2, 3)))
    if random.random() < 0.8:
        kws.append(random.choice(OCCASION_TAGS[aesthetic]))
    # de-dup, preserve order
    seen, out = set(), []
    for k in kws:
        if k not in seen:
            seen.add(k); out.append(k)
    return ";".join(out)


def make_name(category: str, aesthetic: str) -> str:
    bank = CATEGORY_BANK[category]
    adj = random.choice(bank["adjs"])
    noun = random.choice(bank["nouns"])
    # occasional aesthetic descriptor for flavour
    if random.random() < 0.25:
        flavour = {
            "Old Money": "Heritage", "Quiet Luxury": "Signature", "Glam": "Soirée",
            "Cool Girl": "Off-Duty", "Clean Girl": "Essential", "Minimalist": "Line",
            "Streetwear": "Street", "Romantic": "Rosette", "Business Casual": "Boardroom",
            "Resort": "Riviera",
        }[aesthetic]
        return f"{flavour} {adj} {noun}"
    return f"{adj} {noun}"


def _sample_names() -> set:
    """Names used by the bundled sample catalog — to be avoided entirely."""
    import csv as _csv
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "data", "sample_catalog.csv")
    names = set()
    try:
        with open(path, encoding="utf-8") as fh:
            for row in _csv.DictReader(fh):
                names.add(row["product_name"].strip())
    except FileNotFoundError:
        pass
    return names


def main() -> None:
    rows = []
    pid = 1
    used_names = set(_sample_names())  # seed with sample names so they're skipped

    for category, target in CATEGORY_TARGETS.items():
        bank = CATEGORY_BANK[category]
        made = 0
        # round-robin aesthetics so every look is represented in every category
        aes_cycle = AESTHETICS * (target // len(AESTHETICS) + 1)
        random.shuffle(aes_cycle)
        attempts = 0
        while made < target and attempts < target * 30:
            attempts += 1
            aesthetic = aes_cycle[made]
            name = make_name(category, aesthetic)
            if name in used_names:
                # After enough collisions, append an edition suffix to stay unique.
                if attempts > target * 6:
                    name = f"{name} {random.choice(['No.','Ed.','Mk'])}{random.randint(2,9)}"
                if name in used_names:
                    continue
            used_names.add(name)

            material = random.choice(bank["materials"])
            color = pick_color(aesthetic)
            lo, hi = PRICE_BANDS[aesthetic]
            price = round(random.uniform(lo, hi) / 5) * 5  # nice round-ish prices
            brand = random.choice(BRANDS)
            keywords = make_keywords(aesthetic)

            rows.append([
                f"X{pid:04d}", name, brand, category, color, material,
                keywords, f"{price:.2f}",
                f"https://images.styleos.app/ext/x{pid:04d}.jpg",
            ])
            pid += 1
            made += 1

    header = ["product_id", "product_name", "brand", "category", "color",
              "material", "style_keywords", "price", "image_url"]
    out = "/home/claude/styleos/styleos_external_catalog_200_products.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(f"Wrote {len(rows)} products -> {out}")


if __name__ == "__main__":
    main()
