from django.db import models


class Order(models.Model):
    STATUS = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('paid', 'Paid'),
        ('shipping', 'Shipping'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    user_id = models.IntegerField(db_index=True)
    total_price = models.DecimalField(max_digits=15, decimal_places=0)
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    shipping_address = models.TextField()
    shipping_name = models.CharField(max_length=255)
    shipping_phone = models.CharField(max_length=15)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.id} user={self.user_id} status={self.status}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product_id = models.IntegerField()
    product_name = models.CharField(max_length=255)
    product_image = models.URLField(blank=True)
    quantity = models.IntegerField()
    unit_price = models.DecimalField(max_digits=15, decimal_places=0)

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"OrderItem product={self.product_id} x{self.quantity}"
