from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from properties.serializers_location import StateListSerializer, LGASerializer
from .models import VerificationRequest

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user details"""

    full_name = serializers.ReadOnlyField()
    state = StateListSerializer(read_only=True)
    lga = LGASerializer(read_only=True)
    is_staff = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'phone_number', 'user_type', 'profile_picture',
            'date_of_birth', 'address', 'state', 'lga',
            'id_type', 'id_number', 'id_document',
            'is_verified', 'is_staff', 'created_at'
        ]
        read_only_fields = ['id', 'is_verified', 'created_at']


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""

    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = [
            'email', 'password', 'password_confirm', 'first_name',
            'last_name', 'phone_number', 'user_type'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            phone_number=validated_data.get('phone_number', ''),
            user_type=validated_data.get('user_type', 'tenant')
        )
        return user


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile"""

    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'phone_number',
            'profile_picture', 'date_of_birth', 'address',
            'state', 'lga', 'id_type', 'id_number', 'id_document'
        ]


class VerificationRequestSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = VerificationRequest
        fields = [
            'id', 'user', 'status', 'id_type', 'id_number', 'id_document', 'selfie', 'address_document',
            'notes', 'reviewed_by', 'reviewed_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['status', 'notes', 'reviewed_by', 'reviewed_at', 'created_at', 'updated_at']


class VerificationSubmitSerializer(serializers.ModelSerializer):
    class Meta:
        model = VerificationRequest
        fields = ['id_type', 'id_number', 'id_document', 'selfie', 'address_document']
