import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from data.load_data import build_catalog_to_db_id_mapping, load_product_catalog
from routers import admin, chatbot, recommendation
from services.gemini_service import GeminiService
from services.gnn_service import GNNService
from services.graph_service import GraphService
from services.hybrid_service import HybridRecommendationService
from services.lstm_service import LSTMService
from services.rag_service import RAGService

logging.basicConfig(
    level=logging.INFO,
    format="[ai-service] %(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting ai-service...")

    app.state.graph_service = GraphService()
    app.state.rag_service = RAGService()
    app.state.gemini_service = GeminiService()
    app.state.lstm_service = LSTMService()
    app.state.gnn_service = GNNService()

    app.state.graph_service.connect()
    app.state.rag_service.load()
    app.state.gemini_service.load()
    app.state.lstm_service.load()
    app.state.gnn_service.load()

    app.state.hybrid_service = HybridRecommendationService(
        lstm_service=app.state.lstm_service,
        gnn_service=app.state.gnn_service,
        graph_service=app.state.graph_service,
        rag_service=app.state.rag_service,
    )

    app.state.product_catalog = load_product_catalog()
    await build_catalog_to_db_id_mapping()

    logger.info("ai-service ready")
    yield

    app.state.graph_service.close()
    logger.info("ai-service shut down")


app = FastAPI(
    title="AI Recommendation & Chatbot Service",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recommendation.router)
app.include_router(chatbot.router)
app.include_router(admin.router)


@app.get("/health")
async def health(request: Request):
    state = request.app.state
    return {
        "status": "ok",
        "models": {
            "lstm": state.lstm_service.is_loaded(),
            "gnn": state.gnn_service.is_loaded(),
            "faiss": state.rag_service.is_loaded(),
            "neo4j": state.graph_service.is_connected(),
        },
    }
