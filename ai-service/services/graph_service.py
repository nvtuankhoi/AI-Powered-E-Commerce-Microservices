import csv
import logging
from typing import Optional

from neo4j import GraphDatabase

from config import NEO4J_PASSWORD, NEO4J_URI, NEO4J_USER

logger = logging.getLogger(__name__)


class GraphService:
    def __init__(self):
        self._driver = None

    def connect(self):
        try:
            self._driver = GraphDatabase.driver(
                NEO4J_URI,
                auth=(NEO4J_USER, NEO4J_PASSWORD),
            )
            self._driver.verify_connectivity()
            logger.info("Neo4j connected")
        except Exception as e:
            logger.error(f"Neo4j connection failed: {e}")
            self._driver = None

    def close(self):
        if self._driver:
            self._driver.close()

    def is_connected(self) -> bool:
        return self._driver is not None

    def _run(self, query: str, **params):
        if not self._driver:
            return []
        with self._driver.session() as session:
            return list(session.run(query, **params))

    def seed_from_csv(self, behavior_csv: str, catalog_csv: str, similarity_csv: str):
        """Load CSVs into Neo4j graph (idempotent MERGE)."""
        if not self._driver:
            logger.warning("Neo4j not connected, skipping seed")
            return

        logger.info("Seeding Neo4j from CSV files...")

        with self._driver.session() as session:
            session.run("CREATE INDEX user_id IF NOT EXISTS FOR (u:User) ON (u.id)")
            session.run("CREATE INDEX product_id IF NOT EXISTS FOR (p:Product) ON (p.id)")
            session.run("CREATE INDEX category_name IF NOT EXISTS FOR (c:Category) ON (c.name)")

        products: dict[int, dict] = {}
        categories: set[str] = set()
        with open(catalog_csv, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                pid = int(row["product_id"])
                products[pid] = row
                if row.get("category"):
                    categories.add(row["category"])

        with self._driver.session() as session:
            for cat in categories:
                session.run("MERGE (:Category {name: $name})", name=cat)
            for pid, product in products.items():
                session.run(
                    """
                    MERGE (pr:Product {id: $id})
                    SET pr.name = $name,
                        pr.category = $cat,
                        pr.price = $price,
                        pr.description = $description,
                        pr.image_url = $image_url
                    WITH pr
                    OPTIONAL MATCH (c:Category {name: $cat})
                    FOREACH (_ IN CASE WHEN c IS NULL THEN [] ELSE [1] END |
                        MERGE (pr)-[:BELONGS_TO]->(c)
                    )
                    """,
                    id=pid,
                    name=product.get("name", ""),
                    cat=product.get("category", ""),
                    price=float(str(product.get("price", 0)).replace(",", "") or 0),
                    description=product.get("description", ""),
                    image_url=product.get("image_url", ""),
                )

        with open(similarity_csv, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            with self._driver.session() as session:
                for row in reader:
                    session.run(
                        """
                        MATCH (a:Product {id: $id1}), (b:Product {id: $id2})
                        MERGE (a)-[r:SIMILAR_TO]->(b)
                        SET r.score = $score, r.type = $type
                        """,
                        id1=int(row["product_id_1"]),
                        id2=int(row["product_id_2"]),
                        score=float(row["similarity_score"]),
                        type=row.get("similarity_type", "same_category"),
                    )

        action_map = {
            "view": "VIEWED",
            "click": "CLICKED",
            "add_to_cart": "CARTED",
            "purchase": "PURCHASED",
        }
        with open(behavior_csv, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            with self._driver.session() as session:
                for row in reader:
                    action = row.get("action", "")
                    rel = action_map.get(action)
                    if not rel or not row.get("product_id"):
                        continue
                    uid = int(row["user_id"])
                    pid = int(row["product_id"])
                    session.run(
                        f"""
                        MERGE (u:User {{id: $uid}})
                        MERGE (p:Product {{id: $pid}})
                        MERGE (u)-[r:{rel}]->(p)
                        ON CREATE SET r.count = 1, r.weight = 0
                        ON MATCH SET r.count = r.count + 1
                        """,
                        uid=uid,
                        pid=pid,
                    )

        logger.info("Neo4j seeding complete")

    def log_interaction(
        self,
        user_id: int,
        product_id: Optional[int],
        action: str,
        query: Optional[str] = None,
    ):
        action_map = {
            "view": "VIEWED",
            "click": "CLICKED",
            "add_to_cart": "CARTED",
            "purchase": "PURCHASED",
        }
        rel = action_map.get(action)
        if rel and self._driver and product_id is not None:
            with self._driver.session() as session:
                session.run(
                    f"""
                    MERGE (u:User {{id: $uid}})
                    MERGE (p:Product {{id: $pid}})
                    MERGE (u)-[r:{rel}]->(p)
                    ON CREATE SET r.count = 1
                    ON MATCH SET r.count = r.count + 1
                    """,
                    uid=user_id,
                    pid=product_id,
                )

    def get_graph_recommendations(self, user_id: int, top_k: int = 10) -> list[int]:
        if not self._driver:
            return []
        try:
            records = self._run(
                """
                MATCH (u:User {id: $uid})-[r]->(p:Product)-[:SIMILAR_TO]->(rec:Product)
                WHERE NOT (u)-[:PURCHASED]->(rec) AND u.id <> rec.id
                WITH rec, sum(coalesce(r.count, 1)) AS score
                RETURN rec.id AS pid
                ORDER BY score DESC
                LIMIT $k
                """,
                uid=user_id,
                k=top_k,
            )
            return [record["pid"] for record in records if record["pid"] is not None]
        except Exception as e:
            logger.error(f"Graph recommendations error: {e}")
            return []

    def get_collaborative_recommendations(self, user_id: int, top_k: int = 10) -> list[int]:
        if not self._driver:
            return []
        try:
            records = self._run(
                """
                MATCH (u:User {id: $uid})-[:PURCHASED]->(p:Product)<-[:PURCHASED]-(su:User)
                MATCH (su)-[:PURCHASED]->(rec:Product)
                WHERE NOT (u)-[:PURCHASED]->(rec) AND u.id <> su.id
                RETURN rec.id AS pid, count(*) AS score
                ORDER BY score DESC
                LIMIT $k
                """,
                uid=user_id,
                k=top_k,
            )
            return [record["pid"] for record in records if record["pid"] is not None]
        except Exception as e:
            logger.error(f"Collaborative filtering error: {e}")
            return []

    def get_user_profile(self, user_id: int) -> dict:
        if not self._driver:
            return {}
        try:
            records = self._run(
                """
                MATCH (u:User {id: $uid})-[r]->(p:Product)
                RETURN type(r) AS action, count(*) AS cnt, collect(p.id)[..5] AS sample_ids
                """,
                uid=user_id,
            )
            return {
                record["action"]: {
                    "count": record["cnt"],
                    "sample_ids": record["sample_ids"],
                }
                for record in records
            }
        except Exception as e:
            logger.error(f"User profile error: {e}")
            return {}

    def get_similar_products(self, product_id: int, top_k: int = 10) -> list[int]:
        """Trả về danh sách ID sản phẩm tương tự dựa trên quan hệ SIMILAR_TO trong đồ thị.

        Đây là public method dùng thay cho việc gọi trực tiếp _run() từ bên ngoài class.
        """
        if not self._driver:
            return []
        try:
            records = self._run(
                """
                MATCH (p:Product {id: $pid})-[:SIMILAR_TO]->(rec:Product)
                RETURN rec.id AS id ORDER BY rand() LIMIT $k
                """,
                pid=product_id,
                k=top_k,
            )
            return [
                record["id"]
                for record in records
                if record["id"] is not None and record["id"] != product_id
            ]
        except Exception as e:
            logger.error(f"Similar products error for product {product_id}: {e}")
            return []

