from django.db import models


class Shipment(models.Model):
    STATUS = [
        ('processing', 'Processing'),
        ('picked_up', 'Picked Up'),
        ('in_transit', 'In Transit'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
    ]
    order_id = models.IntegerField(unique=True)
    address = models.TextField()
    recipient_name = models.CharField(max_length=255)
    recipient_phone = models.CharField(max_length=15)
    tracking_code = models.CharField(max_length=50, unique=True)
    carrier = models.CharField(max_length=100, default='GHN Express')
    status = models.CharField(max_length=30, choices=STATUS, default='processing')
    estimated_days = models.IntegerField(default=3)
    shipped_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Shipment {self.tracking_code} - {self.status}"


class ShipmentTracking(models.Model):
    shipment = models.ForeignKey(Shipment, related_name='tracking_history', on_delete=models.CASCADE)
    status = models.CharField(max_length=30)
    location = models.CharField(max_length=255)
    note = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.shipment.tracking_code} @ {self.location}: {self.status}"
