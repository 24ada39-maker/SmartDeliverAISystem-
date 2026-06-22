"""
Content-Based Similarity Engine
────────────────────────────────
Builds product feature vectors and computes pairwise cosine similarity.

Feature composition:
  ┌─────────────────────────────────────────────────────────┐
  │  TF-IDF(product_name)  │  OneHot(category, brand)  │  │
  │          60%            │          25%              │  │
  │                         │                           │  │
  │  Normalized(price, rating)                          │  │
  │          15%                                        │  │
  └─────────────────────────────────────────────────────────┘
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder
from sklearn.metrics.pairwise import cosine_similarity
from scipy.sparse import hstack, csr_matrix


class SimilarityEngine:
    """
    Computes and caches pairwise cosine similarity between all products
    using a weighted combination of text, categorical, and numerical features.
    """

    # Feature group weights (must sum to 1.0)
    W_TEXT = 0.60        # product name text similarity
    W_CATEGORICAL = 0.25 # category + brand match
    W_NUMERICAL = 0.15   # price + rating proximity

    def __init__(self):
        self.tfidf        = TfidfVectorizer(stop_words="english", max_features=500)
        self.ohe          = OneHotEncoder(sparse_output=True, handle_unknown="ignore")
        self.scaler        = MinMaxScaler()
        self.similarity_matrix = None
        self.product_ids   = None
        self.is_fitted     = False

    # ── Public API ──────────────────────────────────────────────────────

    def fit(self, df: pd.DataFrame):
        """
        Build feature vectors from the product catalog and compute
        the full cosine similarity matrix.

        Args:
            df: DataFrame with columns:
                product_id, product_name, category, brand, price, rating
        """
        self.product_ids = df["product_id"].values.tolist()
        self._id_to_idx  = {pid: idx for idx, pid in enumerate(self.product_ids)}

        # ── 1. Text features (TF-IDF on product_name) ──────────────────
        text_features = self.tfidf.fit_transform(df["product_name"].fillna(""))

        # ── 2. Categorical features (OneHot on category + brand) ────────
        cat_features = self.ohe.fit_transform(df[["category", "brand"]])

        # ── 3. Numerical features (scaled price + rating) ───────────────
        num_data = df[["price", "rating"]].values.astype(float)
        num_scaled = self.scaler.fit_transform(num_data)
        num_features = csr_matrix(num_scaled)

        # ── 4. Weighted combination ─────────────────────────────────────
        combined = hstack([
            text_features * self.W_TEXT,
            cat_features  * self.W_CATEGORICAL,
            num_features  * self.W_NUMERICAL,
        ])

        # ── 5. Cosine similarity matrix ─────────────────────────────────
        self.similarity_matrix = cosine_similarity(combined)
        self.is_fitted = True

        n = len(self.product_ids)
        print(f"[SimilarityEngine] Fitted on {n} products")
        print(f"[SimilarityEngine] Feature vector size: {combined.shape[1]}")
        print(f"[SimilarityEngine] Similarity matrix: {n} x {n}")

    def get_similar(self, product_id: int, top_n: int = 20) -> list[dict]:
        """
        Return the top-N most similar products for a given product_id.

        Returns:
            List of dicts: [{"product_id": int, "similarity_score": float}, ...]
            Sorted by similarity descending. Excludes the query product itself.
        """
        if not self.is_fitted:
            raise RuntimeError("SimilarityEngine not fitted. Call fit() first.")

        if product_id not in self._id_to_idx:
            raise ValueError(f"Product ID {product_id} not found in catalog.")

        idx = self._id_to_idx[product_id]
        scores = self.similarity_matrix[idx]

        # Get indices sorted by similarity (descending), skip self (index 0)
        similar_indices = np.argsort(scores)[::-1][1: top_n + 1]

        results = []
        for sim_idx in similar_indices:
            results.append({
                "product_id":       self.product_ids[sim_idx],
                "similarity_score": round(float(scores[sim_idx]), 4),
            })

        return results

    def get_similarity_score(self, product_id_a: int, product_id_b: int) -> float:
        """Get the similarity score between two specific products."""
        if not self.is_fitted:
            raise RuntimeError("SimilarityEngine not fitted.")

        idx_a = self._id_to_idx[product_id_a]
        idx_b = self._id_to_idx[product_id_b]
        return float(self.similarity_matrix[idx_a][idx_b])
