import csv
import json
from datetime import datetime, time

from django.db.models import Count
from django.http import StreamingHttpResponse
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from drf_spectacular.utils import OpenApiResponse, OpenApiTypes, extend_schema
from rest_framework import generics, serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Interaction, UserBehaviorSummary
from .serializers import (
    InteractionCreateSerializer,
    InteractionSerializer,
    UserBehaviorSummarySerializer,
)


def _parse_datetime_bound(value, param_name):
    parsed_datetime = parse_datetime(value)
    if parsed_datetime is not None:
        if timezone.is_naive(parsed_datetime):
            parsed_datetime = timezone.make_aware(parsed_datetime, timezone.get_current_timezone())
        return parsed_datetime

    parsed_date = parse_date(value)
    if parsed_date is not None:
        bound_time = time.max if param_name == 'to' else time.min
        combined = datetime.combine(parsed_date, bound_time)
        return timezone.make_aware(combined, timezone.get_current_timezone())

    raise serializers.ValidationError({param_name: 'Use ISO 8601 datetime or YYYY-MM-DD.'})


class TopProductSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    total = serializers.IntegerField()


class InteractionCreateListView(generics.ListCreateAPIView):
    queryset = Interaction.objects.all().order_by('-timestamp')
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return InteractionCreateSerializer
        return InteractionSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        user_id = self.request.query_params.get('user_id')
        action = self.request.query_params.get('action')
        from_value = self.request.query_params.get('from')
        to_value = self.request.query_params.get('to')

        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if action:
            queryset = queryset.filter(action=action)
        if from_value:
            queryset = queryset.filter(timestamp__gte=_parse_datetime_bound(from_value, 'from'))
        if to_value:
            queryset = queryset.filter(timestamp__lte=_parse_datetime_bound(to_value, 'to'))

        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        interaction = serializer.save()
        output_serializer = InteractionSerializer(interaction)
        headers = self.get_success_headers(output_serializer.data)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class UserBehaviorSummaryView(generics.ListAPIView):
    serializer_class = UserBehaviorSummarySerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return UserBehaviorSummary.objects.filter(user_id=self.kwargs['user_id']).order_by('-weight')


@extend_schema(responses=TopProductSerializer(many=True))
class TopProductsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        top_products = (
            Interaction.objects.exclude(product_id__isnull=True)
            .values('product_id')
            .annotate(total=Count('id'))
            .order_by('-total', 'product_id')[:20]
        )
        return Response(list(top_products))


class Echo:
    def write(self, value):
        return value


@extend_schema(responses={200: OpenApiResponse(response=OpenApiTypes.BINARY, description='CSV export of all interactions.')})
class ExportCSVView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        queryset = Interaction.objects.all().order_by('timestamp').iterator(chunk_size=1000)
        writer = csv.writer(Echo())

        def row_iterator():
            yield writer.writerow([
                'user_id',
                'product_id',
                'action',
                'timestamp',
                'session_id',
                'query',
                'metadata_json',
            ])
            for interaction in queryset:
                yield writer.writerow([
                    interaction.user_id,
                    interaction.product_id,
                    interaction.action,
                    interaction.timestamp.isoformat(),
                    interaction.session_id,
                    interaction.query,
                    json.dumps(interaction.metadata, ensure_ascii=False),
                ])

        response = StreamingHttpResponse(row_iterator(), content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="interactions_export.csv"'
        return response
