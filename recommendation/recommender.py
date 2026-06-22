"""
Product Recommendation Service
──────────────────────────────
Orchestrates the full recommendation flow:

  User selects product + enters pincode
        │
        ▼
  Check deliverability
        │
   ┌────┴─────┐
   │ YES      │ NO
   │          ▼
   │   Find similar products (cosine similarity)
   │          │
   │          ▼
   │   Filter: only deliverable to user's location
   │          │
   │          ▼
   │   Sort by: similarity → rating → price
   │          │
   │          ▼
   │   Return top-N recommendations
   └──────────┘
"""

import pandas as pd
from recommendation.similarity_engine import SimilarityEngine


class ProductRecommender:
    """
    Content-based recommendation system for products.

    When a product is NOT deliverable to a user's location:
      1. Finds similar products via cosine similarity
      2. Filters to only those deliverable at the user's location
      3. Ranks by weighted score (similarity + rating + price)
    """

    # Ranking weights for the composite score
    W_SIMILARITY = 0.50
    W_RATING     = 0.30
    W_PRICE      = 0.20   # lower price → higher score

    def __init__(self, products_df: pd.DataFrame, delivery_df: pd.DataFrame):
        """
        Args:
            products_df: Full product catalog with columns:
                product_id, product_name, category, brand, price, rating,
                warehouse_location, deliverable_status

            delivery_df: Same dataframe (or separate) — used for deliverability
                lookups. Must have: product_id, warehouse_location, deliverable_status
        """
        self.products_df  = products_df.copy()
        self.delivery_df  = delivery_df.copy()
        self.engine       = SimilarityEngine()

        # Build similarity index
        self.engine.fit(self.products_df)

        # Precompute deliverability lookup:
        #   {warehouse_location: set(deliverable_product_ids)}
        self._deliverable_map = self._build_deliverability_map()

        # Price range for normalization
        self._price_min = self.products_df["price"].min()
        self._price_max = self.products_df["price"].max()

    # ── Public API ──────────────────────────────────────────────────────

    def check_deliverability(self, product_id: int, user_location: str) -> bool:
        """Check if a specific product is deliverable to a user's location."""
        deliverable_ids = self._deliverable_map.get(user_location, set())
        return product_id in deliverable_ids

    def get_recommendations(
        self,
        product_id: int,
        user_location: str,
        top_n: int = 10,
        similarity_threshold: float = 0.01,
    ) -> dict:
        """
        Main recommendation method.

        Args:
            product_id:           The product the user wants
            user_location:        The user's warehouse/city location
            top_n:                Max recommendations to return
            similarity_threshold: Minimum similarity score to consider

        Returns:
            dict with keys:
              - "query_product"    : dict of the original product details
              - "is_deliverable"   : bool
              - "recommendations"  : list of recommended product dicts
              - "total_similar"    : int (before filtering)
              - "total_deliverable": int (after filtering)
        """
        # ── Get query product info ──────────────────────────────────────
        query_product = self._get_product(product_id)
        if query_product is None:
            return {"error": f"Product ID {product_id} not found."}

        is_deliverable = self.check_deliverability(product_id, user_location)

        # ── If deliverable, return early ────────────────────────────────
        if is_deliverable:
            return {
                "query_product":     query_product,
                "is_deliverable":    True,
                "recommendations":   [],
                "total_similar":     0,
                "total_deliverable": 0,
                "message": "Product is deliverable to your location!",
            }

        # ── Find similar products ───────────────────────────────────────
        similar = self.engine.get_similar(product_id, top_n=50)

        # ── Filter by deliverability to user's location ─────────────────
        deliverable_ids = self._deliverable_map.get(user_location, set())

        candidates = []
        for item in similar:
            sid   = item["product_id"]
            score = item["similarity_score"]

            if score < similarity_threshold:
                continue

            if sid not in deliverable_ids:
                continue

            product_info = self._get_product(sid)
            if product_info is None:
                continue

            product_info["similarity_score"] = score
            candidates.append(product_info)

        total_similar    = len(similar)
        total_deliverable = len(candidates)

        # ── Rank by composite score ─────────────────────────────────────
        ranked = self._rank_recommendations(candidates)

        # ── Return top N ────────────────────────────────────────────────
        return {
            "query_product":     query_product,
            "is_deliverable":    False,
            "recommendations":   ranked[:top_n],
            "total_similar":     total_similar,
            "total_deliverable": total_deliverable,
            "message": (
                f"Product not deliverable to '{user_location}'. "
                f"Found {total_deliverable} similar deliverable alternatives."
            ),
        }

    # ── Ranking ─────────────────────────────────────────────────────────

    def _rank_recommendations(self, candidates: list[dict]) -> list[dict]:
        """
        Compute a composite ranking score and sort.

        Score = W_SIMILARITY * normalized_similarity
              + W_RATING     * normalized_rating
              + W_PRICE      * (1 - normalized_price)   ← lower price = higher score

        All components normalized to [0, 1].
        """
        if not candidates:
            return []

        for item in candidates:
            # Similarity is already 0–1
            sim_norm = item.get("similarity_score", 0)

            # Rating normalized to 0–1 (rating is 0–5)
            rating_norm = item.get("rating", 0) / 5.0

            # Price: invert so lower price = higher score
            price = item.get("price", 0)
            if self._price_max > self._price_min:
                price_norm = (price - self._price_min) / (self._price_max - self._price_min)
            else:
                price_norm = 0.5
            price_score = 1.0 - price_norm  # lower price → higher score

            # Composite score
            composite = (
                self.W_SIMILARITY * sim_norm +
                self.W_RATING     * rating_norm +
                self.W_PRICE      * price_score
            )

            item["composite_score"] = round(composite, 4)
            item["score_breakdown"] = {
                "similarity": round(sim_norm, 4),
                "rating":     round(rating_norm, 4),
                "price":      round(price_score, 4),
            }

        # Sort: composite desc → rating desc → price asc
        candidates.sort(
            key=lambda x: (-x["composite_score"], -x.get("rating", 0), x.get("price", 0))
        )

        # Add rank
        for rank, item in enumerate(candidates, 1):
            item["rank"] = rank

        return candidates

    # ── Helpers ──────────────────────────────────────────────────────────

    def _get_product(self, product_id: int) -> dict | None:
        """Fetch product details as a dict."""
        row = self.products_df[self.products_df["product_id"] == product_id]
        if row.empty:
            return None
        return row.iloc[0].to_dict()

    def _build_deliverability_map(self) -> dict[str, set[int]]:
        """
        Build lookup: warehouse_location → set of deliverable product_ids.
        Only includes products with deliverable_status == 'Yes'.
        """
        deliverable = self.delivery_df[
            self.delivery_df["deliverable_status"].str.strip().str.lower() == "yes"
        ]
        mapping = {}
        for _, row in deliverable.iterrows():
            loc = row["warehouse_location"]
            pid = row["product_id"]
            if loc not in mapping:
                mapping[loc] = set()
            mapping[loc].add(pid)

        print(f"[Recommender] Deliverability map built: {len(mapping)} locations")
        total_pairs = sum(len(v) for v in mapping.values())
        print(f"[Recommender] Total deliverable product-location pairs: {total_pairs}")

        return mapping
