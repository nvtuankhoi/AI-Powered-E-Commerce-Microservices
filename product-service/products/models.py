from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon_url = models.URLField(blank=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    price = models.DecimalField(max_digits=15, decimal_places=0)
    original_price = models.DecimalField(max_digits=15, decimal_places=0, null=True, blank=True)
    stock = models.IntegerField(default=0)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    description = models.TextField()
    image_url = models.URLField(blank=True)
    rating = models.FloatField(default=0.0)
    review_count = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Book(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='book')
    author = models.CharField(max_length=255)
    publisher = models.CharField(max_length=255)
    isbn = models.CharField(max_length=20, unique=True)
    pages = models.IntegerField()
    language = models.CharField(max_length=50, default='Tiếng Việt')
    genre = models.CharField(max_length=100)


class Electronics(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='electronics')
    brand = models.CharField(max_length=100)
    model_number = models.CharField(max_length=100)
    warranty_months = models.IntegerField(default=12)
    specs = models.JSONField(default=dict)
    color_options = models.JSONField(default=list)


class Fashion(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='fashion')
    brand = models.CharField(max_length=100)
    sizes = models.JSONField(default=list)
    colors = models.JSONField(default=list)
    material = models.CharField(max_length=100)
    gender = models.CharField(max_length=20, choices=[('male', 'Nam'), ('female', 'Nữ'), ('unisex', 'Unisex')])
    season = models.CharField(max_length=50, blank=True)


class Food(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='food')
    weight_g = models.IntegerField()
    expiry_days = models.IntegerField()
    ingredients = models.TextField()
    is_organic = models.BooleanField(default=False)
    origin = models.CharField(max_length=100)
    nutrition = models.JSONField(default=dict)


class Sports(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='sports')
    brand = models.CharField(max_length=100)
    sport_type = models.CharField(max_length=100)
    material = models.CharField(max_length=100)
    suitable_age = models.CharField(max_length=50)
    dimensions = models.CharField(max_length=100, blank=True)


class Toys(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='toys')
    brand = models.CharField(max_length=100)
    age_min = models.IntegerField()
    age_max = models.IntegerField()
    safety_cert = models.CharField(max_length=100, blank=True)
    material = models.CharField(max_length=100)
    num_pieces = models.IntegerField(default=1)


class HomeAppliance(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='home_appliance')
    brand = models.CharField(max_length=100)
    power_watt = models.IntegerField()
    warranty_months = models.IntegerField(default=12)
    dimensions = models.CharField(max_length=100, blank=True)
    energy_rating = models.CharField(max_length=20, blank=True)


class Beauty(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='beauty')
    brand = models.CharField(max_length=100)
    skin_type = models.CharField(max_length=100)
    volume_ml = models.IntegerField()
    ingredients = models.TextField()
    expiry_months = models.IntegerField(default=24)
    origin = models.CharField(max_length=100)


class Stationery(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='stationery')
    brand = models.CharField(max_length=100)
    pack_quantity = models.IntegerField(default=1)
    material = models.CharField(max_length=100)
    color = models.CharField(max_length=50)
    dimensions = models.CharField(max_length=100, blank=True)


class Automotive(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='automotive')
    brand = models.CharField(max_length=100)
    compatibility = models.TextField()
    material = models.CharField(max_length=100)
    part_number = models.CharField(max_length=100, blank=True)
    warranty_months = models.IntegerField(default=6)


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user_id = models.IntegerField(db_index=True)
    user_name = models.CharField(max_length=255)
    rating = models.IntegerField(default=5)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('product', 'user_id') # limit 1 review per product per user

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.update_product_stats()

    def update_product_stats(self):
        product = self.product
        reviews = product.reviews.all()
        product.review_count = reviews.count()
        if product.review_count > 0:
            total_rating = sum(r.rating for r in reviews)
            product.rating = round(total_rating / product.review_count, 1)
        else:
            product.rating = 0.0
        product.save(update_fields=['rating', 'review_count'])

    def __str__(self):
        return f"Review by {self.user_name} on Product {self.product_id} - {self.rating} stars"


class WishlistItem(models.Model):
    user_id = models.IntegerField(db_index=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlisted_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user_id', 'product')
        ordering = ['-created_at']

    def __str__(self):
        return f"User {self.user_id} wishes Product {self.product_id}"
