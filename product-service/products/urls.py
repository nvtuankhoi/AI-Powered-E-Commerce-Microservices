from django.urls import path

from . import views

urlpatterns = [
    path('', views.ProductListCreateView.as_view()),
    path('wishlist/', views.WishlistListView.as_view()),
    path('wishlist/toggle/', views.WishlistToggleView.as_view()),
    path('<int:pk>/', views.ProductDetailView.as_view()),
    path('<int:pk>/similar/', views.SimilarProductsView.as_view()),
    path('<int:pk>/reviews/', views.ReviewCreateView.as_view()),
    path('bulk-import/', views.BulkImportView.as_view()),
]
