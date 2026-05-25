from pydantic import BaseModel


class RecommendRequest(BaseModel):
    product_index: int
    top_n: int = 5
    user_id: int