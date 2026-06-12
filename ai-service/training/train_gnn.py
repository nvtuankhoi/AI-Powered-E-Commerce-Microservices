"""Train GNN (LightGCN) recommender with BPR loss."""
import csv
import logging
import os
import random
import sys
from collections import defaultdict

import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATASET_DIR, MODEL_DIR
from models.gnn_model import GNNRecommender

logging.basicConfig(
    level=logging.INFO,
    format="[train-gnn] %(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

EPOCHS = 50
BATCH = 256
LR = 0.01
NUM_USERS = 200
NUM_PROD = 500


class BPRDataset(Dataset):
    def __init__(self, interactions: list[tuple[int, int]], num_products: int):
        self.data = interactions
        self.num_products = num_products
        self.user_items: dict[int, set] = defaultdict(set)
        for user_id, product_id in interactions:
            self.user_items[user_id].add(product_id)

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        user_id, pos = self.data[idx]
        neg = random.randint(1, self.num_products)
        while neg in self.user_items[user_id]:
            neg = random.randint(1, self.num_products)
        return (
            torch.tensor(user_id, dtype=torch.long),
            torch.tensor(pos, dtype=torch.long),
            torch.tensor(neg, dtype=torch.long),
        )


def load_interactions():
    path = os.path.join(DATASET_DIR, "user_behavior.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found: {path}")

    relevant = {"purchase", "add_to_cart"}
    pairs = []
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["action"] in relevant and row.get("product_id"):
                user_id = int(row["user_id"])
                product_id = int(row["product_id"])
                if 1 <= user_id <= NUM_USERS and 1 <= product_id <= NUM_PROD:
                    pairs.append((user_id, product_id))
    return list(set(pairs))


def bpr_loss(pos_score, neg_score):
    return -F.logsigmoid(pos_score - neg_score).mean()


def train():
    os.makedirs(MODEL_DIR, exist_ok=True)
    logger.info("Loading interactions...")
    interactions = load_interactions()
    if len(interactions) < 2:
        logger.warning("Not enough interactions to train GNN model")
        return
    logger.info(f"Total interactions: {len(interactions)}")

    split = max(int(0.8 * len(interactions)), 1)
    if split >= len(interactions):
        split = len(interactions) - 1

    train_ds = BPRDataset(interactions[:split], NUM_PROD)
    _ = BPRDataset(interactions[split:], NUM_PROD)
    train_dl = DataLoader(train_ds, batch_size=BATCH, shuffle=True)

    model = GNNRecommender(num_users=NUM_USERS, num_products=NUM_PROD)
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)
    best_path = os.path.join(MODEL_DIR, "gnn_model.pt")
    best_loss = float("inf")

    for epoch in range(1, EPOCHS + 1):
        model.train()
        total_loss = 0.0
        for user_ids, pos_ids, neg_ids in train_dl:
            optimizer.zero_grad()
            pos_score, neg_score = model(user_ids, pos_ids, neg_ids)
            loss = bpr_loss(pos_score, neg_score)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        avg = total_loss / max(len(train_dl), 1)
        logger.info(f"Epoch {epoch:02d}/{EPOCHS}  loss={avg:.4f}")
        if avg < best_loss:
            best_loss = avg
            torch.save(model.state_dict(), best_path)

    logger.info(f"GNN training complete. Best loss: {best_loss:.4f}")


if __name__ == "__main__":
    train()
