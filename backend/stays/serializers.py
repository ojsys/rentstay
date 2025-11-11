from rest_framework import serializers
from .models import Listing, BlockedDate, Booking, ListingImage
from properties.serializers import PropertyListSerializer
from users.serializers import UserSerializer


class ListingSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    property = PropertyListSerializer(read_only=True)
    property_id = serializers.IntegerField(write_only=True, required=False)
    images = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()

    class Meta:
        model = Listing
        fields = [
            'id', 'owner', 'property', 'property_id', 'title', 'description', 'listing_type',
            'capacity_adults', 'beds', 'bathrooms', 'nightly_rate', 'cleaning_fee', 'service_fee_rate',
            'min_nights', 'max_nights', 'instant_book', 'is_published', 'status', 'house_rules', 'allow_guest_messages',
            'primary_image', 'images', 'require_guest_verification', 'created_at', 'updated_at'
        ]
        read_only_fields = ['owner', 'is_published', 'status', 'created_at', 'updated_at']

    def create(self, validated_data):
        prop_id = validated_data.pop('property_id', None)
        listing = Listing(**validated_data)
        if prop_id:
            from properties.models import Property
            try:
                listing.property = Property.objects.get(id=prop_id)
            except Property.DoesNotExist:
                raise serializers.ValidationError({'property_id': 'Invalid property'})
        listing.owner = self.context['request'].user
        listing.save()
        return listing

    def update(self, instance, validated_data):
        prop_id = validated_data.pop('property_id', None)
        if prop_id is not None:
            from properties.models import Property
            try:
                instance.property = Property.objects.get(id=prop_id)
            except Property.DoesNotExist:
                raise serializers.ValidationError({'property_id': 'Invalid property'})
        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()
        return instance

    def get_images(self, obj):
        request = self.context.get('request')
        items = []
        for img in obj.images.all():
            try:
                url = img.image.url
                if request:
                    url = request.build_absolute_uri(url)
            except Exception:
                url = None
            items.append({'id': img.id, 'image': url, 'is_primary': img.is_primary, 'caption': img.caption, 'order': img.order, 'uploaded_at': img.uploaded_at})
        return items

    def get_primary_image(self, obj):
        request = self.context.get('request')
        img = obj.images.filter(is_primary=True).first() or obj.images.first()
        if img:
            try:
                url = img.image.url
                if request:
                    return request.build_absolute_uri(url)
                return url
            except Exception:
                return None
        return None


class BlockedDateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlockedDate
        fields = ['id', 'start_date', 'end_date', 'note']


class BookingSerializer(serializers.ModelSerializer):
    listing = ListingSerializer(read_only=True)
    listing_id = serializers.IntegerField(write_only=True)
    guest = UserSerializer(read_only=True)
    guest_full_name = serializers.CharField(required=False, allow_blank=True)
    guest_phone = serializers.CharField(required=False, allow_blank=True)
    guest_note = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'listing', 'listing_id', 'guest',
            'check_in', 'check_out', 'nights',
            'amount_subtotal', 'cleaning_fee', 'service_fee', 'amount_total',
            'status', 'guest_full_name', 'guest_phone', 'guest_note', 'created_at', 'updated_at'
        ]
        read_only_fields = ['nights', 'amount_subtotal', 'cleaning_fee', 'service_fee', 'amount_total', 'status', 'created_at', 'updated_at']


class ListingImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ListingImage
        fields = ['id', 'image', 'caption', 'is_primary', 'order', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']
