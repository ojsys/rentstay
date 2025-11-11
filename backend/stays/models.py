from django.db import models
from django.conf import settings


class Listing(models.Model):
    LISTING_TYPES = (
        ('entire', 'Entire place'),
        ('private_room', 'Private room'),
        ('shared_room', 'Shared room'),
    )

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='stay_listings')
    property = models.ForeignKey('properties.Property', on_delete=models.SET_NULL, null=True, blank=True, related_name='stay_listings')

    title = models.CharField(max_length=200)
    description = models.TextField()
    listing_type = models.CharField(max_length=20, choices=LISTING_TYPES, default='entire')

    capacity_adults = models.IntegerField(default=1)
    beds = models.IntegerField(default=1)
    bathrooms = models.DecimalField(max_digits=3, decimal_places=1, default=1)

    nightly_rate = models.DecimalField(max_digits=10, decimal_places=2)
    cleaning_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_fee_rate = models.DecimalField(max_digits=5, decimal_places=2, default=5.0, help_text='Platform fee %')

    min_nights = models.IntegerField(default=1)
    max_nights = models.IntegerField(default=30)
    instant_book = models.BooleanField(default=True)

    is_published = models.BooleanField(default=False)
    status = models.CharField(max_length=20, default='draft')

    house_rules = models.TextField(blank=True)
    allow_guest_messages = models.BooleanField(default=True)
    require_guest_verification = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Stay: {self.title} ({self.get_listing_type_display()})"


class BlockedDate(models.Model):
    """Host blocked dates for a listing (unavailable)."""
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='blocked_dates')
    start_date = models.DateField()
    end_date = models.DateField()
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['start_date']

    def __str__(self):
        return f"Blocked {self.start_date} - {self.end_date} ({self.listing.title})"


class Booking(models.Model):
    STATUS = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('confirmed', 'Confirmed'),
        ('cancelled_guest', 'Cancelled by guest'),
        ('cancelled_host', 'Cancelled by host'),
        ('completed', 'Completed'),
        ('expired', 'Expired'),
        ('failed', 'Failed'),
    )

    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='bookings')
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='stay_bookings')
    check_in = models.DateField()
    check_out = models.DateField()
    nights = models.IntegerField()

    amount_subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    cleaning_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    amount_total = models.DecimalField(max_digits=10, decimal_places=2)

    payment = models.ForeignKey('payments.Payment', on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='pending')

    # Guest details (collected before approval/payment)
    guest_full_name = models.CharField(max_length=100, blank=True)
    guest_phone = models.CharField(max_length=20, blank=True)
    guest_note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['listing', 'status']),
            models.Index(fields=['guest', 'status']),
        ]

    def __str__(self):
        return f"Booking {self.id}: {self.listing.title} for {self.guest.full_name} ({self.status})"


class ListingImage(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='stay_images/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_primary', 'order', '-uploaded_at']

    def __str__(self):
        return f"Image for {self.listing.title}"
