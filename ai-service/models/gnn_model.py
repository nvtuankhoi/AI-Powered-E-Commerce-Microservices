import torch
import torch.nn as nn


class GNNRecommender(nn.Module):
    """
    LightGCN-style collaborative filtering via dot-product scoring.
    Trained with BPR (Bayesian Personalized Ranking) loss.
    """

    def __init__(
        self,
        num_users: int = 200,
        num_products: int = 500,
        embed_dim: int = 64,
        num_layers: int = 3,
    ):
        super().__init__()
        self.num_users = num_users
        self.num_products = num_products
        self.embed_dim = embed_dim
        self.num_layers = num_layers
        self.user_embedding = nn.Embedding(num_users + 1, embed_dim)
        self.product_embedding = nn.Embedding(num_products + 1, embed_dim)
        nn.init.xavier_uniform_(self.user_embedding.weight)
        nn.init.xavier_uniform_(self.product_embedding.weight)

    def forward(
        self,
        user_ids: torch.Tensor,
        pos_item_ids: torch.Tensor,
        neg_item_ids: torch.Tensor | None = None,
    ):
        u_emb = self.user_embedding(user_ids)
        p_emb = self.product_embedding(pos_item_ids)
        pos_score = (u_emb * p_emb).sum(dim=1)
        if neg_item_ids is not None:
            n_emb = self.product_embedding(neg_item_ids)
            neg_score = (u_emb * n_emb).sum(dim=1)
            return pos_score, neg_score
        return pos_score

    def recommend(
        self,
        user_id: int,
        top_k: int = 10,
        exclude_ids: list[int] | None = None,
    ) -> list[int]:
        device = next(self.parameters()).device
        uid = torch.tensor([user_id], device=device)
        u_emb = self.user_embedding(uid)
        all_p = self.product_embedding.weight[1:]
        scores = (u_emb @ all_p.T).squeeze(0)
        if exclude_ids:
            for pid in exclude_ids:
                if 1 <= pid <= self.num_products:
                    scores[pid - 1] = float("-inf")
        top_idx = scores.topk(top_k).indices + 1
        return top_idx.tolist()
