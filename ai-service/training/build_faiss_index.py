"""Build FAISS index from product_catalog.csv."""
import csv
import json
import logging
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATASET_DIR, MODEL_DIR

logging.basicConfig(
    level=logging.INFO,
    format="[build-faiss] %(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)


def build():
    import faiss
    from sentence_transformers import SentenceTransformer

    os.makedirs(MODEL_DIR, exist_ok=True)
    path = os.path.join(DATASET_DIR, "product_catalog.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found: {path}")

    texts, product_ids = [], []
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            text = (
                f"Sản phẩm: {row.get('name', '')}. "
                f"Danh mục: {row.get('category', '')}. "
                f"Mô tả: {row.get('description', '')}"
            )
            texts.append(text)
            product_ids.append(int(row["product_id"]))

    logger.info(f"Encoding {len(texts)} products...")
    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    embeds = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
        batch_size=64,
    )
    embeds = np.asarray(embeds, dtype=np.float32)

    dim = embeds.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeds)

    faiss.write_index(index, os.path.join(MODEL_DIR, "faiss.index"))
    with open(os.path.join(MODEL_DIR, "faiss_product_ids.json"), "w", encoding="utf-8") as f:
        json.dump(product_ids, f)

    logger.info(f"FAISS index built: {index.ntotal} vectors, dim={dim}")


if __name__ == "__main__":
    build()
