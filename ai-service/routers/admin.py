import asyncio
import logging
import os
import sys

from fastapi import APIRouter, Request

from config import DATASET_DIR

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/admin/seed-graph")
async def seed_graph(request: Request):
    state = request.app.state
    behavior_csv = os.path.join(DATASET_DIR, "user_behavior.csv")
    catalog_csv = os.path.join(DATASET_DIR, "product_catalog.csv")
    similarity_csv = os.path.join(DATASET_DIR, "product_similarity.csv")

    for file_path in [behavior_csv, catalog_csv, similarity_csv]:
        if not os.path.exists(file_path):
            return {"status": "error", "message": f"File not found: {file_path}"}

    loop = asyncio.get_event_loop()
    await loop.run_in_executor(
        None,
        state.graph_service.seed_from_csv,
        behavior_csv,
        catalog_csv,
        similarity_csv,
    )
    return {"status": "ok", "message": "Neo4j graph seeded"}


@router.post("/admin/train-lstm")
async def train_lstm(request: Request):
    script = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "training",
        "train_lstm.py",
    )
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        script,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    stdout, _ = await proc.communicate()
    success = proc.returncode == 0
    if success:
        request.app.state.lstm_service.load()
    return {
        "status": "ok" if success else "error",
        "output": stdout.decode()[-2000:],
    }


@router.post("/admin/train-gnn")
async def train_gnn(request: Request):
    script = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "training",
        "train_gnn.py",
    )
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        script,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    stdout, _ = await proc.communicate()
    success = proc.returncode == 0
    if success:
        request.app.state.gnn_service.load()
    return {
        "status": "ok" if success else "error",
        "output": stdout.decode()[-2000:],
    }


@router.post("/admin/build-index")
async def build_index(request: Request):
    script = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "training",
        "build_faiss_index.py",
    )
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        script,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    stdout, _ = await proc.communicate()
    success = proc.returncode == 0
    if success:
        request.app.state.rag_service.load()
    return {
        "status": "ok" if success else "error",
        "output": stdout.decode()[-2000:],
    }


@router.post("/admin/sync-interactions")
async def sync_interactions(request: Request):
    import httpx

    from config import INTERACTION_SERVICE_URL

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(f"{INTERACTION_SERVICE_URL}/interactions/?limit=10000")
            if response.status_code == 200:
                payload = response.json()
                items = payload.get("results", payload if isinstance(payload, list) else [])
                state = request.app.state
                for item in items:
                    state.graph_service.log_interaction(
                        item["user_id"],
                        item.get("product_id"),
                        item["action"],
                        item.get("query"),
                    )
                return {"status": "ok", "synced": len(items)}
    except Exception as e:
        logger.error(f"Sync error: {e}")
    return {"status": "error", "message": "Failed to sync interactions"}


@router.get("/admin/model-status")
async def model_status(request: Request):
    state = request.app.state
    return {
        "lstm": "loaded" if state.lstm_service.is_loaded() else "not_loaded",
        "gnn": "loaded" if state.gnn_service.is_loaded() else "not_loaded",
        "faiss": "loaded" if state.rag_service.is_loaded() else "not_loaded",
        "neo4j": "connected" if state.graph_service.is_connected() else "disconnected",
    }
