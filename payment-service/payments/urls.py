from django.urls import path

from . import views

urlpatterns = [
    path('pay/', views.PayView.as_view()),
    path('status/<int:order_id>/', views.PaymentStatusView.as_view()),
    path('refund/<int:order_id>/', views.RefundView.as_view()),
]
