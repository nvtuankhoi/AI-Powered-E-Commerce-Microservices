from django.urls import path

from . import views

urlpatterns = [
    path('', views.AdminShipmentListView.as_view()),
    path('create/', views.CreateShipmentView.as_view()),
    path('status/<int:order_id>/', views.ShipmentStatusView.as_view()),
    path('<int:pk>/update/', views.UpdateShipmentView.as_view()),
]
