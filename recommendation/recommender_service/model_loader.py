import joblib
import os


class LoadedProductRecommender:
    def __init__(self, model_dir: str):
        self.model_dir = model_dir

        self.df = None
        self.tfidf = None
        self.tfidf_matrix = None
        self.similarity_matrix = None
        self.load_model()

    def load_model(self):
        print("Loading model artifacts...")

        self.df = joblib.load(os.path.join(self.model_dir, "products.pkl"))
        self.tfidf = joblib.load(os.path.join(self.model_dir, "tfidf.pkl"))
        self.tfidf_matrix = joblib.load(os.path.join(self.model_dir, "tfidf_matrix.pkl"))
        self.similarity_matrix = joblib.load(os.path.join(self.model_dir, "similarity.pkl"))

        print(f"Model loaded. Rows: {len(self.df)}")