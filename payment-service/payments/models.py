from django.db import models


class Payment(models.Model):
    STATUS = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    METHOD = [
        ('credit_card', 'Credit Card'),
        ('cod', 'COD'),
        ('bank_transfer', 'Bank Transfer'),
        ('e_wallet', 'E-Wallet'),
        ('momo', 'MoMo'),
        ('zalopay', 'ZaloPay'),
    ]
    order_id = models.IntegerField(unique=True)
    amount = models.DecimalField(max_digits=15, decimal_places=0)
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    method = models.CharField(max_length=20, choices=METHOD)
    transaction_id = models.CharField(max_length=100, unique=True)
    gateway_response = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment {self.transaction_id} - {self.status}"
