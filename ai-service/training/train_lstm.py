"""Train LSTM recommender on user_behavior.csv."""
import csv
import logging
import os
import sys
from collections import defaultdict

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATASET_DIR, MODEL_DIR
from models.lstm_model import LSTMRecommender

logging.basicConfig(
    level=logging.INFO,
    format="[train-lstm] %(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

SEQ_LEN = 10
BATCH = 64
EPOCHS = 30
LR = 0.001
PATIENCE = 5
NUM_PROD = 500


class SeqDataset(Dataset):
    def __init__(self, sequences):
        self.data = sequences

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        x, y = self.data[idx]
        return torch.tensor(x, dtype=torch.long), torch.tensor(y, dtype=torch.long)


def load_sequences():
    path = os.path.join(DATASET_DIR, "user_behavior.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found: {path}")

    user_events: dict[int, list] = defaultdict(list)
    relevant = {"view", "click", "add_to_cart", "purchase"}
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["action"] in relevant and row.get("product_id"):
                uid = int(row["user_id"])
                pid = int(row["product_id"])
                ts = row["timestamp"]
                user_events[uid].append((ts, pid))

    sequences = []
    for events in user_events.values():
        events.sort()
        pids = [event[1] for event in events]
        for i in range(1, len(pids)):
            end = i + 1
            start = max(0, end - SEQ_LEN - 1)
            window = pids[start:end]
            if len(window) < 2:
                continue
            inp = window[:-1]
            if len(inp) < SEQ_LEN:
                inp = [0] * (SEQ_LEN - len(inp)) + inp
            target = window[-1]
            if 1 <= target <= NUM_PROD:
                sequences.append((inp, target - 1))

    return sequences


def train():
    os.makedirs(MODEL_DIR, exist_ok=True)
    logger.info("Loading sequences...")
    seqs = load_sequences()
    if len(seqs) < 2:
        logger.warning("Not enough sequences to train LSTM model")
        return
    logger.info(f"Total sequences: {len(seqs)}")

    split = max(int(0.8 * len(seqs)), 1)
    if split >= len(seqs):
        split = len(seqs) - 1

    train_ds = SeqDataset(seqs[:split])
    val_ds = SeqDataset(seqs[split:])
    train_dl = DataLoader(train_ds, batch_size=BATCH, shuffle=True)
    val_dl = DataLoader(val_ds, batch_size=BATCH)

    model = LSTMRecommender(num_products=NUM_PROD, output_dim=NUM_PROD)
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)
    criterion = nn.CrossEntropyLoss()

    best_val = float("inf")
    patience = 0
    best_path = os.path.join(MODEL_DIR, "lstm_model.pt")

    for epoch in range(1, EPOCHS + 1):
        model.train()
        train_loss = 0.0
        for x, y in train_dl:
            optimizer.zero_grad()
            logits = model(x)
            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()
            train_loss += loss.item()

        model.eval()
        val_loss = 0.0
        correct10 = 0
        total = 0
        with torch.no_grad():
            for x, y in val_dl:
                logits = model(x)
                val_loss += criterion(logits, y).item()
                top10 = logits.topk(10).indices
                correct10 += (top10 == y.unsqueeze(1)).any(dim=1).sum().item()
                total += y.size(0)

        tl = train_loss / max(len(train_dl), 1)
        vl = val_loss / max(len(val_dl), 1)
        acc = correct10 / max(total, 1)
        logger.info(
            f"Epoch {epoch:02d}/{EPOCHS}  train={tl:.4f}  val={vl:.4f}  acc@10={acc:.4f}"
        )

        if vl < best_val:
            best_val = vl
            patience = 0
            torch.save(model.state_dict(), best_path)
            logger.info(f"  ✓ Saved best model (val={vl:.4f})")
        else:
            patience += 1
            if patience >= PATIENCE:
                logger.info("Early stopping triggered")
                break

    logger.info(f"Training complete. Best val loss: {best_val:.4f}")


if __name__ == "__main__":
    train()
