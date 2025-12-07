from django.contrib import admin
from django.utils.html import format_html
from .models import Parent, QRCodeSession

class ParentAdmin(admin.ModelAdmin):
    """
    Admin interface for Parent model
    - Displays parent and student information
    - Provides filtering and search capabilities
    - Custom admin dashboard for better visualization
    """
    list_display = [
        'father_name', 
        'mother_name', 
        'email', 
        'phone_number',
        'student_name',
        'student_class',
        'school_name',
        'student_roll_number',
        'is_active',
        'registration_date_formatted'
    ]
    
    # Search fields for quick parent lookup
    search_fields = [
        'father_name',
        'mother_name',
        'email',
        'phone_number',
        'student_name',
        'student_roll_number',
        'school_name'
    ]
    
    # Filtering options for the admin panel
    list_filter = [
        'is_active',
        'preferred_subjects',
        'student_class',
        'registration_date',
        'qr_code_used',
        'mode_of_payment'
    ]
    
    # Read-only fields that cannot be edited after creation
    readonly_fields = [
        'id',
        'registration_date',
        'qr_code_used',
        'qr_code_session_id',
        'student_roll_number' # Auto-generated
    ]
    
    # Organize fields in the admin form
    fieldsets = (
        ('Parent Information', {
            'fields': ('id', 'father_name', 'mother_name', 'occupation', 'email', 'phone_number', 'alternate_phone')
        }),
        ('Student Details', {
            'fields': ('student_name', 'student_class', 'school_name', 'last_year_marks', 'student_roll_number', 'preferred_subjects')
        }),
        ('Address', {
            'fields': ('address', 'city', 'state', 'pincode')
        }),
        ('Payment Details', {
            'fields': ('mode_of_payment', 'emi_plans')
        }),
        ('Registration Details', {
            'fields': ('is_active', 'qr_code_used', 'qr_code_session_id', 'registration_date')
        }),
    )
    
    # Allow sorting by these columns
    ordering = ['-registration_date']
    
    def registration_date_formatted(self, obj):
        """Format registration date for display"""
        return obj.registration_date.strftime("%d-%m-%Y %H:%M")
    
    registration_date_formatted.short_description = "Registration Date"
    
    actions = ['activate_parents', 'deactivate_parents', 'print_selected_parents']
    
    def activate_parents(self, request, queryset):
        """Bulk action to activate parent registrations"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} parents activated successfully.")
    
    activate_parents.short_description = "Activate selected parents"
    
    def deactivate_parents(self, request, queryset):
        """Bulk action to deactivate parent registrations"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} parents deactivated successfully.")
    
    deactivate_parents.short_description = "Deactivate selected parents"

    def print_selected_parents(self, request, queryset):
        """Action to print selected parents"""
        from django.http import HttpResponse
        from django.template.loader import render_to_string
        
        html_content = render_to_string('admin/parents/print_parents.html', {'parents': queryset})
        return HttpResponse(html_content)
    
    print_selected_parents.short_description = "Print selected parents"


class QRCodeSessionAdmin(admin.ModelAdmin):
    """
    Admin interface for QR Code Sessions
    - Manage QR codes and track registrations
    - Display QR code image
    - Monitor session expiry
    """
    list_display = [
        'session_code',
        'status_badge',
        'created_at_formatted',
        'expires_at_formatted',
        'registrations_count',
        'max_registrations'
    ]
    
    # Search by session code
    search_fields = ['session_code']
    
    # Filter by active status and expiry
    list_filter = [
        'is_active',
        'created_at',
        'expires_at'
    ]
    
    # Read-only fields
    readonly_fields = [
        'id',
        'created_at',
        'qr_code_image_preview',
        'is_expired'
    ]
    
    # Organize fields in the form
    fieldsets = (
        ('QR Code Session', {
            'fields': ('id', 'session_code', 'qr_code_image', 'qr_code_image_preview')
        }),
        ('Session Configuration', {
            'fields': ('is_active', 'created_at', 'expires_at', 'is_expired')
        }),
        ('Registration Tracking', {
            'fields': ('registrations_count', 'max_registrations')
        }),
    )
    
    def status_badge(self, obj):
        """Display status as a colored badge"""
        if obj.is_expired():
            color = 'red'
            status = 'Expired'
        elif not obj.is_active:
            color = 'orange'
            status = 'Inactive'
        else:
            color = 'green'
            status = 'Active'
        
        return format_html(
            '<span style="color: white; background-color: {}; padding: 5px 10px; border-radius: 3px;">{}</span>',
            color,
            status
        )
    
    status_badge.short_description = "Status"
    
    def created_at_formatted(self, obj):
        """Format creation date"""
        return obj.created_at.strftime("%d-%m-%Y %H:%M")
    
    created_at_formatted.short_description = "Created At"
    
    def expires_at_formatted(self, obj):
        """Format expiry date"""
        return obj.expires_at.strftime("%d-%m-%Y %H:%M")
    
    expires_at_formatted.short_description = "Expires At"
    
    def qr_code_image_preview(self, obj):
        """Display QR code image preview"""
        if obj.qr_code_image:
            return format_html(
                '<img src="{}" width="200" height="200" />',
                obj.qr_code_image.url
            )
        return "No QR code image"
    
    qr_code_image_preview.short_description = "QR Code Preview"
    
    def is_expired(self, obj):
        """Check if QR code has expired"""
        return obj.is_expired()
    
    is_expired.short_description = "Is Expired?"


# Register models with admin
admin.site.register(Parent, ParentAdmin)
admin.site.register(QRCodeSession, QRCodeSessionAdmin)
