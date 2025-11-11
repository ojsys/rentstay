from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
import uuid


class Payment(models.Model):
    """General payment model for all transactions"""

    PAYMENT_TYPES = (
        ('rent', 'Rent Payment'),
        ('caution_fee', 'Caution Fee'),
        ('premium_listing', 'Premium Listing'),
        ('commission', 'Commission'),
        ('refund', 'Refund'),
    )

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    )

    # Transaction Details
    reference = models.CharField(max_length=100, unique=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments')
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')

    # Paystack Integration
    paystack_reference = models.CharField(max_length=200, blank=True, null=True)
    paystack_access_code = models.CharField(max_length=200, blank=True, null=True)
    authorization_url = models.URLField(blank=True, null=True)

    # Additional Info
    description = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['reference']),
            models.Index(fields=['user', 'status']),
        ]

    def __str__(self):
        return f"{self.get_payment_type_display()} - {self.reference}"

    def mark_as_paid(self):
        """Mark payment as successful"""
        self.status = 'success'
        self.paid_at = timezone.now()
        self.save()


class CautionFeePool(models.Model):
    """Investment pool for caution fees - CORE BUSINESS MODEL"""

    tenant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='caution_fees')
    rental_agreement = models.OneToOneField(
        'properties.RentalAgreement',
        on_delete=models.CASCADE,
        related_name='caution_pool'
    )
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, null=True, related_name='caution_pool')

    # Financial Details
    amount_deposited = models.DecimalField(max_digits=10, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=5.0, help_text='Annual interest rate (%)')
    interest_earned = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    # Status
    is_active = models.BooleanField(default=True)
    is_refunded = models.BooleanField(default=False)
    deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text='Deductions for damages')

    # Timestamps
    deposited_at = models.DateTimeField(auto_now_add=True)
    refund_date = models.DateTimeField(null=True, blank=True)
    refunded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-deposited_at']

    def __str__(self):
        return f"Caution Fee: {self.tenant.full_name} - ₦{self.amount_deposited}"

    def save(self, *args, **kwargs):
        # Calculate total amount (deposit + interest - deductions)
        self.total_amount = self.amount_deposited + self.interest_earned - self.deductions
        super().save(*args, **kwargs)

    def calculate_interest(self):
        """Calculate interest earned based on deposit duration"""
        if not self.is_active or self.is_refunded:
            return Decimal('0.00')

        # Calculate months held
        start_date = self.deposited_at
        end_date = timezone.now() if not self.refunded_at else self.refunded_at
        months_held = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)

        # Calculate interest (annual rate / 12 months)
        monthly_rate = self.interest_rate / 12 / 100
        self.interest_earned = self.amount_deposited * Decimal(str(monthly_rate)) * Decimal(months_held)
        self.save()

        return self.interest_earned

    def process_refund(self, deduction_amount=0):
        """Process caution fee refund"""
        if self.is_refunded:
            return False

        # Update interest
        self.calculate_interest()

        # Apply deductions
        self.deductions = Decimal(str(deduction_amount))

        # Mark as refunded
        self.is_refunded = True
        self.is_active = False
        self.refunded_at = timezone.now()
        self.save()

        # Create refund payment record
        refund_payment = Payment.objects.create(
            user=self.tenant,
            payment_type='refund',
            amount=self.total_amount,
            status='success',
            description=f'Caution fee refund for {self.rental_agreement.property.title}',
            metadata={
                'original_amount': str(self.amount_deposited),
                'interest_earned': str(self.interest_earned),
                'deductions': str(self.deductions),
            }
        )

        return refund_payment


class InvestmentSummary(models.Model):
    """Monthly summary of caution fee investment pool"""

    month = models.DateField(unique=True)
    total_pooled = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_invested = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    investment_return = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    platform_profit = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Metrics
    active_caution_fees_count = models.IntegerField(default=0)
    refunded_count = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-month']

    def __str__(self):
        return f"Investment Summary - {self.month.strftime('%B %Y')}"


class RentPayment(models.Model):
    """Track rent payments for rental agreements"""

    rental_agreement = models.ForeignKey(
        'properties.RentalAgreement',
        on_delete=models.CASCADE,
        related_name='rent_payments'
    )
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, null=True)

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    paid_date = models.DateTimeField(null=True, blank=True)
    is_paid = models.BooleanField(default=False)
    is_late = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-due_date']

    def __str__(self):
        return f"Rent: {self.rental_agreement.tenant.full_name} - {self.due_date}"

    def check_late_payment(self):
        """Check if payment is late"""
        if not self.is_paid and timezone.now().date() > self.due_date:
            self.is_late = True
            self.save()


class CommissionRecord(models.Model):
    """Track platform commissions (1.5% on rent)"""

    rental_agreement = models.ForeignKey(
        'properties.RentalAgreement',
        on_delete=models.CASCADE,
        related_name='commissions'
    )
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, null=True)

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=1.5)
    is_collected = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Commission: ₦{self.amount} from {self.rental_agreement.property.title}"
