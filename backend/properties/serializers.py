from rest_framework import serializers
from .models import Property, PropertyImage, RentalAgreement, MaintenanceRequest, PropertyReview, RentalApplication, LandlordAgreementTemplate, PropertyVisit
from users.serializers import UserSerializer
from .serializers_location import StateListSerializer, LGASerializer


class PropertyImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyImage
        fields = ['id', 'image', 'caption', 'is_primary', 'order', 'uploaded_at']
        read_only_fields = ['uploaded_at']


class PropertySerializer(serializers.ModelSerializer):
    landlord = UserSerializer(read_only=True)
    images = PropertyImageSerializer(many=True, read_only=True)
    total_amount = serializers.ReadOnlyField()
    state = StateListSerializer(read_only=True)
    lga = LGASerializer(read_only=True)
    state_id = serializers.IntegerField(write_only=True, required=True)
    lga_id = serializers.IntegerField(write_only=True, required=True)
    primary_image = serializers.SerializerMethodField()

    class Meta:
        model = Property
        fields = [
            'id', 'landlord', 'title', 'slug', 'description', 'property_type',
            'address', 'state', 'lga', 'state_id', 'lga_id', 'area', 'latitude', 'longitude',
            'rent_amount', 'caution_fee', 'total_amount',
            'bedrooms', 'bathrooms', 'toilets', 'square_feet',
            'has_parking', 'has_kitchen', 'has_water', 'has_electricity',
            'is_furnished', 'has_security', 'has_compound',
            'status', 'is_verified', 'is_premium', 'verified_at',
            'views_count', 'inquiries_count', 'primary_image', 'images',
            'created_at', 'updated_at', 'available_from'
        ]
        read_only_fields = ['slug', 'caution_fee', 'landlord', 'is_verified', 'verified_at', 'views_count', 'inquiries_count']

    def get_primary_image(self, obj):
        request = self.context.get('request')
        primary = obj.images.filter(is_primary=True).first()
        if not primary:
            primary = obj.images.first()
        if primary and getattr(primary, 'image', None):
            try:
                url = primary.image.url
                if request:
                    return request.build_absolute_uri(url)
                return url
            except Exception:
                return None
        return None

    def create(self, validated_data):
        from .models_location import State, LGA
        state_id = validated_data.pop('state_id')
        lga_id = validated_data.pop('lga_id')
        try:
            state = State.objects.get(id=state_id)
            lga = LGA.objects.get(id=lga_id)
        except (State.DoesNotExist, LGA.DoesNotExist):
            raise serializers.ValidationError({'state_id': 'Invalid state or LGA'})
        prop = Property(**validated_data)
        prop.state = state
        prop.lga = lga
        prop.save()
        return prop

    def update(self, instance, validated_data):
        from .models_location import State, LGA
        state_id = validated_data.pop('state_id', None)
        lga_id = validated_data.pop('lga_id', None)
        if state_id:
            try:
                instance.state = State.objects.get(id=state_id)
            except State.DoesNotExist:
                raise serializers.ValidationError({'state_id': 'Invalid state'})
        if lga_id:
            try:
                instance.lga = LGA.objects.get(id=lga_id)
            except LGA.DoesNotExist:
                raise serializers.ValidationError({'lga_id': 'Invalid LGA'})
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class PropertyListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for property listings"""
    landlord_name = serializers.CharField(source='landlord.full_name', read_only=True)
    primary_image = serializers.SerializerMethodField()
    lga_name = serializers.CharField(source='lga.name', read_only=True)
    state_name = serializers.CharField(source='state.name', read_only=True)

    class Meta:
        model = Property
        fields = [
            'id', 'title', 'slug', 'property_type', 'area', 'lga_name', 'state_name', 'status',
            'rent_amount', 'caution_fee', 'bedrooms', 'bathrooms',
            'is_verified', 'is_premium', 'landlord_name', 'primary_image',
            'created_at'
        ]

    def get_primary_image(self, obj):
        primary = obj.images.filter(is_primary=True).first()
        if primary:
            return self.context['request'].build_absolute_uri(primary.image.url) if primary.image else None
        return None


class RentalAgreementSerializer(serializers.ModelSerializer):
    property = PropertyListSerializer(read_only=True)
    tenant = UserSerializer(read_only=True)
    landlord = UserSerializer(read_only=True)
    property_id = serializers.IntegerField(write_only=True)
    custom_document = serializers.FileField(read_only=True)
    has_custom_document = serializers.SerializerMethodField()
    default_text = serializers.SerializerMethodField()

    class Meta:
        model = RentalAgreement
        fields = [
            'id', 'property', 'property_id', 'tenant', 'landlord',
            'rent_amount', 'caution_fee', 'start_date', 'end_date', 'status',
            'rent_paid', 'caution_fee_paid', 'caution_fee_refunded',
            'custom_document', 'has_custom_document', 'default_text', 'use_custom_document',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['tenant', 'landlord', 'created_at']

    def get_has_custom_document(self, obj):
        return bool(getattr(obj, 'custom_document', None))

    def get_default_text(self, obj):
        # Prefer landlord-provided template if available; else fallback to system default.
        data = {
            'tenant': f"{obj.tenant.first_name} {obj.tenant.last_name}".strip() or obj.tenant.email,
            'landlord': f"{obj.landlord.first_name} {obj.landlord.last_name}".strip() or obj.landlord.email,
            'address': obj.property.address,
            'start_date': obj.start_date.strftime('%Y-%m-%d'),
            'end_date': obj.end_date.strftime('%Y-%m-%d'),
            'rent_amount': f"₦{obj.rent_amount}",
            'caution_fee': f"₦{obj.caution_fee}",
        }

        # Try landlord template
        tpl = getattr(obj.landlord, 'agreement_template', None)
        if tpl and getattr(tpl, 'body', None):
            text = tpl.body
            for k, v in data.items():
                text = text.replace(f"{{{{{k}}}}}", str(v))
            return text

        # Fallback system default text (plain text for downloads/printing)
        return (
            "RESIDENTIAL TENANCY AGREEMENT\n\n"
            "Disclaimer: This template is provided for convenience and is not legal advice. Consult a lawyer for your specific needs.\n\n"
            "1. PARTIES AND PREMISES\n"
            f"Landlord: {data['landlord']}\n"
            f"Tenant: {data['tenant']}\n"
            f"Premises: {data['address']}\n\n"
            "2. TERM\n"
            f"Commencement: {data['start_date']}  •  Expiry: {data['end_date']}\n\n"
            "3. RENT AND PAYMENT\n"
            f"Rent Amount: {data['rent_amount']} (payable in advance on or before the first day of each rental period).\n"
            "Payment Method: Electronically via the platform or other agreed method. Late payments may attract reasonable fees/interest as permitted by law.\n\n"
            "4. CAUTION FEE (SECURITY DEPOSIT)\n"
            f"Caution Fee: {data['caution_fee']} (held against unpaid rent, utilities, damages beyond fair wear and tear, missing items, or cleaning). Any balance is refundable after move-out and inspection.\n\n"
            "5. UTILITIES AND SERVICES\n"
            "Unless otherwise agreed in writing, Tenant pays for utilities consumed (e.g., electricity, water, gas, internet) and keeps proof of payment.\n\n"
            "6. USE AND OCCUPANCY\n"
            "Private residential use only by Tenant and immediate household. No unlawful, hazardous, or nuisance activities. Comply with house rules and laws. No subletting/assignment without Landlord’s written consent.\n\n"
            "7. MAINTENANCE, REPAIRS, AND ALTERATIONS\n"
            "Tenant keeps the Premises clean, uses fixtures reasonably, promptly reports faults, and pays for damage caused by misuse or negligence.\n"
            "Landlord maintains structural and essential services and completes non-tenant-caused repairs within a reasonable time, subject to access.\n"
            "No alterations/additions/installations without Landlord’s prior written consent. Approved works become Landlord’s property unless agreed otherwise.\n\n"
            "8. ACCESS\n"
            "Landlord/agents may enter upon reasonable notice to inspect, repair, or show the Premises, except in emergencies where immediate access is allowed.\n\n"
            "9. INSURANCE AND RISK\n"
            "Tenant is encouraged to insure personal belongings. Landlord is not responsible for loss/damage to Tenant’s property unless due to Landlord’s negligence or willful misconduct.\n\n"
            "10. DEFAULTS AND REMEDIES\n"
            "Material breach (including non-payment) after any required legal notice may permit termination and recovery of possession in accordance with law. Parties may pursue legal remedies and reasonable costs where permitted.\n\n"
            "11. HANDOVER AND CONDITION\n"
            "At end of Term, Tenant vacates, returns keys, and hands over Premises in substantially the same condition (fair wear and tear excepted). Lawful deductions may be made from the caution fee for damages or arrears.\n\n"
            "12. NOTICES\n"
            "Notices are in writing and may be delivered by hand, email, recognized courier, or via the platform where permitted.\n\n"
            "13. GOVERNING LAW AND DISPUTE RESOLUTION\n"
            "Governed by the laws of the Federal Republic of Nigeria. Parties shall attempt amicable settlement; failing which, they may use mediation or the courts with jurisdiction over the Premises.\n\n"
            "14. GENERAL\n"
            "Entire Agreement; Severability; No Waiver; Counterparts/Electronic Signatures.\n\n"
            f"SIGNED: Landlord: {data['landlord']}    Tenant: {data['tenant']}\n"
        )


class LandlordAgreementTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LandlordAgreementTemplate
        fields = ['body', 'updated_at']
        read_only_fields = ['updated_at']


class MaintenanceRequestSerializer(serializers.ModelSerializer):
    property = PropertyListSerializer(read_only=True)
    tenant = UserSerializer(read_only=True)
    property_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = MaintenanceRequest
        fields = [
            'id', 'property', 'property_id', 'tenant', 'title', 'description',
            'priority', 'status', 'image', 'created_at', 'updated_at', 'completed_at'
        ]
        read_only_fields = ['tenant', 'created_at']


class PropertyReviewSerializer(serializers.ModelSerializer):
    tenant = UserSerializer(read_only=True)
    property_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = PropertyReview
        fields = ['id', 'property_id', 'tenant', 'rating', 'comment', 'created_at', 'updated_at']
        read_only_fields = ['tenant', 'created_at']

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5")
        return value


class RentalApplicationSerializer(serializers.ModelSerializer):
    property = PropertyListSerializer(read_only=True)
    property_id = serializers.IntegerField(write_only=True)
    tenant = UserSerializer(read_only=True)
    landlord = UserSerializer(read_only=True)

    class Meta:
        model = RentalApplication
        fields = [
            'id', 'property', 'property_id', 'tenant', 'landlord',
            'message', 'status', 'response_message', 'created_at', 'updated_at'
        ]
        read_only_fields = ['tenant', 'landlord', 'status', 'response_message', 'created_at', 'updated_at']


class PropertyVisitSerializer(serializers.ModelSerializer):
    property = PropertyListSerializer(read_only=True)
    property_id = serializers.IntegerField(write_only=True)
    tenant = UserSerializer(read_only=True)
    landlord = UserSerializer(read_only=True)

    class Meta:
        model = PropertyVisit
        fields = [
            'id', 'property', 'property_id', 'tenant', 'landlord',
            'scheduled_at', 'status', 'note', 'created_at', 'updated_at'
        ]
        read_only_fields = ['tenant', 'landlord', 'status', 'created_at', 'updated_at']

    def create(self, validated_data):
        from .models import Property
        request = self.context.get('request')
        prop_id = validated_data.pop('property_id')
        try:
            prop = Property.objects.get(id=prop_id)
        except Property.DoesNotExist:
            raise serializers.ValidationError({'property_id': 'Invalid property'})
        visit = PropertyVisit(
            property=prop,
            tenant=request.user,
            landlord=prop.landlord,
            **validated_data
        )
        visit.status = 'requested'
        visit.save()
        return visit
