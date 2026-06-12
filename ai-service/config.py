import os

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
INTERACTION_SERVICE_URL = os.getenv("INTERACTION_SERVICE_URL", "http://localhost:8007")
PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://localhost:8001")
MODEL_DIR = os.getenv("MODEL_DIR", "/var/lib/ai_models")
DATASET_DIR = os.getenv("DATASET_DIR", "/app/datasets")
