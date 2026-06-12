import logging
import os

import torch

from config import MODEL_DIR
from models.lstm_model import LSTMRecommender

logger = logging.getLogger(__name__)


class LSTMService:
    def __init__(self):
        self.model: LSTMRecommender | None = None
        self._loaded = False

    def load(self):
        path = os.path.join(MODEL_DIR, "lstm_model.pt")
        if not os.path.exists(path):
            logger.warning(f"LSTM model not found at {path}")
            return
        try:
            self.model = LSTMRecommender()
            self.model.load_state_dict(torch.load(path, map_location="cpu"))
            self.model.eval()
            self._loaded = True
            logger.info("LSTM model loaded")
        except Exception as e:
            logger.error(f"LSTM load failed: {e}")

    def is_loaded(self) -> bool:
        return self._loaded

    def get_recommendations(self, user_id: int, history: list[int], top_k: int = 10) -> list[int]:
        _ = user_id
        if not self._loaded or not history or self.model is None:
            return []
        try:
            seq_len = 10
            seq = history[-seq_len:]
            if len(seq) < seq_len:
                seq = [0] * (seq_len - len(seq)) + seq
            x = torch.tensor([seq], dtype=torch.long)
            with torch.no_grad():
                logits = self.model(x).squeeze(0)
            for pid in history:
                if 1 <= pid <= self.model.num_products:
                    logits[pid - 1] = float("-inf")
            top_idx = logits.topk(top_k).indices + 1
            return top_idx.tolist()
        except Exception as e:
            logger.error(f"LSTM inference error: {e}")
            return []
