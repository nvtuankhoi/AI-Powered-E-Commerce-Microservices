from django.db import transaction
from rest_framework import serializers
from slugify import slugify

from .models import (
    Automotive,
    Beauty,
    Book,
    Category,
    Electronics,
    Fashion,
    Food,
    HomeAppliance,
    Product,
    Review,
    Sports,
    Stationery,
    Toys,
    WishlistItem,
)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        exclude = ('product',)


class ElectronicsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Electronics
        exclude = ('product',)


class FashionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fashion
        exclude = ('product',)


class FoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = Food
        exclude = ('product',)


class SportsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sports
        exclude = ('product',)


class ToysSerializer(serializers.ModelSerializer):
    class Meta:
        model = Toys
        exclude = ('product',)


class HomeApplianceSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeAppliance
        exclude = ('product',)


class BeautySerializer(serializers.ModelSerializer):
    class Meta:
        model = Beauty
        exclude = ('product',)


class StationerySerializer(serializers.ModelSerializer):
    class Meta:
        model = Stationery
        exclude = ('product',)


class AutomotiveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Automotive
        exclude = ('product',)


EXTENSION_CONFIG = {
    'book': {
        'relation': 'book',
        'serializer': BookSerializer,
        'model': Book,
        'keys': {'book', 'books'},
    },
    'electronics': {
        'relation': 'electronics',
        'serializer': ElectronicsSerializer,
        'model': Electronics,
        'keys': {'electronic', 'electronics'},
    },
    'fashion': {
        'relation': 'fashion',
        'serializer': FashionSerializer,
        'model': Fashion,
        'keys': {'fashion'},
    },
    'food': {
        'relation': 'food',
        'serializer': FoodSerializer,
        'model': Food,
        'keys': {'food', 'foods'},
    },
    'sports': {
        'relation': 'sports',
        'serializer': SportsSerializer,
        'model': Sports,
        'keys': {'sport', 'sports'},
    },
    'toys': {
        'relation': 'toys',
        'serializer': ToysSerializer,
        'model': Toys,
        'keys': {'toy', 'toys'},
    },
    'home_appliance': {
        'relation': 'home_appliance',
        'serializer': HomeApplianceSerializer,
        'model': HomeAppliance,
        'keys': {'homeappliance', 'homeappliances'},
    },
    'beauty': {
        'relation': 'beauty',
        'serializer': BeautySerializer,
        'model': Beauty,
        'keys': {'beauty', 'beauties'},
    },
    'stationery': {
        'relation': 'stationery',
        'serializer': StationerySerializer,
        'model': Stationery,
        'keys': {'stationery'},
    },
    'automotive': {
        'relation': 'automotive',
        'serializer': AutomotiveSerializer,
        'model': Automotive,
        'keys': {'automotive', 'auto'},
    },
}
EXTENSION_RELATIONS = tuple(config['relation'] for config in EXTENSION_CONFIG.values())


def normalize_category_key(value):
    return (value or '').replace('-', '').replace('_', '').lower()


def get_extension_config_for_category(category):
    candidate = normalize_category_key(getattr(category, 'slug', None) or getattr(category, 'name', None))
    for config in EXTENSION_CONFIG.values():
        if candidate in config['keys']:
            return config
    return None


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'product', 'user_id', 'user_name', 'rating', 'comment', 'created_at']
        read_only_fields = ['id', 'product', 'user_id', 'user_name', 'created_at']


class ProductListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    is_wishlisted = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'slug',
            'price',
            'original_price',
            'stock',
            'category',
            'image_url',
            'rating',
            'review_count',
            'is_active',
            'is_wishlisted',
        ]

    def get_is_wishlisted(self, obj):
        request = self.context.get('request')
        if request and hasattr(request, 'auth') and request.auth:
            user_id = request.auth.get('user_id')
            if user_id:
                return WishlistItem.objects.filter(user_id=user_id, product=obj).exists()
        return False


class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    book = BookSerializer(read_only=True)
    electronics = ElectronicsSerializer(read_only=True)
    fashion = FashionSerializer(read_only=True)
    food = FoodSerializer(read_only=True)
    sports = SportsSerializer(read_only=True)
    toys = ToysSerializer(read_only=True)
    home_appliance = HomeApplianceSerializer(read_only=True)
    beauty = BeautySerializer(read_only=True)
    stationery = StationerySerializer(read_only=True)
    automotive = AutomotiveSerializer(read_only=True)
    domain_extension = serializers.SerializerMethodField()
    is_wishlisted = serializers.SerializerMethodField()
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'slug',
            'price',
            'original_price',
            'stock',
            'category',
            'description',
            'image_url',
            'rating',
            'review_count',
            'is_active',
            'created_at',
            'updated_at',
            'book',
            'electronics',
            'fashion',
            'food',
            'sports',
            'toys',
            'home_appliance',
            'beauty',
            'stationery',
            'automotive',
            'domain_extension',
            'is_wishlisted',
            'reviews',
        ]

    def get_is_wishlisted(self, obj):
        request = self.context.get('request')
        if request and hasattr(request, 'auth') and request.auth:
            user_id = request.auth.get('user_id')
            if user_id:
                return WishlistItem.objects.filter(user_id=user_id, product=obj).exists()
        return False

    def get_domain_extension(self, obj):
        config = get_extension_config_for_category(obj.category)
        if not config or not hasattr(obj, config['relation']):
            return None
        return config['serializer'](getattr(obj, config['relation']), context=self.context).data


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), required=False)
    category_slug = serializers.SlugField(write_only=True, required=False)
    slug = serializers.SlugField(required=False, allow_blank=True)
    book = BookSerializer(required=False)
    electronics = ElectronicsSerializer(required=False)
    fashion = FashionSerializer(required=False)
    food = FoodSerializer(required=False)
    sports = SportsSerializer(required=False)
    toys = ToysSerializer(required=False)
    home_appliance = HomeApplianceSerializer(required=False)
    beauty = BeautySerializer(required=False)
    stationery = StationerySerializer(required=False)
    automotive = AutomotiveSerializer(required=False)

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'slug',
            'price',
            'original_price',
            'stock',
            'category',
            'category_slug',
            'description',
            'image_url',
            'rating',
            'review_count',
            'is_active',
            'book',
            'electronics',
            'fashion',
            'food',
            'sports',
            'toys',
            'home_appliance',
            'beauty',
            'stationery',
            'automotive',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        category_slug = attrs.pop('category_slug', None)
        if category_slug:
            try:
                category_from_slug = Category.objects.get(slug=category_slug)
            except Category.DoesNotExist as exc:
                raise serializers.ValidationError({'category_slug': 'Category with this slug does not exist.'}) from exc
            if 'category' in attrs and attrs['category'] != category_from_slug:
                raise serializers.ValidationError({'category': 'category and category_slug must reference the same category.'})
            attrs['category'] = category_from_slug

        category = attrs.get('category') or getattr(self.instance, 'category', None)
        if category is None:
            raise serializers.ValidationError({'category': 'This field is required.'})

        price = attrs.get('price', getattr(self.instance, 'price', None))
        if price is not None and price <= 0:
            raise serializers.ValidationError({'price': 'Price must be greater than zero.'})

        original_price = attrs.get('original_price', getattr(self.instance, 'original_price', None))
        if original_price is not None and price is not None and original_price < price:
            raise serializers.ValidationError({'original_price': 'Original price must be greater than or equal to price.'})

        stock = attrs.get('stock', getattr(self.instance, 'stock', 0))
        if stock is not None and stock < 0:
            raise serializers.ValidationError({'stock': 'Stock cannot be negative.'})

        rating = attrs.get('rating', getattr(self.instance, 'rating', 0))
        if rating is not None and not 0 <= rating <= 5:
            raise serializers.ValidationError({'rating': 'Rating must be between 0 and 5.'})

        review_count = attrs.get('review_count', getattr(self.instance, 'review_count', 0))
        if review_count is not None and review_count < 0:
            raise serializers.ValidationError({'review_count': 'Review count cannot be negative.'})

        provided_extensions = [relation for relation in EXTENSION_RELATIONS if attrs.get(relation) is not None]
        if len(provided_extensions) > 1:
            raise serializers.ValidationError({'domain_extension': 'Only one domain extension payload may be provided.'})

        expected_config = get_extension_config_for_category(category)
        if provided_extensions and not expected_config:
            raise serializers.ValidationError({'category': 'This category does not support a domain extension.'})
        if provided_extensions and expected_config and provided_extensions[0] != expected_config['relation']:
            raise serializers.ValidationError(
                {provided_extensions[0]: f"Category '{category.slug}' expects the '{expected_config['relation']}' payload."}
            )

        if 'slug' in attrs and not attrs['slug']:
            attrs['slug'] = None

        return attrs

    def _generate_unique_slug(self, name, instance=None):
        base_slug = slugify(name) or 'product'
        slug = base_slug
        queryset = Product.objects.all()
        if instance is not None:
            queryset = queryset.exclude(pk=instance.pk)
        suffix = 2
        while queryset.filter(slug=slug).exists():
            slug = f'{base_slug}-{suffix}'
            suffix += 1
        return slug

    def _extract_extension_payload(self, validated_data):
        extension_payload = {}
        for relation in EXTENSION_RELATIONS:
            if relation in validated_data:
                extension_payload[relation] = validated_data.pop(relation)
        return extension_payload

    def _cleanup_unexpected_extensions(self, product, keep_relation):
        for relation in EXTENSION_RELATIONS:
            if relation == keep_relation:
                continue
            if hasattr(product, relation):
                getattr(product, relation).delete()

    def _save_domain_extension(self, product, extension_payload):
        config = get_extension_config_for_category(product.category)
        if not config:
            return
        relation = config['relation']
        self._cleanup_unexpected_extensions(product, relation)
        payload = extension_payload.get(relation)
        if payload is None:
            return
        if hasattr(product, relation):
            related_instance = getattr(product, relation)
            for field, value in payload.items():
                setattr(related_instance, field, value)
            related_instance.save()
            return
        config['model'].objects.create(product=product, **payload)

    @transaction.atomic
    def create(self, validated_data):
        extension_payload = self._extract_extension_payload(validated_data)
        if not validated_data.get('slug'):
            validated_data['slug'] = self._generate_unique_slug(validated_data['name'])
        product = Product.objects.create(**validated_data)
        self._save_domain_extension(product, extension_payload)
        return product

    @transaction.atomic
    def update(self, instance, validated_data):
        extension_payload = self._extract_extension_payload(validated_data)
        if 'slug' in validated_data and not validated_data['slug']:
            validated_data['slug'] = self._generate_unique_slug(validated_data.get('name', instance.name), instance=instance)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        self._save_domain_extension(instance, extension_payload)
        return instance

    def to_representation(self, instance):
        return ProductDetailSerializer(instance, context=self.context).data
