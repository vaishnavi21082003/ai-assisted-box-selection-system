from django.urls import path

from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("orders/", views.OrderCreateView.as_view(), name="order_create"),
    path("recommendation/", views.BoxRecommendationView.as_view(), name="box_recommendation"),
]
