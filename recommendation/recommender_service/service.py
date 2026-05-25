import pandas as pd
import numpy as np


class RecommendationService:
    def __init__(self, model):
        self.model = model

    def recommend(self, product_index: int, top_n: int = 5):

        if self.model.similarity_matrix is None:
            raise ValueError("Model not loaded")

        if product_index >= len(self.model.df):
            raise ValueError("Invalid product_index")

        scores = list(enumerate(self.model.similarity_matrix[product_index]))
        scores = sorted(scores, key=lambda x: x[1], reverse=True)

        top_indices = [i for i, _ in scores[1:top_n + 1]]

        result_df = self.model.df.iloc[top_indices].copy()

        # 🔥 FIX: replace NaN / inf values
        result_df = result_df.replace([np.nan, np.inf, -np.inf], None)

        return result_df.to_dict(orient="records")