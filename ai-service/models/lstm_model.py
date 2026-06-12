import torch
import torch.nn as nn


class LSTMRecommender(nn.Module):
    """
    Sequence-based recommendation using LSTM with attention.
    Input:  (batch, seq_len) — product_id sequences (0 = padding)
    Output: (batch, num_products) — logits for next product prediction
    """

    def __init__(
        self,
        num_products: int = 500,
        embed_dim: int = 64,
        hidden_dim: int = 128,
        num_layers: int = 2,
        output_dim: int = 500,
        dropout: float = 0.3,
    ):
        super().__init__()
        self.num_products = num_products
        self.embedding = nn.Embedding(num_products + 1, embed_dim, padding_idx=0)
        self.lstm = nn.LSTM(
            embed_dim,
            hidden_dim,
            num_layers,
            batch_first=True,
            dropout=dropout,
        )
        self.attention = nn.Linear(hidden_dim, 1)
        self.fc1 = nn.Linear(hidden_dim, hidden_dim // 2)
        self.fc2 = nn.Linear(hidden_dim // 2, output_dim)
        self.dropout = nn.Dropout(dropout)
        self.relu = nn.ReLU()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        emb = self.embedding(x)
        out, _ = self.lstm(emb)
        attn_w = torch.softmax(self.attention(out), dim=1)
        context = (attn_w * out).sum(dim=1)
        out = self.relu(self.fc1(self.dropout(context)))
        return self.fc2(out)
