"""
Recommendation System — Demo & Verification Script
───────────────────────────────────────────────────
Runs end-to-end tests against the 1000-product dataset
to demonstrate and verify the recommendation pipeline.
"""

import os
import sys
import pandas as pd

# Ensure project root is on path
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, PROJECT_DIR)

from recommendation.recommender import ProductRecommender


def print_banner(text: str, char: str = "="):
    width = 70
    print(f"\n{char * width}")
    print(f"  {text}")
    print(f"{char * width}")


def print_product(product: dict, prefix: str = ""):
    """Pretty-print a single product."""
    print(f"{prefix}ID: {product['product_id']}  |  {product['product_name']}")
    print(f"{prefix}Category: {product['category']}  |  Brand: {product['brand']}")
    print(f"{prefix}Price: Rs.{product['price']:,.2f}  |  Rating: {product['rating']}/5.0")
    print(f"{prefix}Warehouse: {product.get('warehouse_location', 'N/A')}  "
          f"|  Deliverable: {product.get('deliverable_status', 'N/A')}")


def print_recommendation(rec: dict, prefix: str = "  "):
    """Pretty-print a single recommendation with scores."""
    print(f"{prefix}#{rec['rank']}  {rec['product_name']}")
    print(f"{prefix}     Category: {rec['category']}  |  Brand: {rec['brand']}")
    print(f"{prefix}     Price: Rs.{rec['price']:,.2f}  |  Rating: {rec['rating']}/5.0")
    print(f"{prefix}     Warehouse: {rec['warehouse_location']}")
    breakdown = rec.get("score_breakdown", {})
    print(f"{prefix}     Scores -> Similarity: {breakdown.get('similarity', 0):.4f}  "
          f"| Rating: {breakdown.get('rating', 0):.4f}  "
          f"| Price: {breakdown.get('price', 0):.4f}  "
          f"| COMPOSITE: {rec.get('composite_score', 0):.4f}")
    print()


def run_scenario(recommender, product_id, user_location, scenario_name):
    """Run a single recommendation scenario."""
    print_banner(f"SCENARIO: {scenario_name}", "-")

    result = recommender.get_recommendations(
        product_id=product_id,
        user_location=user_location,
        top_n=5,
    )

    if "error" in result:
        print(f"  ERROR: {result['error']}")
        return

    print(f"\n  User Location: {user_location}")
    print(f"  Message: {result['message']}")
    print()

    print("  QUERY PRODUCT:")
    print_product(result["query_product"], prefix="    ")
    print()

    if result["is_deliverable"]:
        print("  >> Product IS deliverable. No alternatives needed.")
        return

    print(f"  SIMILAR FOUND     : {result['total_similar']}")
    print(f"  DELIVERABLE FOUND : {result['total_deliverable']}")
    print()

    if not result["recommendations"]:
        print("  >> No deliverable alternatives found at this location.")
        return

    print(f"  TOP {len(result['recommendations'])} RECOMMENDATIONS:")
    print(f"  {'-' * 60}")
    for rec in result["recommendations"]:
        print_recommendation(rec)


def main():
    # ── Load dataset ────────────────────────────────────────────────────
    csv_path = os.path.join(PROJECT_DIR, "data", "products_1000.csv")
    if not os.path.exists(csv_path):
        print(f"ERROR: Dataset not found at {csv_path}")
        print("Run the data generator first: python data/generate_dataset.py")
        sys.exit(1)

    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} products from {csv_path}")

    # ── Initialize recommender ──────────────────────────────────────────
    print_banner("INITIALIZING RECOMMENDATION ENGINE")
    recommender = ProductRecommender(products_df=df, delivery_df=df)

    # ── Find test products ──────────────────────────────────────────────
    # We need: one non-deliverable product and one deliverable product
    non_del = df[df["deliverable_status"] == "No"].iloc[0]
    yes_del = df[df["deliverable_status"] == "Yes"].iloc[0]

    # ── Scenario 1: Product NOT deliverable ─────────────────────────────
    run_scenario(
        recommender,
        product_id=int(non_del["product_id"]),
        user_location=non_del["warehouse_location"],
        scenario_name="Non-Deliverable Product -> Find Alternatives",
    )

    # ── Scenario 2: Product IS deliverable ──────────────────────────────
    run_scenario(
        recommender,
        product_id=int(yes_del["product_id"]),
        user_location=yes_del["warehouse_location"],
        scenario_name="Deliverable Product -> No Alternatives Needed",
    )

    # ── Scenario 3: Electronics in Delhi (high-demand category) ─────────
    electronics_no = df[
        (df["category"] == "Electronics") &
        (df["deliverable_status"] == "No")
    ]
    if not electronics_no.empty:
        prod = electronics_no.iloc[0]
        run_scenario(
            recommender,
            product_id=int(prod["product_id"]),
            user_location="Delhi",
            scenario_name="Electronics Not Deliverable in Delhi",
        )

    # ── Scenario 4: Furniture in Mumbai (heavy items) ───────────────────
    furniture_no = df[
        (df["category"] == "Furniture") &
        (df["deliverable_status"] == "No")
    ]
    if not furniture_no.empty:
        prod = furniture_no.iloc[0]
        run_scenario(
            recommender,
            product_id=int(prod["product_id"]),
            user_location="Mumbai",
            scenario_name="Furniture Not Deliverable in Mumbai",
        )

    # ── Summary Stats ───────────────────────────────────────────────────
    print_banner("RECOMMENDATION SYSTEM STATS")
    categories = df["category"].unique()
    for cat in sorted(categories):
        cat_df = df[df["category"] == cat]
        total = len(cat_df)
        deliverable = len(cat_df[cat_df["deliverable_status"] == "Yes"])
        print(f"  {cat:20s} -> {total:4d} products, {deliverable:4d} deliverable "
              f"({100*deliverable/total:.0f}%)")

    print(f"\n  Total products   : {len(df)}")
    print(f"  Total locations  : {df['warehouse_location'].nunique()}")
    print(f"  Deliverable      : {len(df[df['deliverable_status'] == 'Yes'])}")
    print(f"  Not Deliverable  : {len(df[df['deliverable_status'] == 'No'])}")


if __name__ == "__main__":
    main()
