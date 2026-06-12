from django.urls import path

from . import views

urlpatterns = [
    path('', views.CartView.as_view()),
    path('add/', views.AddToCartView.as_view()),
    path('update/', views.UpdateCartView.as_view()),
    path('remove/<int:item_id>/', views.RemoveFromCartView.as_view()),
    path('clear/', views.ClearCartView.as_view()),
    path('count/', views.CartCountView.as_view()),
]
