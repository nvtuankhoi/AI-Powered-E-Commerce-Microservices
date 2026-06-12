import logging
from typing import Optional

import httpx
from fastapi import APIRouter, Query, Request
from pydantic import BaseModel

from config import INTERACTION_SERVICE_URL
from data.load_data import get_db_id, load_user_history

logger = logging.getLogger(__name__)
router = APIRouter()


class RecommendResponse(BaseModel):
    user_id: int
    recommendations: list[dict]
    sources: dict


@router.get("/recommend", response_model=RecommendResponse)
async def recommend(
    request: Request,
    user_id: int = Query(..., description="User ID"),
    top_k: int = Query(10, description="Number of recommendations"),
    query: Optional[str] = Query(None, description="Optional text query for semantic boost"),
):
    state = request.app.state
    catalog = state.product_catalog
    history = load_user_history(user_id)

    result = await state.hybrid_service.recommend(
        user_id=user_id,
        history=history,
        query=query,
        top_k=top_k,
    )

    enriched = []
    for item in result["recommendations"]:
        pid = item["product_id"]
        info = catalog.get(pid, {})
        enriched.append(
            {
                "product_id": pid,
                "id": get_db_id(pid),
                "score": item["score"],
                "name": info.get("name", ""),
                "price": info.get("price", ""),
                "category": info.get("category", ""),
                "image_url": info.get("image_url", f"https://picsum.photos/seed/{get_db_id(pid)}/400/400"),
            }
        )

    return RecommendResponse(
        user_id=user_id,
        recommendations=enriched,
        sources=result["sources"],
    )


@router.get("/recommend/trending")
async def trending(request: Request):
    """Top 20 most interacted products from interaction-service."""
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(f"{INTERACTION_SERVICE_URL}/interactions/top-products/")
            if response.status_code == 200:
                data = response.json()
                catalog = request.app.state.product_catalog
                result = []
                for item in data:
                    pid = item.get("product_id")
                    info = catalog.get(pid, {})
                    # Skip products not in catalog (e.g. stale IDs from old DB seed)
                    if not info or not info.get("name"):
                        continue
                    result.append(
                        {
                            "product_id": pid,
                            "id": get_db_id(pid),
                            "interaction_count": item.get("total", 0),
                            "name": info.get("name", ""),
                            "price": info.get("price", ""),
                            "category": info.get("category", ""),
                            "image_url": info.get(
                                "image_url",
                                f"https://picsum.photos/seed/{get_db_id(pid)}/400/400",
                            ),
                        }
                    )
                    if len(result) >= 20:
                        break
                return result
    except Exception as e:
        logger.error(f"Trending fetch error: {e}")
    return []


@router.get("/recommend/similar/{product_id}")
async def similar(request: Request, product_id: int, top_k: int = Query(10)):
    """Semantic + graph similar products."""
    state = request.app.state
    catalog = state.product_catalog

    # Tìm kiếm ngữ nghĩa qua FAISS
    rag_ids = state.rag_service.semantic_search(
        catalog.get(product_id, {}).get("name", str(product_id)),
        top_k,
    )

    # Dùng public method thay vì gọi trực tiếp _run() (private method)
    graph_ids = state.graph_service.get_similar_products(product_id, top_k)

    merged = list(dict.fromkeys(rag_ids + graph_ids))[:top_k]
    result = []
    for pid in merged:
        if pid == product_id:
            continue
        info = catalog.get(pid, {})
        result.append(
            {
                "product_id": pid,
                "id": get_db_id(pid),
                "name": info.get("name", ""),
                "price": info.get("price", ""),
                "image_url": info.get("image_url", f"https://picsum.photos/seed/{get_db_id(pid)}/400/400"),
            }
        )
    return result
