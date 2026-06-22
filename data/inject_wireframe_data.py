import pandas as pd
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "products_1000.csv")

def inject_data():
    df = pd.read_csv(CSV_PATH)
    
    # Specific items for the wireframe
    wireframe_items = [
        {
            "product_id": 1001,
            "product_name": "Samsung Washing Machine 8kg",
            "category": "Home Appliances",
            "brand": "Samsung",
            "price": 38999.00,
            "rating": 4.5,
            "warehouse_location": "Coimbatore",
            "deliverable_status": "No"
        },
        {
            "product_id": 1002,
            "product_name": "Samsung Washing Machine 7.5kg",
            "category": "Home Appliances",
            "brand": "Samsung",
            "price": 34999.00,
            "rating": 4.5,
            "warehouse_location": "Chennai",
            "deliverable_status": "Yes"
        },
        {
            "product_id": 1003,
            "product_name": "LG Washing Machine 8kg",
            "category": "Home Appliances",
            "brand": "LG",
            "price": 36499.00,
            "rating": 4.6,
            "warehouse_location": "Bengaluru",
            "deliverable_status": "Yes"
        },
        {
            "product_id": 1004,
            "product_name": "IFB Front Load 8kg",
            "category": "Home Appliances",
            "brand": "IFB",
            "price": 37999.00,
            "rating": 4.7,
            "warehouse_location": "Chennai",
            "deliverable_status": "Yes"
        },
        # Add duplicates of the original product in other warehouses to show nearby list
        {
            "product_id": 1001,
            "product_name": "Samsung Washing Machine 8kg",
            "category": "Home Appliances",
            "brand": "Samsung",
            "price": 38999.00,
            "rating": 4.5,
            "warehouse_location": "Bengaluru",
            "deliverable_status": "No"
        },
        {
            "product_id": 1001,
            "product_name": "Samsung Washing Machine 8kg",
            "category": "Home Appliances",
            "brand": "Samsung",
            "price": 38999.00,
            "rating": 4.5,
            "warehouse_location": "Chennai",
            "deliverable_status": "No"
        }
    ]
    
    wf_df = pd.DataFrame(wireframe_items)
    
    # Remove any existing rows with these IDs just in case
    df = df[~df['product_id'].isin([1001, 1002, 1003, 1004])]
    
    # Append new data
    final_df = pd.concat([df, wf_df], ignore_index=True)
    final_df.to_csv(CSV_PATH, index=False)
    print(f"Injected {len(wireframe_items)} wireframe specific rows into {CSV_PATH}")

if __name__ == "__main__":
    inject_data()
