from rest_framework import serializers
from .models import Parent, QRCodeSession

class ParentSerializer(serializers.ModelSerializer):
    """
    Serializer for Parent model
    - Converts Parent model instances to/from JSON
    - Validates parent registration data
    """
    full_name = serializers.SerializerMethodField()
    full_address = serializers.SerializerMethodField()
    
    class Meta:
        model = Parent
        fields = [
            'id',
            'father_name',
            'mother_name',
            'full_name',
            'email',
            'phone_number',
            'alternate_phone',
            'occupation',
            'student_name',
            'student_class',
            'school_name',
            'last_year_marks',
            'student_roll_number',
            'address',
            'city',
            'state',
            'pincode',
            'full_address',
            'preferred_subjects',
            'mode_of_payment',
            'emi_plans',
            'is_active',
            'registration_date',
            'qr_code_used',
            'qr_code_session_id'
        ]
        read_only_fields = [
            'id',
            'registration_date',
            'full_name',
            'full_address',
            'student_roll_number' # Auto-generated
        ]
    
    def get_full_name(self, obj):
        """Return combined full name"""
        return obj.full_name()
    
    def get_full_address(self, obj):
        """Return combined full address"""
        return obj.full_address()
    
    def validate_email(self, value):
        """Validate email is unique"""
        if Parent.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email is already registered.")
        return value
    
    def validate_phone_number(self, value):
        """Validate phone number is unique"""
        if Parent.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("This phone number is already registered.")
        return value
    
    def validate_student_roll_number(self, value):
        """Validate student roll number is unique"""
        if Parent.objects.filter(student_roll_number=value).exists():
            raise serializers.ValidationError("This student roll number is already registered.")
        return value


class QRCodeSessionSerializer(serializers.ModelSerializer):
    """
    Serializer for QR Code Session model
    - Manages QR code session data
    - Tracks registration counts
    """
    is_expired = serializers.SerializerMethodField()
    is_registration_limit_reached = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = QRCodeSession
        fields = [
            'id',
            'session_code',
            'qr_code_image',
            'is_active',
            'created_at',
            'expires_at',
            'is_expired',
            'registrations_count',
            'max_registrations',
            'is_registration_limit_reached',
            'status'
        ]
        read_only_fields = [
            'id',
            'created_at',
            'is_expired',
            'is_registration_limit_reached'
        ]
    
    def get_is_expired(self, obj):
        """Check if session is expired"""
        return obj.is_expired()
    
    def get_is_registration_limit_reached(self, obj):
        """Check if registration limit is reached"""
        return obj.is_registration_limit_reached()
    
    def get_status(self, obj):
        """Get current status of QR code"""
        if obj.is_expired():
            return "expired"
        elif obj.is_registration_limit_reached():
            return "limit_reached"
        elif not obj.is_active:
            return "inactive"
        else:
            return "active"
