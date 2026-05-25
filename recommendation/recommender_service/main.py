from fastapi import FastAPI, HTTPException

from recommender_service.model_loader import LoadedProductRecommender
from recommender_service.schemas import RecommendRequest
from recommender_service.service import RecommendationService
from pathlib import Path

app = FastAPI(title="Product Recommendation Service")




@app.get("/")
def home():
    return {"status": "running", "message": "Recommendation API is live"}


@app.post("/recommend")
def recommend(req: RecommendRequest):
    try:
        # 🔥 CHANGE THIS PATH
        # -------------------------
        # PROJECT BASE DIRECTORY
        # -------------------------
        BASE_DIR = Path(__file__).resolve().parent

        # -------------------------
        # MODEL DIRECTORY
        # -------------------------
        model_dir = BASE_DIR.parent / "ML" / str(req.user_id)
        # Create ML folder if not exists
        model_dir.mkdir(parents=True, exist_ok=True)
        # Load model ONCE at startup
        model = LoadedProductRecommender(str(model_dir))
        service = RecommendationService(model)
        data = service.recommend(req.product_index, req.top_n)

        return {
            "status": "success",
            "product_index": req.product_index,
            "recommendations": data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))