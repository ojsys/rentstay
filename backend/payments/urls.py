from django.urls import path
from .views import InitializePaymentView, VerifyPaymentView, PaymentHistoryView, CautionFeeStatusView, RentPaymentsByAgreementView

app_name = 'payments'

urlpatterns = [
    path('payments/initialize/', InitializePaymentView.as_view(), name='initialize'),
    path('payments/verify/<str:reference>/', VerifyPaymentView.as_view(), name='verify'),
    path('payments/history/', PaymentHistoryView.as_view(), name='history'),
    path('payments/caution-fee/<int:agreement_id>/', CautionFeeStatusView.as_view(), name='caution-fee-status'),
    path('rentals/payments/<int:agreement_id>/', RentPaymentsByAgreementView.as_view(), name='rent-payments-agreement'),
]
