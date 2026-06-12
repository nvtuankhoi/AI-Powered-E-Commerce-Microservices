import logging
import random
from datetime import datetime
from uuid import uuid4

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Payment
from .serializers import PaymentSerializer

logger = logging.getLogger(__name__)


class PayView(APIView):
    def post(self, request):
        order_id = request.data.get('order_id')
        amount = request.data.get('amount')
        method = request.data.get('method', 'cod')

        if not order_id or not amount:
            return Response({'error': 'order_id and amount are required'}, status=400)

        existing = Payment.objects.filter(order_id=order_id).first()
        if existing:
            # Nếu payment đã thành công → trả kết quả cũ (idempotent)
            if existing.status == 'success':
                return Response(
                    {
                        'transaction_id': existing.transaction_id,
                        'status': existing.status,
                        'message': 'Thanh toán thành công',
                        'order_id': order_id,
                        'amount': existing.amount,
                    },
                    status=201,
                )
            # Nếu payment thất bại trước đó → xóa để cho phép retry
            existing.delete()

        transaction_id = f"TXN-{uuid4().hex[:16].upper()}"
        # COD always succeeds; other methods have 95% success rate for demo
        if method == 'cod':
            is_success = True
        else:
            is_success = random.random() < 0.95
        payment_status = 'success' if is_success else 'failed'

        payment = Payment.objects.create(
            order_id=order_id,
            amount=amount,
            method=method,
            transaction_id=transaction_id,
            status=payment_status,
            gateway_response={
                'simulated': True,
                'timestamp': datetime.now().isoformat(),
                'method': method,
                'success_rate': 0.9,
            },
        )
        logger.info(f"Payment {transaction_id} for order {order_id}: {payment_status}")
        return Response(
            {
                'transaction_id': transaction_id,
                'status': payment_status,
                'message': 'Thanh toán thành công' if is_success else 'Thanh toán thất bại',
                'order_id': order_id,
                'amount': amount,
            },
            status=201,
        )


class PaymentStatusView(APIView):
    def get(self, request, order_id):
        try:
            payment = Payment.objects.get(order_id=order_id)
            return Response(PaymentSerializer(payment).data)
        except Payment.DoesNotExist:
            return Response({'error': 'Payment not found'}, status=404)


class RefundView(APIView):
    def post(self, request, order_id):
        try:
            payment = Payment.objects.get(order_id=order_id)
        except Payment.DoesNotExist:
            return Response({'error': 'Payment not found'}, status=404)

        if payment.status != 'success':
            return Response({'error': 'only_success_payments_can_be_refunded'}, status=400)

        payment.status = 'refunded'
        payment.gateway_response['refunded_at'] = datetime.now().isoformat()
        payment.save()
        logger.info(f"Refund processed for order {order_id}, transaction {payment.transaction_id}")
        return Response(PaymentSerializer(payment).data)
