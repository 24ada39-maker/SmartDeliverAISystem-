"""
Generate synthetic training data for the deliverability prediction model.

Creates realistic samples where deliverability depends on:
  - Distance    : longer distance  → less likely deliverable
  - Stock       : zero stock       → never deliverable
  - Warehouse   : tier-1 cities    → better coverage radius
  - Category    : heavy categories → shorter delivery radius
"""

import csv
import random
import os
import math

random.seed(42)

# ── Reference Data ──────────────────────────────────────────────────────────

WAREHOUSE_CITIES = {
    # city: (lat, lng, tier)
    "Mumbai":     (19.0760, 72.8777, 1),
    "Delhi":      (28.7041, 77.1025, 1),
    "Bengaluru":  (12.9716, 77.5946, 1),
    "Hyderabad":  (17.3850, 78.4867, 1),
    "Chennai":    (13.0827, 80.2707, 1),
    "Pune":       (18.5204, 73.8567, 2),
    "Kolkata":    (22.5726, 88.3639, 1),
    "Jaipur":     (26.9124, 75.7873, 2),
    "Ahmedabad":  (23.0225, 72.5714, 2),
    "Lucknow":    (26.8467, 80.9462, 2),
    "Chandigarh": (30.7333, 76.7794, 2),
    "Kochi":      (9.9312,  76.2673, 2),
    "Indore":     (22.7196, 75.8577, 3),
    "Nagpur":     (21.1458, 79.0882, 3),
    "Coimbatore": (11.0168, 76.9558, 3),
}

CATEGORIES = ["Electronics", "Grocery", "Fashion", "Home Appliances", "Furniture"]

# Max delivery radius (km) by warehouse tier
TIER_RADIUS = {1: 800, 2: 500, 3: 300}

# Category weight factor — heavier items have shorter effective radius
CATEGORY_WEIGHT = {
    "Electronics":      1.0,
    "Grocery":          0.7,   # perishable, shorter range
    "Fashion":          1.1,   # lightweight, ships far
    "Home Appliances":  0.6,   # heavy, shorter range
    "Furniture":        0.4,   # very heavy, shortest range
}

# Pincode pools (representative pincodes across India)
SAMPLE_PINCODES = [
    "110001", "110075", "400001", "400053", "560001", "560034",
    "500001", "500081", "600001", "600017", "411001", "411038",
    "700001", "700091", "302001", "302021", "380001", "380006",
    "226001", "226010", "160001", "682011", "452001", "440001",
    "641001", "201301", "208001", "530001", "361001", "360001",
    "342001", "313001", "324001", "474001", "462001", "800001",
    "831001", "781001", "795001", "737101", "793001", "796001",
]


def haversine(lat1, lon1, lat2, lon2):
    """Distance in km between two lat/lng points."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) *
         math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def random_coords_near_pincode():
    """Generate a random Indian lat/lng (rough bounding box)."""
    lat = random.uniform(8.0, 35.0)
    lng = random.uniform(68.0, 97.0)
    return lat, lng


def determine_deliverability(distance, stock, tier, category):
    """
    Rule-based label with controlled noise for realism.

    Core logic:
      effective_radius = TIER_RADIUS[tier] * CATEGORY_WEIGHT[category]
      deliverable IF distance < effective_radius AND stock > 0

    Noise: ~5% label flip to simulate real-world exceptions.
    """
    if stock <= 0:
        return 0  # no stock → never deliverable

    effective_radius = TIER_RADIUS[tier] * CATEGORY_WEIGHT[category]
    base_deliverable = 1 if distance < effective_radius else 0

    # Add 5% noise
    if random.random() < 0.05:
        return 1 - base_deliverable

    return base_deliverable


def generate(n=5000):
    rows = []
    warehouse_list = list(WAREHOUSE_CITIES.keys())

    for i in range(1, n + 1):
        user_pincode = random.choice(SAMPLE_PINCODES)
        product_id   = random.randint(1, 1000)
        warehouse    = random.choice(warehouse_list)
        category     = random.choice(CATEGORIES)

        wh_lat, wh_lng, tier = WAREHOUSE_CITIES[warehouse]

        # Simulate user location (random point in India)
        u_lat, u_lng = random_coords_near_pincode()
        distance = round(haversine(u_lat, u_lng, wh_lat, wh_lng), 2)

        # Stock: 70% chance of having stock, quantity 0–500
        if random.random() < 0.70:
            stock = random.randint(1, 500)
        else:
            stock = 0

        deliverable = determine_deliverability(distance, stock, tier, category)

        rows.append({
            "user_pincode":       user_pincode,
            "product_id":         product_id,
            "warehouse_location": warehouse,
            "category":           category,
            "warehouse_tier":     tier,
            "distance_km":        distance,
            "stock_availability": stock,
            "deliverable":        deliverable,
        })

    return rows


def main():
    rows = generate(5000)

    out_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(out_dir, "..", "data", "training_data.csv")
    csv_path = os.path.normpath(csv_path)
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)

    fieldnames = [
        "user_pincode", "product_id", "warehouse_location", "category",
        "warehouse_tier", "distance_km", "stock_availability", "deliverable",
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # Stats
    total = len(rows)
    pos = sum(1 for r in rows if r["deliverable"] == 1)
    neg = total - pos

    print(f"Training data written to: {csv_path}")
    print(f"Total samples : {total}")
    print(f"Deliverable   : {pos} ({100*pos/total:.1f}%)")
    print(f"Not Deliverable: {neg} ({100*neg/total:.1f}%)")


if __name__ == "__main__":
    main()
