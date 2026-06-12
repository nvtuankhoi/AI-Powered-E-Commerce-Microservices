import logging

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cart, CartItem
from .serializers import CartSerializer
from .utils import get_product_info, log_interaction

logger = logging.getLogger(__name__)


def get_user_id_from_request(request) -> int | None:
    """Extract user_id from the validated SimpleJWT token."""
    try:
        if hasattr(request, 'auth') and request.auth is not None:
            return int(request.auth['user_id'])
        return None
    except Exception:
        return None


class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = get_user_id_from_request(request)
        if not user_id:
            return Response({'error': 'invalid_token'}, status=status.HTTP_401_UNAUTHORIZED)

        cart, _ = Cart.objects.get_or_create(user_id=user_id)
        return Response(CartSerializer(cart).data)


class AddToCartView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = get_user_id_from_request(request)
        product_id = request.data.get('product_id')

        if not user_id:
            return Response({'error': 'invalid_token'}, status=status.HTTP_401_UNAUTHORIZED)
        if product_id is None:
            return Response({'error': 'product_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            product_id = int(product_id)
            quantity = int(request.data.get('quantity', 1))
        except (TypeError, ValueError):
            return Response({'error': 'product_id and quantity must be integers'}, status=status.HTTP_400_BAD_REQUEST)

        if quantity <= 0:
            return Response({'error': 'quantity must be positive'}, status=status.HTTP_400_BAD_REQUEST)

        product = get_product_info(product_id)
        if not product:
            return Response(
                {
                    'error': 'product_not_found',
                    'message': f'Product {product_id} not found or unavailable',
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if product.get('stock', 0) <= 0:
            return Response(
                {'error': 'out_of_stock', 'message': 'Product is out of stock'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart, _ = Cart.objects.get_or_create(user_id=user_id)
        item, created = cart.items.get_or_create(
            product_id=product_id,
            defaults={
                'product_name': product.get('name', ''),
                'product_image': product.get('image_url', ''),
                'quantity': quantity,
                'unit_price': product.get('price', 0),
            },
        )

        if not created:
            item.quantity += quantity
            item.product_name = product.get('name', item.product_name)
            item.product_image = product.get('image_url', item.product_image)
            item.unit_price = product.get('price', item.unit_price)
            item.save(update_fields=['quantity', 'product_name', 'product_image', 'unit_price'])

        log_interaction(user_id, product_id, 'add_to_cart')
        logger.info('User %s added product %s x%s to cart', user_id, product_id, quantity)
        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)


class UpdateCartView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        user_id = get_user_id_from_request(request)
        if not user_id:
            return Response({'error': 'invalid_token'}, status=status.HTTP_401_UNAUTHORIZED)

        item_id = request.data.get('item_id')
        quantity = request.data.get('quantity')
        if item_id is None or quantity is None:
            return Response({'error': 'item_id and quantity are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            item_id = int(item_id)
            quantity = int(quantity)
        except (TypeError, ValueError):
            return Response({'error': 'item_id and quantity must be integers'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            cart = Cart.objects.get(user_id=user_id)
            item = cart.items.get(id=item_id)
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save(update_fields=['quantity'])

        return Response(CartSerializer(cart).data)


class RemoveFromCartView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):
        user_id = get_user_id_from_request(request)
        if not user_id:
            return Response({'error': 'invalid_token'}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            cart = Cart.objects.get(user_id=user_id)
            item = cart.items.get(id=item_id)
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

        product_id = item.product_id
        item.delete()
        log_interaction(user_id, product_id, 'remove_from_cart')
        return Response(CartSerializer(cart).data)


class ClearCartView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user_id = get_user_id_from_request(request)
        if not user_id:
            return Response({'error': 'invalid_token'}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            cart = Cart.objects.get(user_id=user_id)
            cart.items.all().delete()
        except Cart.DoesNotExist:
            pass

        return Response({'message': 'Cart cleared'})


class CartCountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = get_user_id_from_request(request)
        if not user_id:
            return Response({'error': 'invalid_token'}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            cart = Cart.objects.get(user_id=user_id)
            count = cart.total_items
        except Cart.DoesNotExist:
            count = 0

        return Response({'count': count})
