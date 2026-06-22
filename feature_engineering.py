"""
Feature Engineering Module
──────────────────────────
Transforms raw features into model-ready representations.

Pipeline:
  1. Encode categoricals  (LabelEncoder for tree-based models)
  2. Engineer new features (distance bins, stock flag, interactions)
  3. Scale numericals      (StandardScaler)
  4. Return transformer objects for reuse at inference time
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler


class FeatureEngineer:
    """
    Stateful transformer that learns encodings from training data
    and applies them consistently to new data.
    """

    def __init__(self):
        self.label_encoders = {}        # col_name -> fitted LabelEncoder
        self.scaler = StandardScaler()
        self.numerical_cols = []
        self.is_fitted = False

    # ── Public API ──────────────────────────────────────────────────────

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fit on training data and return transformed dataframe."""
        df = df.copy()
        df = self._create_new_features(df)
        df = self._encode_categoricals(df, fit=True)
        df = self._drop_raw_columns(df)
        df = self._scale_numericals(df, fit=True)
        self.is_fitted = True
        print(f"[Feature Eng] Transformed shape: {df.shape}")
        print(f"[Feature Eng] Final features: {list(df.columns)}")
        return df

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform new data using already-fitted encoders."""
        if not self.is_fitted:
            raise RuntimeError("FeatureEngineer has not been fitted yet.")
        df = df.copy()
        df = self._create_new_features(df)
        df = self._encode_categoricals(df, fit=False)
        df = self._drop_raw_columns(df)
        df = self._scale_numericals(df, fit=False)
        return df

    # ── Feature Creation ────────────────────────────────────────────────

    def _create_new_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Engineer domain-specific features."""

        # 1. Binary stock flag (has stock or not)
        df["has_stock"] = (df["stock_availability"] > 0).astype(int)

        # 2. Distance bins (near / mid / far / very_far)
        df["distance_bin"] = pd.cut(
            df["distance_km"],
            bins=[0, 100, 300, 600, float("inf")],
            labels=["near", "mid", "far", "very_far"],
            include_lowest=True,
        )

        # 3. Log-transformed distance (reduces skew)
        df["log_distance"] = np.log1p(df["distance_km"])

        # 4. Interaction: stock × inverse distance
        #    High stock + low distance = strong deliverability signal
        df["stock_dist_ratio"] = df["stock_availability"] / (df["distance_km"] + 1)

        # 5. Is tier-1 city flag
        df["is_tier1"] = (df["warehouse_tier"] == 1).astype(int)

        return df

    # ── Encoding ────────────────────────────────────────────────────────

    def _encode_categoricals(self, df: pd.DataFrame, fit: bool) -> pd.DataFrame:
        """Label-encode string columns (optimal for tree-based models)."""
        categorical_cols = ["warehouse_location", "category", "distance_bin", "user_pincode"]

        for col in categorical_cols:
            if col not in df.columns:
                continue

            if fit:
                le = LabelEncoder()
                df[col + "_enc"] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
            else:
                le = self.label_encoders[col]
                # Handle unseen labels gracefully
                known = set(le.classes_)
                df[col + "_enc"] = df[col].astype(str).apply(
                    lambda x: le.transform([x])[0] if x in known else -1
                )

        return df

    # ── Cleanup ─────────────────────────────────────────────────────────

    def _drop_raw_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Drop original string columns and intermediate cols."""
        drop_cols = [
            "user_pincode", "warehouse_location", "category",
            "distance_bin", "product_id",
        ]
        df = df.drop(columns=[c for c in drop_cols if c in df.columns])
        return df

    # ── Scaling ─────────────────────────────────────────────────────────

    def _scale_numericals(self, df: pd.DataFrame, fit: bool) -> pd.DataFrame:
        """Standardise numerical features."""
        self.numerical_cols = [
            "distance_km", "stock_availability", "log_distance",
            "stock_dist_ratio", "warehouse_tier",
        ]
        cols_present = [c for c in self.numerical_cols if c in df.columns]

        if fit:
            df[cols_present] = self.scaler.fit_transform(df[cols_present])
        else:
            df[cols_present] = self.scaler.transform(df[cols_present])

        return df
