from django.contrib import admin
from .models import Property, PropertyImage, RentalAgreement, MaintenanceRequest, PropertyReview
from .models_location import State, LGA


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1
    fields = ['image', 'caption', 'is_primary']


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ['title', 'landlord', 'property_type', 'state', 'lga', 'rent_amount', 'status', 'is_verified', 'created_at']
    list_filter = ['property_type', 'state', 'status', 'is_verified', 'is_premium', 'created_at']
    search_fields = ['title', 'description', 'address', 'landlord__email', 'lga__name']
    readonly_fields = ['slug', 'caution_fee', 'views_count', 'inquiries_count', 'created_at', 'updated_at']
    inlines = [PropertyImageInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('landlord', 'title', 'slug', 'description', 'property_type')
        }),
        ('Location', {
            'fields': ('address', 'state', 'lga', 'area', 'latitude', 'longitude')
        }),
        ('Pricing', {
            'fields': ('rent_amount', 'caution_fee')
        }),
        ('Property Details', {
            'fields': ('bedrooms', 'bathrooms', 'toilets', 'square_feet')
        }),
        ('Amenities', {
            'fields': ('has_parking', 'has_kitchen', 'has_water', 'has_electricity',
                      'is_furnished', 'has_security', 'has_compound')
        }),
        ('Status', {
            'fields': ('status', 'is_verified', 'is_premium', 'verified_at', 'available_from')
        }),
        ('Metrics', {
            'fields': ('views_count', 'inquiries_count', 'created_at', 'updated_at')
        }),
    )


@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    list_display = ['property', 'caption', 'is_primary', 'uploaded_at']
    list_filter = ['is_primary', 'uploaded_at']
    search_fields = ['property__title', 'caption']


@admin.register(RentalAgreement)
class RentalAgreementAdmin(admin.ModelAdmin):
    list_display = ['property', 'tenant', 'landlord', 'start_date', 'end_date', 'status', 'rent_paid', 'caution_fee_paid']
    list_filter = ['status', 'rent_paid', 'caution_fee_paid', 'created_at']
    search_fields = ['property__title', 'tenant__email', 'landlord__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(MaintenanceRequest)
class MaintenanceRequestAdmin(admin.ModelAdmin):
    list_display = ['title', 'property', 'tenant', 'priority', 'status', 'created_at']
    list_filter = ['priority', 'status', 'created_at']
    search_fields = ['title', 'description', 'property__title', 'tenant__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(PropertyReview)
class PropertyReviewAdmin(admin.ModelAdmin):
    list_display = ['property', 'tenant', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['property__title', 'tenant__email', 'comment']
    readonly_fields = ['created_at', 'updated_at']


# Location models
class LGAInline(admin.TabularInline):
    model = LGA
    extra = 0
    fields = ['name']


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'capital', 'geo_zone', 'lga_count']
    list_filter = ['geo_zone']
    search_fields = ['name', 'capital', 'code']
    inlines = [LGAInline]

    def lga_count(self, obj):
        return obj.lgas.count()
    lga_count.short_description = 'LGAs'


@admin.register(LGA)
class LGAAdmin(admin.ModelAdmin):
    list_display = ['name', 'state', 'state_geo_zone']
    list_filter = ['state__geo_zone', 'state']
    search_fields = ['name', 'state__name']

    def state_geo_zone(self, obj):
        return obj.state.geo_zone
    state_geo_zone.short_description = 'Geo Zone'
