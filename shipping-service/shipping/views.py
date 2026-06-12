import logging
import random
import requests
from datetime import datetime, timezone
from uuid import uuid4

from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Shipment, ShipmentTracking
from .serializers import ShipmentSerializer

logger = logging.getLogger(__name__)


class AdminShipmentListView(APIView):
    """Admin endpoint to list all shipments with tracking history."""
    def get(self, request):
        shipments = Shipment.objects.prefetch_related('tracking_history').order_by('-created_at')
        return Response(ShipmentSerializer(shipments, many=True).data)


class CreateShipmentView(APIView):
    def post(self, request):
        order_id = request.data.get('order_id')
        address = request.data.get('address', '')
        recipient_name = request.data.get('recipient_name', '')
        recipient_phone = request.data.get('recipient_phone', '')

        if not order_id:
            return Response({'error': 'order_id is required'}, status=400)

        if Shipment.objects.filter(order_id=order_id).exists():
            return Response({'error': 'shipment_already_exists'}, status=400)

        tracking_code = f"GHN-{uuid4().hex[:10].upper()}"
        shipment = Shipment.objects.create(
            order_id=order_id,
            address=address,
            recipient_name=recipient_name,
            recipient_phone=recipient_phone,
            tracking_code=tracking_code,
            estimated_days=random.randint(2, 5),
        )
        ShipmentTracking.objects.create(
            shipment=shipment,
            status='processing',
            location='Kho Hà Nội',
            note='Đơn hàng đã được tiếp nhận tại kho',
        )
        logger.info(f"Shipment {tracking_code} created for order {order_id}")
        return Response(ShipmentSerializer(shipment).data, status=201)


class ShipmentStatusView(APIView):
    def get(self, request, order_id):
        try:
            shipment = Shipment.objects.get(order_id=order_id)
            return Response(ShipmentSerializer(shipment).data)
        except Shipment.DoesNotExist:
            return Response({'error': 'Shipment not found'}, status=404)


class UpdateShipmentView(APIView):
    def put(self, request, pk):
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({'error': 'Shipment not found'}, status=404)

        new_status = request.data.get('status')
        location = request.data.get('location', '')
        note = request.data.get('note', '')

        if not new_status:
            return Response({'error': 'status is required'}, status=400)

        shipment.status = new_status
        now = datetime.now(timezone.utc)
        if new_status in ('picked_up', 'in_transit') and not shipment.shipped_at:
            shipment.shipped_at = now
        if new_status == 'delivered':
            shipment.delivered_at = now
        shipment.save()

        ShipmentTracking.objects.create(
            shipment=shipment,
            status=new_status,
            location=location,
            note=note,
        )
        logger.info(f"Shipment {shipment.tracking_code} updated to {new_status}")

        # Sync order status back to order service
        self._sync_order_status(shipment.order_id, new_status)

        return Response(ShipmentSerializer(shipment).data)

    def _sync_order_status(self, order_id: int, shipment_status: str):
        from django.conf import settings
        try:
            resp = requests.post(
                f"{settings.ORDER_SERVICE_URL}/orders/internal/update-status/",
                json={'order_id': order_id, 'shipment_status': shipment_status},
                timeout=5,
            )
            if resp.status_code == 200:
                data = resp.json()
                logger.info(f"Order {order_id} synced → {data.get('order_status')} (shipment={shipment_status})")
            else:
                logger.warning(f"Order sync failed for order {order_id}: HTTP {resp.status_code}")
        except Exception as e:
            logger.warning(f"Failed to sync order status for order {order_id}: {e}")
