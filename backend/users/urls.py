from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    UserRegistrationView,
    UserProfileView,
    TenantDashboardView,
    LandlordDashboardView,
    VerificationStatusView,
    VerificationSubmitView,
    VerificationDecisionView,
    VerificationRequestsAdminView,
)

app_name = 'users'

urlpatterns = [
    # Authentication
    path('auth/register/', UserRegistrationView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # User Profile
    path('auth/user/', UserProfileView.as_view(), name='user-profile'),
    path('auth/verify/status/', VerificationStatusView.as_view(), name='verify-status'),
    path('auth/verify/submit/', VerificationSubmitView.as_view(), name='verify-submit'),
    path('auth/verify/requests/<int:request_id>/decision/', VerificationDecisionView.as_view(), name='verify-decision'),
    path('auth/verify/requests/', VerificationRequestsAdminView.as_view(), name='verify-requests'),

    # Dashboards
    path('tenants/dashboard/', TenantDashboardView.as_view(), name='tenant-dashboard'),
    path('landlords/dashboard/', LandlordDashboardView.as_view(), name='landlord-dashboard'),
]
