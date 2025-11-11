from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.text import slugify
from .models_location import State, LGA


class Property(models.Model):
    """Model for rental properties"""

    PROPERTY_TYPES = (
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('duplex', 'Duplex'),
        ('room', 'Single Room'),
        ('self_contain', 'Self Contain'),
        ('flat', 'Flat'),
        ('bungalow', 'Bungalow'),
    )

    STATUS_CHOICES = (
        ('available', 'Available'),
        ('rented', 'Rented'),
        ('pending', 'Pending'),
        ('maintenance', 'Under Maintenance'),
    )

    # Basic Information
    landlord = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='properties')
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    description = models.TextField()
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPES)

    # Location
    address = models.TextField()
    state = models.ForeignKey(State, on_delete=models.PROTECT, related_name='properties', null=True, blank=True)
    lga = models.ForeignKey(LGA, on_delete=models.PROTECT, related_name='properties', null=True, blank=True)
    area = models.CharField(max_length=100, help_text='Neighborhood/Area name')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    # Pricing
    rent_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    caution_fee = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    # Property Details
    bedrooms = models.IntegerField(validators=[MinValueValidator(0)])
    bathrooms = models.IntegerField(validators=[MinValueValidator(0)])
    toilets = models.IntegerField(validators=[MinValueValidator(0)], default=0)
    square_feet = models.IntegerField(null=True, blank=True)

    # Amenities
    has_parking = models.BooleanField(default=False)
    has_kitchen = models.BooleanField(default=False)
    has_water = models.BooleanField(default=False)
    has_electricity = models.BooleanField(default=False)
    is_furnished = models.BooleanField(default=False)
    has_security = models.BooleanField(default=False)
    has_compound = models.BooleanField(default=False)

    # Status and Verification
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    is_verified = models.BooleanField(default=False)
    is_premium = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)

    # Metrics
    views_count = models.IntegerField(default=0)
    inquiries_count = models.IntegerField(default=0)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    available_from = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name_plural = 'Properties'
        ordering = ['-created_at', '-is_premium']
        indexes = [
            models.Index(fields=['state', 'status']),
            models.Index(fields=['property_type', 'status']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.area}, {self.lga.name}"

    def save(self, *args, **kwargs):
        # Auto-generate slug
        if not self.slug:
            self.slug = slugify(f"{self.title}-{self.area}")

        # Auto-calculate caution fee (10% of rent)
        if self.rent_amount:
            caution_fee_percentage = getattr(settings, 'CAUTION_FEE_PERCENTAGE', 10)
            self.caution_fee = (self.rent_amount * caution_fee_percentage) / 100

        super().save(*args, **kwargs)

    @property
    def total_amount(self):
        """Total amount to move in (rent + caution fee)"""
        return self.rent_amount + self.caution_fee


class PropertyImage(models.Model):
    """Images for properties"""

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='property_images/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_primary', 'order', 'uploaded_at']

    def __str__(self):
        return f"Image for {self.property.title}"


class RentalAgreement(models.Model):
    """Rental agreements between landlords and tenants"""

    STATUS_CHOICES = (
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('terminated', 'Terminated'),
    )

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='agreements')
    tenant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rental_agreements')
    landlord = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tenant_agreements')

    # Agreement Details
    rent_amount = models.DecimalField(max_digits=10, decimal_places=2)
    caution_fee = models.DecimalField(max_digits=10, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='active')

    # Payment Status
    rent_paid = models.BooleanField(default=False)
    caution_fee_paid = models.BooleanField(default=False)
    caution_fee_refunded = models.BooleanField(default=False)

    # Document
    custom_document = models.FileField(upload_to='agreements/', blank=True, null=True, help_text='Optional uploaded agreement document (PDF)')
    use_custom_document = models.BooleanField(default=True, help_text='If true and custom_document exists, prefer it over default text')

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Agreement: {self.tenant.full_name} - {self.property.title}"


class LandlordAgreementTemplate(models.Model):
    """Reusable default agreement template per landlord (text with placeholders)."""

    landlord = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='agreement_template'
    )
    body = models.TextField(help_text='Template text supporting placeholders like {{landlord}}, {{tenant}}, {{address}}, {{start_date}}, {{end_date}}, {{rent_amount}}, {{caution_fee}}')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"Agreement Template for {getattr(self.landlord, 'full_name', 'Landlord')}"


class MaintenanceRequest(models.Model):
    """Maintenance requests from tenants"""

    PRIORITY_CHOICES = (
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    )

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='maintenance_requests')
    tenant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='maintenance_requests')
    title = models.CharField(max_length=200)
    description = models.TextField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')

    # Images
    image = models.ImageField(upload_to='maintenance_requests/', blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.property.title}"


class PropertyReview(models.Model):
    """Reviews for properties from tenants"""

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='reviews')
    tenant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='property_reviews')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['property', 'tenant']

    def __str__(self):
        return f"Review by {self.tenant.full_name} for {self.property.title}"


class PropertyDailyStat(models.Model):
    """Daily aggregated views/inquiries for a property"""

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='daily_stats')
    date = models.DateField()
    views = models.IntegerField(default=0)
    inquiries = models.IntegerField(default=0)

    class Meta:
        unique_together = ('property', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.property.title} - {self.date}: V{self.views}/I{self.inquiries}"


class RentalApplication(models.Model):
    """Applications from tenants to rent a property"""

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='applications')
    tenant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rental_applications')
    landlord = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_applications')

    message = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    response_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = [('property', 'tenant')]

    def __str__(self):
        return f"Application: {self.tenant.full_name} -> {self.property.title} ({self.status})"


class PropertyVisit(models.Model):
    """Scheduled viewing visits for a property"""

    STATUS_CHOICES = (
        ('requested', 'Requested'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    )

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='visits')
    tenant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='property_visits')
    landlord = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_visits')

    scheduled_at = models.DateTimeField(help_text='Requested or approved visit date/time')
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='requested')
    note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-scheduled_at']
        indexes = [
            models.Index(fields=['property', 'status']),
            models.Index(fields=['landlord', 'status']),
            models.Index(fields=['tenant', 'status']),
        ]

    def __str__(self):
        return f"Visit: {self.property.title} - {self.tenant.full_name} on {self.scheduled_at} ({self.status})"


class PropertyViewEvent(models.Model):
    """Track individual property view events to compute actual views.

    We record minimal fingerprint info to de-duplicate within a time window.
    """

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='view_events')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='property_view_events')
    session_key = models.CharField(max_length=40, blank=True, default='')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True, default='')
    viewed_at = models.DateTimeField(auto_now_add=True)
    date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-viewed_at']
        indexes = [
            models.Index(fields=['property', 'date']),
            models.Index(fields=['property', 'user']),
            models.Index(fields=['ip_address']),
        ]

    def __str__(self):
        who = getattr(self.user, 'email', None) or self.ip_address or 'anon'
        return f"View: {self.property.title} by {who} @ {self.viewed_at}"
