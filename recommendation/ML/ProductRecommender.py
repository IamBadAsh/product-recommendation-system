import joblib
import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ProductRecommender:

    def __init__(self, conn_string, view_name, selected_features,user_id):

        # -------------------------
        # PROJECT BASE DIRECTORY
        # -------------------------
        BASE_DIR = Path(__file__).resolve().parent

        # -------------------------
        # MODEL DIRECTORY
        # -------------------------
        self.model_dir = BASE_DIR / str(user_id)

        # Create ML folder if not exists
        self.model_dir.mkdir(parents=True, exist_ok=True)

        self.conn_string = conn_string
        self.view_name = view_name
        self.selected_features = selected_features

        self.df = None
        self.tfidf = None
        self.tfidf_matrix = None
        self.similarity_matrix = None

        self._load_data()
        self._preprocess_data()
        self.train_model()
        self.user_id=user_id

        print(self.recommend(product_index=1))

    # -------------------------
    # LOAD DATA FROM POSTGRES
    # -------------------------
    def _load_data(self):

        print("Loading data from Postgres...")

        engine = create_engine(self.conn_string)

        query = f"SELECT * FROM {self.view_name}"

        self.df = pd.read_sql(query, engine)

        print(f"Loaded {len(self.df)} rows")

    # -------------------------
    # PREPROCESSING
    # -------------------------
    def _preprocess_data(self):

        print("Preprocessing start...")

        available_features = [
            col for col in self.selected_features
            if col in self.df.columns
        ]

        if not available_features:
            raise ValueError(
                "No valid selected features found in dataframe"
            )

        self.df[available_features] = (
            self.df[available_features]
            .fillna("")
            .astype(str)
        )

        self.df["combined_features"] = (
            self.df[available_features]
            .agg(" ".join, axis=1)
            .str.lower()
        )

        print("Selected features:", available_features)

        print(
            self.df[["combined_features"]].head()
        )

    # -------------------------
    # TRAIN MODEL
    # -------------------------
    def train_model(self, max_features=10000):

        print("Training TF-IDF model...")

        self.tfidf = TfidfVectorizer(
            max_features=max_features,
            stop_words="english"
        )

        self.tfidf_matrix = self.tfidf.fit_transform(
            self.df["combined_features"]
        )

        self.similarity_matrix = cosine_similarity(
            self.tfidf_matrix
        )

        print("Training complete.")

        self.save_model()

    # -------------------------
    # RECOMMEND FUNCTION
    # -------------------------
    def recommend(self, product_index, top_n=5):

        if self.similarity_matrix is None:
            raise ValueError("Model not trained yet")

        scores = list(
            enumerate(
                self.similarity_matrix[product_index]
            )
        )

        scores = sorted(
            scores,
            key=lambda x: x[1],
            reverse=True
        )

        top_indices = [
            i for i, _ in scores[1:top_n + 1]
        ]

        return self.df.iloc[top_indices]

    # -------------------------
    # SAVE MODEL
    # -------------------------
    def save_model(self):

        print("Saving model...")

        joblib.dump(
            self.df,
            self.model_dir /"products.pkl"
        )

        joblib.dump(
            self.tfidf,
            self.model_dir /"tfidf.pkl"
        )

        joblib.dump(
            self.tfidf_matrix,
            self.model_dir /"tfidf_matrix.pkl"
        )

        joblib.dump(
            self.similarity_matrix,
            self.model_dir /"similarity.pkl"
        )

        print("Model saved successfully.")

    # -------------------------
    # LOAD SAVED MODEL
    # -------------------------
    def load_model(self):

        print("Loading saved model...")

        self.df = joblib.load(
            self.model_dir/"products.pkl"
        )

        self.tfidf = joblib.load(
            self.model_dir/"tfidf.pkl"
        )

        self.tfidf_matrix = joblib.load(
            self.model_dir/"tfidf_matrix.pkl"
        )

        self.similarity_matrix = joblib.load(
            self.model_dir/"similarity.pkl"
        )

        print("Model loaded successfully.")