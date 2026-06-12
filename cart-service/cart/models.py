from decimal import Decimal

from django.db import models


class Cart(models.Model):
    user_id = models.IntegerField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def total_price(self):
        return sum((item.subtotal for item in self.items.all()), Decimal('0'))

    @property
    def total_items(self):
        return self.items.count()

    def __str__(self):
        return f'Cart(user={self.user_id}, items={self.total_items})'


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE)
    product_id = models.IntegerField()
    product_name = models.CharField(max_length=255)
    product_image = models.URLField(blank=True)
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=15, decimal_places=0)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['cart', 'product_id']

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f'CartItem(product={self.product_id}, qty={self.quantity})'
