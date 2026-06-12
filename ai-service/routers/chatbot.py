import logging
import re

import httpx
from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from config import INTERACTION_SERVICE_URL
from data.load_data import get_db_id

logger = logging.getLogger(__name__)
router = APIRouter()

GREETING_PREFIXES = re.compile(
    r'^(xin\s*chào|hello|hi\b|hey\b|chào|alo|good\s*(morning|evening|afternoon)|'
    r'cảm\s*ơn|thank\s*you|thanks|bye|tạm\s*biệt)',
    re.IGNORECASE | re.UNICODE,
)

EXACT_SHORT_PHRASES = re.compile(
    r'^(ok|okay|được|vâng|dạ|ừ|uhm|hm)[\s!.,]*$',
    re.IGNORECASE | re.UNICODE,
)


def is_conversational(query: str) -> bool:
    """Return True if the query is a greeting or social message, not a product request."""
    q = query.strip()
    # Standalone acknowledgment words
    if EXACT_SHORT_PHRASES.match(q):
        return True
    # Greeting prefix with short message (< 30 chars to avoid "chào, tôi muốn mua X")
    if len(q) < 30 and GREETING_PREFIXES.match(q):
        return True
    return False


class ChatRequest(BaseModel):
    query: str
    user_id: int = 0
    session_id: str = "default"
    chat_history: list = Field(default_factory=list)


class ChatResponse(BaseModel):
    response: str
    products: list
    session_id: str


@router.post("/chatbot", response_model=ChatResponse)
async def chatbot(request: Request, body: ChatRequest):
    state = request.app.state
    catalog = state.product_catalog

    # For conversational messages (greetings etc.), skip RAG and return friendly response
    if is_conversational(body.query):
        answer = await state.gemini_service.generate_response(
            user_query=body.query,
            product_context="",
            chat_history=body.chat_history,
        )
        return ChatResponse(response=answer, products=[], session_id=body.session_id)

    product_ids = state.rag_service.semantic_search(body.query, top_k=5)
    context = state.rag_service.build_context(product_ids, catalog)
    answer = await state.gemini_service.generate_response(
        user_query=body.query,
        product_context=context,
        chat_history=body.chat_history,
    )

    if body.user_id:
        try:
            async with httpx.AsyncClient(timeout=2) as client:
                await client.post(
                    f"{INTERACTION_SERVICE_URL}/interactions/",
                    json={
                        "user_id": body.user_id,
                        "product_id": None,
                        "action": "search",
                        "session_id": body.session_id,
                        "query": body.query,
                        "metadata": {"source": "chatbot"},
                    },
                )
        except Exception as e:
            logger.warning(f"Interaction log failed: {e}")

    products = []
    for pid in product_ids:
        info = catalog.get(pid, {})
        if info:
            db_id = get_db_id(pid)
            products.append(
                {
                    "id": db_id,
                    "name": info.get("name", ""),
                    "price": info.get("price", ""),
                    "image_url": info.get("image_url", f"https://picsum.photos/seed/{db_id}/400/400"),
                    "category": info.get("category", ""),
                }
            )

    return ChatResponse(response=answer, products=products, session_id=body.session_id)
