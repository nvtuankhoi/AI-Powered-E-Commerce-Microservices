from django.urls import path

from . import views

urlpatterns = [
    path('create/', views.CreateOrderView.as_view()),
    path('stats/', views.OrderStatsView.as_view()),       # Admin Dashboard chart
    path('', views.OrderListView.as_view()),
    path('<int:pk>/', views.OrderDetailView.as_view()),
    path('<int:pk>/status/', views.UpdateOrderStatusView.as_view()),
    path('<int:pk>/cancel/', views.CancelOrderView.as_view()),
    path('internal/update-status/', views.InternalUpdateOrderStatusView.as_view()),
]

