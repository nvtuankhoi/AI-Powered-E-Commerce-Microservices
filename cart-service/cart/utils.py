import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def get_product_info(product_id: int) -> dict | None:
    """Fetch product info from product-service. Returns dict or None on failure."""
    try:
        url = f"{settings.PRODUCT_SERVICE_URL}/products/{product_id}/"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
        logger.warning('Product %s returned %s', product_id, response.status_code)
        return None
    except requests.RequestException as exc:
        logger.error('Failed to fetch product %s: %s', product_id, exc)
        return None


def log_interaction(user_id: int, product_id: int, action: str, session_id: str = 'cart-service'):
    """Fire-and-forget: POST interaction to interaction-service."""
    try:
        url = f"{settings.INTERACTION_SERVICE_URL}/interactions/"
        requests.post(
            url,
            json={
                'user_id': user_id,
                'product_id': product_id,
                'action': action,
                'session_id': session_id,
                'metadata': {'source': 'cart-service'},
            },
            timeout=2,
        )
    except Exception as exc:
        logger.warning('Failed to log interaction: %s', exc)
