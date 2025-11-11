from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ListingViewSet, BookingViewSet

router = DefaultRouter()
router.register(r'stays/listings', ListingViewSet, basename='stay-listing')
router.register(r'stays/bookings', BookingViewSet, basename='stay-booking')

urlpatterns = [
    path('', include(router.urls)),
]

