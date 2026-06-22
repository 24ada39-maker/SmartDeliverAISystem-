"""
Data Preprocessing Module
─────────────────────────
Handles loading, cleaning, and splitting raw training data.
"""

import pandas as pd
from sklearn.model_selection import train_test_split


def load_data(csv_path: str) -> pd.DataFrame:
    """Load the raw training CSV and perform basic validation."""
    df = pd.read_csv(csv_path)

    expected_cols = {
        "user_pincode", "product_id", "warehouse_location", "category",
        "warehouse_tier", "distance_km", "stock_availability", "deliverable",
    }
    missing = expected_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in dataset: {missing}")

    print(f"[Preprocessing] Loaded {len(df)} rows, {len(df.columns)} columns")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and validate the raw dataframe.
      - Drop duplicates
      - Handle missing values
      - Enforce correct dtypes
      - Remove invalid rows (negative distance, stock, etc.)
    """
    initial_count = len(df)

    # 1. Drop exact duplicates
    df = df.drop_duplicates()

    # 2. Drop rows with any null
    df = df.dropna()

    # 3. Enforce types
    df["user_pincode"]       = df["user_pincode"].astype(str).str.strip()
    df["warehouse_location"] = df["warehouse_location"].astype(str).str.strip()
    df["category"]           = df["category"].astype(str).str.strip()
    df["product_id"]         = df["product_id"].astype(int)
    df["warehouse_tier"]     = df["warehouse_tier"].astype(int)
    df["distance_km"]        = df["distance_km"].astype(float)
    df["stock_availability"] = df["stock_availability"].astype(int)
    df["deliverable"]        = df["deliverable"].astype(int)

    # 4. Remove invalid rows
    df = df[df["distance_km"] >= 0]
    df = df[df["stock_availability"] >= 0]
    df = df[df["deliverable"].isin([0, 1])]

    cleaned_count = len(df)
    dropped = initial_count - cleaned_count
    print(f"[Preprocessing] Cleaned: {dropped} rows dropped, {cleaned_count} remaining")

    return df.reset_index(drop=True)


def split_data(df: pd.DataFrame, target_col: str = "deliverable",
               test_size: float = 0.2, random_state: int = 42):
    """
    Split into train and test sets with stratification.

    Returns:
        X_train, X_test, y_train, y_test
    """
    X = df.drop(columns=[target_col])
    y = df[target_col]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )

    print(f"[Preprocessing] Train set: {len(X_train)} | Test set: {len(X_test)}")
    print(f"[Preprocessing] Train class balance: {y_train.value_counts().to_dict()}")
    print(f"[Preprocessing] Test  class balance: {y_test.value_counts().to_dict()}")

    return X_train, X_test, y_train, y_test
