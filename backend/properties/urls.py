from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PropertyViewSet, RentalAgreementViewSet, MaintenanceRequestViewSet, PropertyReviewViewSet, RentalApplicationViewSet, AgreementTemplateView, PropertyVisitViewSet
from .views_location import StateViewSet, LGAViewSet, ReverseGeocodeView

router = DefaultRouter()
router.register(r'properties', PropertyViewSet, basename='property')
router.register(r'agreements', RentalAgreementViewSet, basename='agreement')
router.register(r'maintenance', MaintenanceRequestViewSet, basename='maintenance')
router.register(r'reviews', PropertyReviewViewSet, basename='review')
router.register(r'applications', RentalApplicationViewSet, basename='application')
router.register(r'visits', PropertyVisitViewSet, basename='visit')
router.register(r'states', StateViewSet, basename='state')
router.register(r'lgas', LGAViewSet, basename='lga')

urlpatterns = [
    # Place specific paths before router include to avoid conflicts
    path('agreements/template/', AgreementTemplateView.as_view(), name='agreement-template'),
    path('geocode/reverse/', ReverseGeocodeView.as_view(), name='reverse-geocode'),
    path('', include(router.urls)),
]
