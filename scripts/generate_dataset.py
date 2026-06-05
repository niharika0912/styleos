"""
Generates a realistic StyleOS sample catalog (60 products) across every garment
category. Run with `python scripts/generate_dataset.py`. Output is written to
`data/sample_catalog.csv`.
"""
from __future__ import annotations

import csv
import os

ROWS = [
    # product_id, name, brand, category, color, material, style_keywords, price, image_url
    ("P001", "Silk Charmeuse Blouse", "Maison Reverie", "tops", "ivory", "silk", "old money;quiet luxury;elegant", 320.00, "https://images.styleos.app/p001.jpg"),
    ("P002", "Oversized Poplin Shirt", "Atelier Nord", "tops", "white", "cotton", "clean girl;minimalist;crisp", 145.00, "https://images.styleos.app/p002.jpg"),
    ("P003", "Ribbed Knit Tank", "Lune Studio", "tops", "black", "merino", "cool girl;minimalist;layering", 88.00, "https://images.styleos.app/p003.jpg"),
    ("P004", "Cashmere Crewneck", "Maison Reverie", "tops", "camel", "cashmere", "quiet luxury;old money;cozy", 410.00, "https://images.styleos.app/p004.jpg"),
    ("P005", "Bustier Corset Top", "Velvet Hour", "tops", "champagne", "satin", "sexy elegant;glam;evening", 210.00, "https://images.styleos.app/p005.jpg"),
    ("P006", "Boxy Cropped Tee", "Atelier Nord", "tops", "warm white", "cotton", "weekend casual;street style;basic", 65.00, "https://images.styleos.app/p006.jpg"),
    ("P007", "Lace Trim Camisole", "Velvet Hour", "tops", "dusty rose", "silk", "romantic;sexy elegant;feminine", 130.00, "https://images.styleos.app/p007.jpg"),
    ("P008", "Pinstripe Vest", "Atelier Nord", "tops", "charcoal", "wool", "old money;quiet luxury;tailored", 195.00, "https://images.styleos.app/p008.jpg"),

    ("P009", "Tailored Wool Trousers", "Maison Reverie", "bottoms", "charcoal", "wool", "old money;tailored;office", 285.00, "https://images.styleos.app/p009.jpg"),
    ("P010", "High-Rise Straight Jeans", "Lune Studio", "bottoms", "indigo", "denim", "cool girl;weekend casual;everyday", 165.00, "https://images.styleos.app/p010.jpg"),
    ("P011", "Pleated Midi Skirt", "Maison Reverie", "bottoms", "champagne", "satin", "romantic;quiet luxury;feminine", 240.00, "https://images.styleos.app/p011.jpg"),
    ("P012", "Wide-Leg Linen Pants", "Solene", "bottoms", "cream", "linen", "clean girl;vacation;relaxed", 178.00, "https://images.styleos.app/p012.jpg"),
    ("P013", "Leather Mini Skirt", "Velvet Hour", "bottoms", "black", "leather", "sexy elegant;street style;edgy", 295.00, "https://images.styleos.app/p013.jpg"),
    ("P014", "Tailored Bermuda Shorts", "Atelier Nord", "bottoms", "beige", "cotton", "clean girl;minimalist;smart casual", 120.00, "https://images.styleos.app/p014.jpg"),
    ("P015", "Faded Boyfriend Jeans", "Lune Studio", "bottoms", "light wash", "denim", "weekend casual;street style;relaxed", 150.00, "https://images.styleos.app/p015.jpg"),
    ("P016", "Satin Slip Skirt", "Velvet Hour", "bottoms", "dusty rose", "satin", "romantic;glam;evening", 185.00, "https://images.styleos.app/p016.jpg"),

    ("P017", "Bias-Cut Silk Slip Dress", "Velvet Hour", "dresses", "champagne", "silk", "sexy elegant;glam;evening", 380.00, "https://images.styleos.app/p017.jpg"),
    ("P018", "Poplin Shirt Dress", "Atelier Nord", "dresses", "white", "cotton", "clean girl;minimalist;office", 220.00, "https://images.styleos.app/p018.jpg"),
    ("P019", "Floral Midi Dress", "Solene", "dresses", "dusty rose", "viscose", "romantic;brunch;feminine", 195.00, "https://images.styleos.app/p019.jpg"),
    ("P020", "Tailored Blazer Dress", "Maison Reverie", "dresses", "charcoal", "wool", "quiet luxury;office;tailored", 420.00, "https://images.styleos.app/p020.jpg"),
    ("P021", "Knit Column Dress", "Lune Studio", "dresses", "cream", "merino", "clean girl;minimalist;refined", 265.00, "https://images.styleos.app/p021.jpg"),
    ("P022", "Sequined Cocktail Dress", "Velvet Hour", "dresses", "champagne", "sequin", "glam;party;evening", 460.00, "https://images.styleos.app/p022.jpg"),
    ("P023", "Linen Wrap Dress", "Solene", "dresses", "warm white", "linen", "vacation;clean girl;relaxed", 210.00, "https://images.styleos.app/p023.jpg"),

    ("P024", "Double-Breasted Wool Coat", "Maison Reverie", "outerwear", "camel", "wool", "old money;quiet luxury;timeless", 690.00, "https://images.styleos.app/p024.jpg"),
    ("P025", "Tailored Blazer", "Atelier Nord", "outerwear", "charcoal", "wool", "old money;office;tailored", 340.00, "https://images.styleos.app/p025.jpg"),
    ("P026", "Cropped Leather Jacket", "Velvet Hour", "outerwear", "black", "leather", "cool girl;street style;edgy", 520.00, "https://images.styleos.app/p026.jpg"),
    ("P027", "Oversized Trench Coat", "Maison Reverie", "outerwear", "beige", "cotton", "quiet luxury;classic;travel", 580.00, "https://images.styleos.app/p027.jpg"),
    ("P028", "Boucle Knit Cardigan", "Lune Studio", "outerwear", "cream", "wool", "clean girl;romantic;cozy", 230.00, "https://images.styleos.app/p028.jpg"),
    ("P029", "Denim Trucker Jacket", "Lune Studio", "outerwear", "indigo", "denim", "weekend casual;street style;everyday", 185.00, "https://images.styleos.app/p029.jpg"),
    ("P030", "Satin Bomber Jacket", "Velvet Hour", "outerwear", "champagne", "satin", "glam;street style;evening", 295.00, "https://images.styleos.app/p030.jpg"),

    ("P031", "Pointed Leather Pumps", "Solene", "shoes", "black", "leather", "sexy elegant;office;evening", 290.00, "https://images.styleos.app/p031.jpg"),
    ("P032", "Minimalist White Sneakers", "Atelier Nord", "shoes", "white", "leather", "clean girl;weekend casual;everyday", 180.00, "https://images.styleos.app/p032.jpg"),
    ("P033", "Strappy Heeled Sandals", "Velvet Hour", "shoes", "champagne", "leather", "glam;party;evening", 250.00, "https://images.styleos.app/p033.jpg"),
    ("P034", "Knee-High Leather Boots", "Maison Reverie", "shoes", "camel", "leather", "old money;quiet luxury;autumn", 480.00, "https://images.styleos.app/p034.jpg"),
    ("P035", "Ballet Flats", "Solene", "shoes", "dusty rose", "leather", "romantic;clean girl;everyday", 195.00, "https://images.styleos.app/p035.jpg"),
    ("P036", "Chunky Loafers", "Lune Studio", "shoes", "black", "leather", "cool girl;street style;office", 220.00, "https://images.styleos.app/p036.jpg"),
    ("P037", "Espadrille Wedges", "Solene", "shoes", "cream", "canvas", "vacation;brunch;summer", 160.00, "https://images.styleos.app/p037.jpg"),
    ("P038", "Slingback Kitten Heels", "Maison Reverie", "shoes", "beige", "leather", "quiet luxury;office;refined", 310.00, "https://images.styleos.app/p038.jpg"),

    ("P039", "Structured Top-Handle Bag", "Maison Reverie", "bags", "camel", "leather", "old money;quiet luxury;timeless", 890.00, "https://images.styleos.app/p039.jpg"),
    ("P040", "Quilted Chain Shoulder Bag", "Velvet Hour", "bags", "black", "leather", "glam;evening;classic", 720.00, "https://images.styleos.app/p040.jpg"),
    ("P041", "Woven Tote Bag", "Solene", "bags", "cream", "raffia", "vacation;clean girl;summer", 240.00, "https://images.styleos.app/p041.jpg"),
    ("P042", "Mini Crossbody Bag", "Lune Studio", "bags", "dusty rose", "leather", "cool girl;everyday;casual", 320.00, "https://images.styleos.app/p042.jpg"),
    ("P043", "Suede Hobo Bag", "Atelier Nord", "bags", "beige", "suede", "weekend casual;minimalist;relaxed", 380.00, "https://images.styleos.app/p043.jpg"),
    ("P044", "Satin Evening Clutch", "Velvet Hour", "bags", "champagne", "satin", "glam;party;evening", 260.00, "https://images.styleos.app/p044.jpg"),

    ("P045", "Gold Hoop Earrings", "Lune Studio", "accessories", "champagne gold", "gold", "glam;everyday;classic", 145.00, "https://images.styleos.app/p045.jpg"),
    ("P046", "Silk Twill Scarf", "Maison Reverie", "accessories", "ivory", "silk", "old money;quiet luxury;timeless", 190.00, "https://images.styleos.app/p046.jpg"),
    ("P047", "Leather Belt", "Atelier Nord", "accessories", "camel", "leather", "minimalist;tailored;everyday", 120.00, "https://images.styleos.app/p047.jpg"),
    ("P048", "Pearl Drop Necklace", "Velvet Hour", "accessories", "warm white", "pearl", "romantic;quiet luxury;feminine", 230.00, "https://images.styleos.app/p048.jpg"),
    ("P049", "Oversized Sunglasses", "Solene", "accessories", "charcoal", "acetate", "cool girl;vacation;glam", 175.00, "https://images.styleos.app/p049.jpg"),
    ("P050", "Cashmere Beanie", "Lune Studio", "accessories", "cream", "cashmere", "weekend casual;cozy;minimalist", 95.00, "https://images.styleos.app/p050.jpg"),
    ("P051", "Stacked Gold Rings", "Velvet Hour", "accessories", "champagne gold", "gold", "cool girl;glam;everyday", 160.00, "https://images.styleos.app/p051.jpg"),
    ("P052", "Wide-Brim Felt Hat", "Maison Reverie", "accessories", "camel", "wool", "old money;travel;autumn", 210.00, "https://images.styleos.app/p052.jpg"),

    ("P053", "Merino Turtleneck", "Maison Reverie", "tops", "charcoal", "merino", "quiet luxury;minimalist;layering", 175.00, "https://images.styleos.app/p053.jpg"),
    ("P054", "Wrap Front Blouse", "Solene", "tops", "dusty rose", "viscose", "romantic;brunch;feminine", 135.00, "https://images.styleos.app/p054.jpg"),
    ("P055", "Tailored Cigarette Pants", "Atelier Nord", "bottoms", "black", "wool", "old money;office;tailored", 230.00, "https://images.styleos.app/p055.jpg"),
    ("P056", "Pleated Wide Trousers", "Maison Reverie", "bottoms", "cream", "wool", "quiet luxury;office;refined", 290.00, "https://images.styleos.app/p056.jpg"),
    ("P057", "Slip Midi Dress", "Lune Studio", "dresses", "charcoal", "satin", "cool girl;evening;minimalist", 245.00, "https://images.styleos.app/p057.jpg"),
    ("P058", "Quilted Liner Jacket", "Atelier Nord", "outerwear", "beige", "cotton", "weekend casual;travel;cozy", 215.00, "https://images.styleos.app/p058.jpg"),
    ("P059", "Mule Heels", "Velvet Hour", "shoes", "champagne", "satin", "sexy elegant;evening;refined", 270.00, "https://images.styleos.app/p059.jpg"),
    ("P060", "Structured Shoulder Bag", "Solene", "bags", "dusty rose", "leather", "romantic;office;everyday", 410.00, "https://images.styleos.app/p060.jpg"),
]

HEADER = [
    "product_id", "product_name", "brand", "category", "color",
    "material", "style_keywords", "price", "image_url",
]


def main() -> None:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, "data", "sample_catalog.csv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(HEADER)
        writer.writerows(ROWS)
    print(f"Wrote {len(ROWS)} products -> {out}")


if __name__ == "__main__":
    main()
