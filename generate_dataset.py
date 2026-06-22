"""
Generate a 1000-row product dataset for the Location-Based
Product Recommendation System.
"""

import csv
import random
import os

random.seed(42)  # reproducible output

# ── Category → (brands, product templates, price range) ─────────────────────

CATALOG = {
    "Electronics": {
        "brands": ["Samsung", "Apple", "OnePlus", "Xiaomi", "Sony", "LG",
                    "Boat", "JBL", "Realme", "Google", "Nothing", "Oppo"],
        "products": [
            "Smartphone {v}", "Wireless Earbuds {v}", "Bluetooth Speaker {v}",
            "Smart Watch {v}", "Tablet {v}", "4K LED TV {v}",
            "Power Bank {v}", "DSLR Camera {v}", "Webcam {v}",
            "Portable Monitor {v}", "Wireless Mouse {v}",
            "Mechanical Keyboard {v}", "USB-C Hub {v}", "Action Camera {v}",
            "E-Reader {v}", "Smart Display {v}", "Soundbar {v}",
            "Wireless Charger {v}", "Dash Cam {v}", "VR Headset {v}",
        ],
        "price_range": (499, 149999),
    },
    "Grocery": {
        "brands": ["Tata", "Aashirvaad", "Fortune", "MTR", "Dabur",
                    "Patanjali", "Saffola", "Amul", "Britannia", "Nestle",
                    "Parle", "Haldiram's"],
        "products": [
            "Basmati Rice {w}kg", "Whole Wheat Atta {w}kg",
            "Refined Sunflower Oil {w}L", "Toor Dal {w}kg",
            "Green Tea {w}g Pack", "Honey {w}g Jar",
            "Mixed Dry Fruits {w}g", "Oats {w}g Box",
            "Peanut Butter {w}g", "Dark Chocolate {w}g Bar",
            "Instant Noodles Pack of {w}", "Corn Flakes {w}g",
            "Almond Milk {w}ml", "Ghee {w}g Jar",
            "Masala Combo Pack {w}g", "Pasta {w}g Pack",
            "Olive Oil {w}ml", "Biscuit Variety Pack {w}g",
            "Protein Bar Box of {w}", "Muesli {w}g",
        ],
        "price_range": (35, 2999),
    },
    "Fashion": {
        "brands": ["Levi's", "H&M", "Zara", "Allen Solly", "Peter England",
                    "Biba", "W", "Nike", "Adidas", "Puma", "FabIndia",
                    "Van Heusen"],
        "products": [
            "Men's Slim Fit Shirt", "Women's Kurta Set",
            "Denim Jacket", "Cotton Chinos", "Running Shoes",
            "Formal Trousers", "Printed Saree", "Polo T-Shirt",
            "Leather Belt", "Aviator Sunglasses",
            "Women's Sneakers", "Casual Hoodie",
            "Ethnic Lehenga Set", "Linen Shorts",
            "Woolen Sweater", "Track Pants",
            "Crossbody Bag", "Sports Bra",
            "Formal Blazer", "Silk Scarf",
        ],
        "price_range": (299, 12999),
    },
    "Home Appliances": {
        "brands": ["Dyson", "Philips", "Bajaj", "Havells", "Prestige",
                    "Kent", "Crompton", "Morphy Richards", "iRobot",
                    "Eureka Forbes", "Butterfly", "Pigeon"],
        "products": [
            "Air Purifier {v}", "Mixer Grinder {v}", "Water Purifier {v}",
            "Robot Vacuum {v}", "Induction Cooktop {v}",
            "Electric Kettle {v}", "Ceiling Fan {v}",
            "Steam Iron {v}", "Hand Blender {v}",
            "Air Fryer {v}", "Toaster Oven {v}",
            "Room Heater {v}", "Exhaust Fan {v}",
            "Juicer {v}", "Coffee Maker {v}",
            "Geyser {v}", "Sandwich Maker {v}",
            "Table Fan {v}", "Hair Dryer {v}",
            "Dishwasher {v}",
        ],
        "price_range": (799, 54999),
    },
    "Furniture": {
        "brands": ["IKEA", "Godrej", "Nilkamal", "Urban Ladder",
                    "Wakefit", "Pepperfry", "Durian", "HomeTown",
                    "Sleepwell", "Zuari", "Featherlite", "Wipro Furniture"],
        "products": [
            "Ergonomic Office Chair", "3-Seater Sofa", "Queen Size Bed",
            "Study Desk", "Bookshelf {v}-Tier", "TV Unit {v}",
            "Dining Table Set", "Shoe Rack", "Wardrobe {v}-Door",
            "Coffee Table", "Bean Bag XXL", "Recliner Chair",
            "Bunk Bed", "Dressing Table", "Side Table Set of 2",
            "L-Shaped Sofa", "King Size Mattress",
            "Modular Kitchen Cabinet", "Garden Swing", "Bar Stool Set",
        ],
        "price_range": (1999, 89999),
    },
}

# ── Warehouse locations (Indian cities) ─────────────────────────────────────

WAREHOUSES = [
    "Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai",
    "Pune", "Kolkata", "Jaipur", "Ahmedabad", "Lucknow",
    "Chandigarh", "Kochi", "Indore", "Nagpur", "Coimbatore",
]

# ── Variant suffixes for product name uniqueness ────────────────────────────

VERSIONS  = ["Pro", "Max", "Lite", "Ultra", "Plus", "Neo", "SE",
             "Elite", "Prime", "Turbo", "Mini", "X", "Z", "Air"]
COLORS    = ["Black", "White", "Silver", "Blue", "Red", "Green", "Grey"]
GROCERY_W = [1, 2, 5, 10, 200, 250, 500, 750, 100, 400, 6, 12]


def generate_product_name(template: str, category: str) -> str:
    """Fill template placeholders to create a unique-ish product name."""
    if "{v}" in template:
        return template.replace("{v}", random.choice(VERSIONS))
    if "{w}" in template:
        return template.replace("{w}", str(random.choice(GROCERY_W)))
    # fashion / furniture — append color for variety
    if category in ("Fashion", "Furniture"):
        return f"{template} — {random.choice(COLORS)}"
    return template


def generate_dataset(n: int = 1000):
    categories = list(CATALOG.keys())
    rows = []

    for pid in range(1, n + 1):
        cat   = random.choice(categories)
        info  = CATALOG[cat]
        brand = random.choice(info["brands"])
        tmpl  = random.choice(info["products"])
        name  = generate_product_name(tmpl, cat)
        lo, hi = info["price_range"]
        price  = round(random.uniform(lo, hi), 2)
        rating = round(random.uniform(2.5, 5.0), 1)
        warehouse   = random.choice(WAREHOUSES)
        deliverable = random.choice(["Yes", "No"])

        rows.append({
            "product_id":         pid,
            "product_name":       f"{brand} {name}",
            "category":           cat,
            "brand":              brand,
            "price":              price,
            "rating":             rating,
            "warehouse_location": warehouse,
            "deliverable_status": deliverable,
        })

    return rows


def main():
    rows = generate_dataset(1000)

    out_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(out_dir, "products_1000.csv")

    fieldnames = [
        "product_id", "product_name", "category", "brand",
        "price", "rating", "warehouse_location", "deliverable_status",
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # ── Quick stats ──────────────────────────────────────────────────────
    from collections import Counter
    cat_counts = Counter(r["category"] for r in rows)
    del_counts = Counter(r["deliverable_status"] for r in rows)
    wh_counts  = Counter(r["warehouse_location"] for r in rows)

    print(f"CSV written to: {csv_path}")
    print(f"Total rows:     {len(rows)}\n")

    print("Category Distribution:")
    for cat, cnt in sorted(cat_counts.items()):
        print(f"  {cat:20s} → {cnt}")

    print(f"\nDeliverable:     {del_counts['Yes']}")
    print(f"Not Deliverable: {del_counts['No']}")

    print(f"\nWarehouse Distribution:")
    for wh, cnt in sorted(wh_counts.items()):
        print(f"  {wh:15s} → {cnt}")


if __name__ == "__main__":
    main()
