"""
Nearby Product Availability Module
──────────────────────────────────
Finds nearby physical warehouses/stores for a product that is not deliverable.
Calculates distance using the Haversine formula and ranks by nearest location.
"""

import math
import pandas as pd

# Hardcoded warehouse coordinates mapping (matching the sample dataset)
WAREHOUSE_COORDS = {
    "Mumbai":     (19.0760, 72.8777),
    "Delhi":      (28.7041, 77.1025),
    "Bengaluru":  (12.9716, 77.5946),
    "Hyderabad":  (17.3850, 78.4867),
    "Chennai":    (13.0827, 80.2707),
    "Pune":       (18.5204, 73.8567),
    "Kolkata":    (22.5726, 88.3639),
    "Jaipur":     (26.9124, 75.7873),
    "Ahmedabad":  (23.0225, 72.5714),
    "Lucknow":    (26.8467, 80.9462),
    "Chandigarh": (30.7333, 76.7794),
    "Kochi":      (9.9312,  76.2673),
    "Indore":     (22.7196, 75.8577),
    "Nagpur":     (21.1458, 79.0882),
    "Coimbatore": (11.0168, 76.9558),
}

def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance in kilometers between two points
    on the earth (specified in decimal degrees).
    """
    R = 6371.0  # Earth radius in kilometers

    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    c = 2 * math.asin(math.sqrt(a))
    distance = R * c

    return distance


class NearbyLocator:
    """
    Service to find and rank nearby physical locations (warehouses)
    where a specific product is available for pickup.
    """

    def __init__(self, inventory_df: pd.DataFrame, warehouse_coords: dict = None):
        """
        Args:
            inventory_df: DataFrame containing 'product_id' and 'warehouse_location'
                          (and optionally stock levels, but here we assume presence 
                          in the dataframe implies it's stocked there).
            warehouse_coords: Dictionary mapping warehouse name to (lat, lon).
        """
        self.inventory_df = inventory_df.copy()
        self.warehouse_coords = warehouse_coords or WAREHOUSE_COORDS

    def get_nearby_locations(self, product_id: int, user_lat: float, user_lon: float, max_radius_km: float = 2000.0) -> list[dict]:
        """
        1. Find all warehouses that stock this product.
        2. Calculate distance using Haversine.
        3. Filter by maximum radius.
        4. Rank locations based on distance.

        Args:
            product_id: The ID of the product.
            user_lat: User's latitude.
            user_lon: User's longitude.
            max_radius_km: Maximum distance to consider (default 2000 km for demo).

        Returns:
            List of dictionaries containing location details and distance,
            sorted from nearest to furthest.
        """
        # 1. Find all warehouses that stock this product
        # In our dataset, we check where the product is listed.
        product_inventory = self.inventory_df[self.inventory_df['product_id'] == product_id]

        if product_inventory.empty:
            return []

        # Get unique locations (in case a product is stocked at multiple warehouses)
        stock_locations = product_inventory['warehouse_location'].unique()

        results = []
        for location in stock_locations:
            if location in self.warehouse_coords:
                wh_lat, wh_lon = self.warehouse_coords[location]

                # 2. Calculate distance
                distance_km = haversine(user_lat, user_lon, wh_lat, wh_lon)

                # Filter by max radius
                if distance_km <= max_radius_km:
                    results.append({
                        "warehouse_location": location,
                        "latitude": wh_lat,
                        "longitude": wh_lon,
                        "distance_km": round(distance_km, 2)
                    })

        # 4. Rank locations based on distance
        results.sort(key=lambda x: x["distance_km"])

        return results

    def display_nearest_available(self, product_id: int, user_lat: float, user_lon: float) -> dict | None:
        """
        3. Show nearest available location (convenience method).
        Returns the single nearest location or None if out of stock/radius.
        """
        locations = self.get_nearby_locations(product_id, user_lat, user_lon)
        if locations:
            return locations[0]
        return None
