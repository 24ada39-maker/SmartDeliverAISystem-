"""
Nearby Locator Demo
───────────────────
Demonstrates finding the nearest warehouses for a product using Haversine distance.
"""

import os
import sys
import pandas as pd

# Ensure project root is on path
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, PROJECT_DIR)

from recommendation.nearby_locator import NearbyLocator

def main():
    # Load dataset
    csv_path = os.path.join(PROJECT_DIR, "data", "products_1000.csv")
    if not os.path.exists(csv_path):
        print(f"ERROR: Dataset not found at {csv_path}")
        sys.exit(1)

    df = pd.read_csv(csv_path)

    # To make this demo interesting, let's pretend a specific product is stocked
    # in multiple warehouses. Our dataset currently assigns one warehouse per product.
    # We will temporarily duplicate a product across a few warehouses for demonstration.
    demo_product_id = 9999
    
    mock_stock = pd.DataFrame([
        {"product_id": demo_product_id, "warehouse_location": "Mumbai"},
        {"product_id": demo_product_id, "warehouse_location": "Delhi"},
        {"product_id": demo_product_id, "warehouse_location": "Bengaluru"},
        {"product_id": demo_product_id, "warehouse_location": "Kolkata"}
    ])
    
    inventory_df = pd.concat([df, mock_stock], ignore_index=True)

    locator = NearbyLocator(inventory_df=inventory_df)

    print("=" * 60)
    print(" NEARBY PRODUCT AVAILABILITY DEMO ")
    print("=" * 60)

    # Let's say the user is in Nagpur (Lat: 21.1458, Lon: 79.0882)
    user_lat, user_lon = 21.1458, 79.0882
    print(f"\nUser Location: Nagpur (Lat: {user_lat}, Lon: {user_lon})")
    print(f"Product ID: {demo_product_id} is not deliverable. Finding nearby pickup locations...\n")

    # 1. Find and rank all nearby locations
    locations = locator.get_nearby_locations(product_id=demo_product_id, user_lat=user_lat, user_lon=user_lon)

    print(f"Found {len(locations)} warehouses stocking this product, ranked by distance:\n")
    for i, loc in enumerate(locations, 1):
        print(f"  #{i} {loc['warehouse_location']:12s} | Distance: {loc['distance_km']:7.2f} km | Coords: ({loc['latitude']}, {loc['longitude']})")

    # 3. Show nearest available location
    nearest = locator.display_nearest_available(product_id=demo_product_id, user_lat=user_lat, user_lon=user_lon)
    if nearest:
        print("\n" + "-" * 60)
        print(f"-> NEAREST AVAILABLE LOCATION: {nearest['warehouse_location']} ({nearest['distance_km']} km away)")
        print("-" * 60)

if __name__ == "__main__":
    main()
