import csv
import logging
import os

import httpx

from config import DATASET_DIR, PRODUCT_SERVICE_URL

logger = logging.getLogger(__name__)
_product_catalog: dict[int, dict] = {}

# Maps catalog product_id -> real DB id from product-service
_catalog_to_db_id: dict[int, int] = {}


def load_product_catalog() -> dict[int, dict]:
    global _product_catalog
    if _product_catalog:
        return _product_catalog
    path = os.path.join(DATASET_DIR, "product_catalog.csv")
    if not os.path.exists(path):
        logger.warning(f"product_catalog.csv not found at {path}")
        return {}
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pid = int(row["product_id"])
            _product_catalog[pid] = row
    logger.info(f"Loaded {len(_product_catalog)} products from catalog")
    return _product_catalog


async def build_catalog_to_db_id_mapping() -> dict[int, int]:
    """
    Query the product service to build a mapping from catalog product_id -> DB product id.
    This resolves the mismatch between the AI catalog's internal IDs and the Django DB IDs.
    Falls back to identity mapping (catalog_id == db_id) if the service is unavailable.
    """
    global _catalog_to_db_id
    if _catalog_to_db_id:
        return _catalog_to_db_id

    catalog = load_product_catalog()
    if not catalog:
        return {}

    try:
        # Fetch all products from product service (paginated)
        name_to_db_id: dict[str, int] = {}
        page = 1
        async with httpx.AsyncClient(timeout=30) as client:
            while True:
                resp = await client.get(
                    f"{PRODUCT_SERVICE_URL}/products/",
                    params={"page": page, "page_size": 100},
                )
                if resp.status_code != 200:
                    break
                data = resp.json()
                results = data.get("results", [])
                if not results:
                    break
                for p in results:
                    name_to_db_id[p["name"].strip().lower()] = p["id"]
                if not data.get("next"):
                    break
                page += 1

        logger.info(f"Fetched {len(name_to_db_id)} products from product-service for ID mapping")

        # Build catalog_id -> db_id mapping using name matching
        matched = 0
        for catalog_id, info in catalog.items():
            catalog_name = info.get("name", "").strip().lower()
            db_id = name_to_db_id.get(catalog_name)
            if db_id:
                _catalog_to_db_id[catalog_id] = db_id
                matched += 1
            else:
                # Fall back to identity mapping
                _catalog_to_db_id[catalog_id] = catalog_id

        logger.info(f"ID mapping built: {matched}/{len(catalog)} products matched by name")

    except Exception as e:
        logger.warning(f"Could not build catalog-to-DB ID mapping: {e}. Using identity mapping.")
        for catalog_id in catalog:
            _catalog_to_db_id[catalog_id] = catalog_id

    return _catalog_to_db_id


def get_db_id(catalog_id: int) -> int:
    """Return the real DB product id for a given catalog product_id."""
    return _catalog_to_db_id.get(catalog_id, catalog_id)


def load_user_history(user_id: int) -> list[int]:
    """Return list of product_ids the user interacted with (view/click/purchase)."""
    path = os.path.join(DATASET_DIR, "user_behavior.csv")
    if not os.path.exists(path):
        return []
    history: list[int] = []
    relevant = {"view", "click", "add_to_cart", "purchase"}
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (
                int(row["user_id"]) == user_id
                and row["action"] in relevant
                and row.get("product_id")
            ):
                history.append(int(row["product_id"]))
    return history
