import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def get_cart(auth_header: str) -> dict | None:
    """Fetch current user's cart from cart-service."""
    for attempt in range(3):
        try:
            resp = requests.get(
                f"{settings.CART_SERVICE_URL}/cart/",
                headers={'Authorization': auth_header},
                timeout=5,
            )
            if resp.status_code == 200:
                return resp.json()
            logger.warning(f"Cart service returned {resp.status_code} (attempt {attempt + 1})")
        except requests.RequestException as e:
            logger.error(f"Cart service error (attempt {attempt + 1}): {e}")
    return None


def clear_cart(auth_header: str) -> bool:
    """Clear cart via cart-service."""
    try:
        resp = requests.delete(
            f"{settings.CART_SERVICE_URL}/cart/clear/",
            headers={'Authorization': auth_header},
            timeout=5,
        )
        return resp.status_code in (200, 204)
    except Exception as e:
        logger.error(f"Failed to clear cart: {e}")
        return False


def process_payment(order_id: int, amount, method: str) -> dict | None:
    """Call payment-service to process payment."""
    try:
        resp = requests.post(
            f"{settings.PAYMENT_SERVICE_URL}/payment/pay/",
            json={'order_id': order_id, 'amount': str(amount), 'method': method},
            timeout=10,
        )
        if resp.status_code in (200, 201):
            return resp.json()
        logger.error(f"Payment service returned {resp.status_code}: {resp.text}")
        return None
    except Exception as e:
        logger.error(f"Payment service error: {e}")
        return None


def create_shipment(order_id: int, address: str, name: str, phone: str) -> dict | None:
    """Call shipping-service to create shipment."""
    try:
        resp = requests.post(
            f"{settings.SHIPPING_SERVICE_URL}/shipping/create/",
            json={
                'order_id': order_id,
                'address': address,
                'recipient_name': name,
                'recipient_phone': phone,
            },
            timeout=5,
        )
        if resp.status_code in (200, 201):
            return resp.json()
        logger.error(f"Shipping service returned {resp.status_code}: {resp.text}")
        return None
    except Exception as e:
        logger.error(f"Shipping service error: {e}")
        return None


def log_interaction(user_id: int, product_id: int, action: str):
    """Fire-and-forget interaction log."""
    try:
        requests.post(
            f"{settings.INTERACTION_SERVICE_URL}/interactions/",
            json={
                'user_id': user_id,
                'product_id': product_id,
                'action': action,
                'session_id': 'order-service',
                'metadata': {'source': 'order-service'},
            },
            timeout=2,
        )
    except Exception as e:
        logger.warning(f"Failed to log interaction: {e}")
