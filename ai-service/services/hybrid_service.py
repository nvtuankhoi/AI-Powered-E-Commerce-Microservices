import logging

from services.gnn_service import GNNService
from services.graph_service import GraphService
from services.lstm_service import LSTMService
from services.rag_service import RAGService

logger = logging.getLogger(__name__)


class HybridRecommendationService:
    """
    Merges 3 recommendation sources:
      LSTM (sequential)  weight=0.40
      GNN  (graph-based) weight=0.35
      Neo4j Cypher       weight=0.25
      RAG  (if query)    extra boost=0.30
    """

    def __init__(
        self,
        lstm_service: LSTMService,
        gnn_service: GNNService,
        graph_service: GraphService,
        rag_service: RAGService,
    ):
        self.lstm = lstm_service
        self.gnn = gnn_service
        self.graph = graph_service
        self.rag = rag_service

    async def recommend(
        self,
        user_id: int,
        history: list[int],
        query: str | None = None,
        top_k: int = 10,
    ) -> dict:
        scores: dict[int, float] = {}

        lstm_recs = self.lstm.get_recommendations(user_id, history, top_k * 2)
        gnn_recs = self.gnn.get_recommendations(user_id, top_k * 2)
        graph_recs = self.graph.get_graph_recommendations(user_id, top_k * 2)

        def _add(recs: list[int], weight: float):
            n = max(len(recs), 1)
            for rank, pid in enumerate(recs):
                scores[pid] = scores.get(pid, 0.0) + weight * (1.0 - rank / n)

        _add(lstm_recs, 0.40)
        _add(gnn_recs, 0.35)
        _add(graph_recs, 0.25)

        if query and self.rag.is_loaded():
            rag_recs = self.rag.semantic_search(query, top_k)
            _add(rag_recs, 0.30)

        # Chuẩn hoá scores về [0, 1] để tránh RAG boost làm lệch thang điểm.
        # Khi RAG được dùng, tổng weight tối đa có thể vượt 1.0, nên cần normalize.
        if scores:
            max_score = max(scores.values())
            if max_score > 0:
                scores = {pid: s / max_score for pid, s in scores.items()}

        sorted_pids = sorted(scores.items(), key=lambda item: -item[1])[:top_k]
        return {
            "recommendations": [
                {"product_id": pid, "score": round(score, 4)}
                for pid, score in sorted_pids
            ],
            "sources": {
                "lstm": lstm_recs[:top_k],
                "gnn": gnn_recs[:top_k],
                "graph": graph_recs[:top_k],
            },
        }
