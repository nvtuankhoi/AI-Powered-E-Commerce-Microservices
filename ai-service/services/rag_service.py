import json
import logging
import os

import numpy as np

from config import MODEL_DIR

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(self):
        self.index = None
        self.product_ids: list[int] = []
        self.model = None
        self._loaded = False

    def load(self):
        try:
            import faiss
            from sentence_transformers import SentenceTransformer

            index_path = os.path.join(MODEL_DIR, "faiss.index")
            ids_path = os.path.join(MODEL_DIR, "faiss_product_ids.json")
            if not os.path.exists(index_path) or not os.path.exists(ids_path):
                logger.warning("FAISS index not found; RAG disabled")
                return
            self.index = faiss.read_index(index_path)
            with open(ids_path, encoding="utf-8-sig") as f:
                self.product_ids = json.load(f)
            self.model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
            self._loaded = True
            logger.info(f"FAISS index loaded: {self.index.ntotal} vectors")
        except Exception as e:
            logger.error(f"RAG load failed: {e}")

    def is_loaded(self) -> bool:
        return self._loaded

    def semantic_search(self, query: str, top_k: int = 5) -> list[int]:
        if not self._loaded:
            return []
        try:
            emb = self.model.encode([query], normalize_embeddings=True)
            distances, indices = self.index.search(emb.astype(np.float32), top_k)
            _ = distances
            return [
                self.product_ids[int(index)]
                for index in indices[0]
                if 0 <= int(index) < len(self.product_ids)
            ]
        except Exception as e:
            logger.error(f"Semantic search error: {e}")
            return []

    def build_context(self, product_ids: list[int], product_catalog: dict[int, dict]) -> str:
        lines = []
        for pid in product_ids:
            product = product_catalog.get(pid)
            if product:
                price = int(float(str(product.get("price", 0)).replace(",", "") or 0))
                lines.append(
                    f"- {product.get('name', '')} ({product.get('category', '')}): "
                    f"{price:,}đ — {product.get('description', '')}"
                )
        return "\n".join(lines) if lines else "Không có sản phẩm phù hợp."
