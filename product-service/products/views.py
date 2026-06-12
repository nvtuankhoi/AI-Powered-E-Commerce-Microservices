from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from slugify import slugify

from .filters import ProductFilter
from .models import Category, Product, Review, WishlistItem
from .permissions import IsAdminOnly, IsAdminOrStaffOrReadOnly
from .serializers import (
    CategorySerializer,
    ProductCreateUpdateSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ReviewSerializer,
)


class ProductListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminOrStaffOrReadOnly]
    filterset_class = ProductFilter
    search_fields = ['name', 'slug', 'description', 'category__name']
    ordering_fields = ['price', 'created_at', 'updated_at', 'rating', 'review_count', 'stock', 'name']
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = Product.objects.select_related('category').all()
        if self.request.method in ('GET', 'HEAD', 'OPTIONS'):
            queryset = queryset.filter(is_active=True)
        return queryset

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ProductCreateUpdateSerializer
        return ProductListSerializer


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):
        queryset = Product.objects.select_related('category').all()
        if self.request.method in ('GET', 'HEAD', 'OPTIONS'):
            queryset = queryset.filter(is_active=True)
        return queryset

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return ProductCreateUpdateSerializer
        return ProductDetailSerializer

    def get_permissions(self):
        if self.request.method == 'DELETE':
            permission_classes = [IsAdminOnly]
        elif self.request.method in ('PUT', 'PATCH'):
            permission_classes = [IsAdminOrStaffOrReadOnly]
        else:
            permission_classes = [AllowAny]
        return [permission() for permission in permission_classes]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save(update_fields=['is_active', 'updated_at'])
        return Response(status=status.HTTP_204_NO_CONTENT)


class SimilarProductsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        product = get_object_or_404(
            Product.objects.select_related('category').filter(is_active=True),
            pk=pk,
        )
        similar_products = (
            Product.objects.select_related('category')
            .filter(category=product.category, is_active=True)
            .exclude(pk=product.pk)
            .order_by('-rating', '-review_count', '-created_at')[:5]
        )
        serializer = ProductListSerializer(similar_products, many=True, context={'request': request})
        return Response(serializer.data)


class BulkImportView(APIView):
    permission_classes = [IsAdminOnly]

    def post(self, request):
        payload = request.data.get('products', request.data) if isinstance(request.data, dict) else request.data
        if not isinstance(payload, list):
            return Response(
                {'detail': 'Payload must be a JSON array or an object with a products array.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        created_count = 0
        updated_count = 0
        imported_products = []

        with transaction.atomic():
            for index, item in enumerate(payload):
                if not isinstance(item, dict):
                    raise ValidationError({'index': index, 'detail': 'Each product item must be a JSON object.'})

                slug_candidate = item.get('slug') or slugify(item.get('name', ''))
                instance = Product.objects.filter(slug=slug_candidate).first() if slug_candidate else None
                serializer = ProductCreateUpdateSerializer(
                    instance=instance,
                    data=item,
                    partial=instance is not None,
                    context={'request': request},
                )
                try:
                    serializer.is_valid(raise_exception=True)
                except ValidationError as exc:
                    raise ValidationError({'index': index, 'errors': exc.detail}) from exc

                product = serializer.save()
                if instance is None:
                    created_count += 1
                else:
                    updated_count += 1
                imported_products.append({'id': product.id, 'name': product.name, 'slug': product.slug})

        response_status = status.HTTP_201_CREATED if updated_count == 0 else status.HTTP_200_OK
        return Response(
            {
                'created': created_count,
                'updated': updated_count,
                'products': imported_products,
            },
            status=response_status,
        )


class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer
    pagination_class = None  # return plain array, not paginated

    def get_permissions(self):
        if self.request.method in ('GET', 'HEAD', 'OPTIONS'):
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAdminOnly]
        return [permission() for permission in permission_classes]


def get_user_id(request) -> int | None:
    try:
        if hasattr(request, 'auth') and request.auth is not None:
            return int(request.auth['user_id'])
        return None
    except Exception:
        return None


class WishlistListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = get_user_id(request)
        if not user_id:
            return Response({'error': 'unauthorized'}, status=401)
        
        wishlist_items = WishlistItem.objects.filter(user_id=user_id).select_related('product')
        products = [item.product for item in wishlist_items if item.product.is_active]
        serializer = ProductListSerializer(products, many=True, context={'request': request})
        return Response(serializer.data)


class WishlistToggleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = get_user_id(request)
        if not user_id:
            return Response({'error': 'unauthorized'}, status=401)
        
        product_id = request.data.get('product_id')
        if not product_id:
            return Response({'error': 'product_id_required'}, status=400)
            
        product = get_object_or_404(Product, pk=product_id, is_active=True)
        
        wish_item = WishlistItem.objects.filter(user_id=user_id, product=product).first()
        if wish_item:
            wish_item.delete()
            return Response({'is_wishlisted': False, 'message': 'Removed from wishlist'})
        else:
            WishlistItem.objects.create(user_id=user_id, product=product)
            return Response({'is_wishlisted': True, 'message': 'Added to wishlist'})


class ReviewCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        user_id = get_user_id(request)
        if not user_id:
            return Response({'error': 'unauthorized'}, status=401)
            
        product = get_object_or_404(Product, pk=pk, is_active=True)
        
        # Check if already reviewed
        if Review.objects.filter(product=product, user_id=user_id).exists():
            return Response({'error': 'already_reviewed', 'detail': 'Bạn đã đánh giá sản phẩm này rồi.'}, status=400)
            
        rating = request.data.get('rating')
        comment = request.data.get('comment', '')
        
        if rating is None or not (1 <= int(rating) <= 5):
            return Response({'error': 'invalid_rating', 'detail': 'Số sao phải từ 1 đến 5.'}, status=400)
            
        # Get real username from user-service
        user_name = "Khách hàng"
        auth_header = request.headers.get('Authorization')
        if auth_header:
            import requests
            try:
                resp = requests.get(
                    f"http://user-service:8000/users/{user_id}/",
                    headers={"Authorization": auth_header},
                    timeout=3
                )
                if resp.status_code == 200:
                    user_data = resp.json()
                    user_name = user_data.get('username') or user_data.get('email') or user_name
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"Failed to fetch user info from user-service: {e}")
                
        review = Review.objects.create(
            product=product,
            user_id=user_id,
            user_name=user_name,
            rating=int(rating),
            comment=comment
        )
        
        return Response(ReviewSerializer(review).data, status=201)
