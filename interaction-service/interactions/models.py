from django.db import models


class Interaction(models.Model):
    ACTION_CHOICES = [
        ('view', 'View'),
        ('search', 'Search'),
        ('click', 'Click'),
        ('add_to_cart', 'Add to Cart'),
        ('remove_from_cart', 'Remove from Cart'),
        ('purchase', 'Purchase'),
        ('wishlist', 'Wishlist'),
        ('review', 'Review'),
    ]

    user_id = models.IntegerField(db_index=True)
    product_id = models.IntegerField(null=True, blank=True, db_index=True)
    session_id = models.CharField(max_length=100, db_index=True)
    action = models.CharField(max_length=30, choices=ACTION_CHOICES)
    query = models.CharField(max_length=500, blank=True)
    metadata = models.JSONField(default=dict)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=['user_id', 'timestamp'], name='interaction_user_time_idx'),
            models.Index(fields=['product_id', 'action'], name='interaction_prod_act_idx'),
        ]

    def __str__(self):
        return f'User {self.user_id} {self.action} product {self.product_id}'


class UserBehaviorSummary(models.Model):
    user_id = models.IntegerField()
    product_id = models.IntegerField()
    view_count = models.IntegerField(default=0)
    click_count = models.IntegerField(default=0)
    cart_count = models.IntegerField(default=0)
    purchase_count = models.IntegerField(default=0)
    weight = models.FloatField(default=0.0)

    class Meta:
        unique_together = ['user_id', 'product_id']

    def recalculate_weight(self):
        self.weight = (
            0.1 * self.view_count
            + 0.3 * self.click_count
            + 0.5 * self.cart_count
            + 1.0 * self.purchase_count
        )
        self.save()

    def __str__(self):
        return f'User {self.user_id} Product {self.product_id} w={self.weight:.2f}'
