import logging
import os

import torch

from config import MODEL_DIR
from models.gnn_model import GNNRecommender

logger = logging.getLogger(__name__)


class GNNService:
    def __init__(self):
        self.model: GNNRecommender | None = None
        self._loaded = False

    def load(self):
        path = os.path.join(MODEL_DIR, "gnn_model.pt")
        if not os.path.exists(path):
            logger.warning(f"GNN model not found at {path}")
            return
        try:
            self.model = GNNRecommender()
            self.model.load_state_dict(torch.load(path, map_location="cpu"))
            self.model.eval()
            self._loaded = True
            logger.info("GNN model loaded")
        except Exception as e:
            logger.error(f"GNN load failed: {e}")

    def is_loaded(self) -> bool:
        return self._loaded

    def get_recommendations(
        self,
        user_id: int,
        top_k: int = 10,
        exclude_ids: list[int] | None = None,
    ) -> list[int]:
        if not self._loaded or self.model is None:
            return []
        try:
            return self.model.recommend(user_id, top_k=top_k, exclude_ids=exclude_ids)
        except Exception as e:
            logger.error(f"GNN inference error: {e}")
            return []
