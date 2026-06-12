from django.urls import path

from . import views

urlpatterns = [
    path('', views.InteractionCreateListView.as_view()),
    path('summary/<int:user_id>/', views.UserBehaviorSummaryView.as_view()),
    path('top-products/', views.TopProductsView.as_view()),
    path('export/', views.ExportCSVView.as_view()),
]
