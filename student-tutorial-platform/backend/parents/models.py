from django.db import models
from django.core.validators import RegexValidator
import uuid

# Phone number validator for Indian numbers
phone_validator = RegexValidator(
    regex=r'^[6-9]\d{9}$',
    message='Phone number must be a valid 10-digit Indian number',
    code='invalid_phone'
)

class Parent(models.Model):
    """
    Model to store Parent/Guardian information
    - Stores detailed parent information after QR code registration
    - Linked to student for tutorial platform
    """
    # Unique identifier for each parent
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Parent personal information
    father_name = models.CharField(max_length=100, help_text="Father's full name", default="")
    mother_name = models.CharField(max_length=100, help_text="Mother's full name", default="")
    
    email = models.EmailField(unique=True, help_text="Parent's email address")
    phone_number = models.CharField(
        max_length=10,
        validators=[phone_validator],
        unique=True,
        help_text="Parent's phone number (10 digits)"
    )
    alternate_phone = models.CharField(
        max_length=10,
        validators=[phone_validator],
        blank=True,
        null=True,
        help_text="Alternate phone number (optional)"
    )
    occupation = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Parent's occupation"
    )
    
    # Student information
    student_name = models.CharField(max_length=150, help_text="Name of the student")
    student_class = models.CharField(
        max_length=50,
        help_text="Class/Grade of the student"
    )
    school_name = models.CharField(max_length=200, help_text="School name", default="")
    last_year_marks = models.CharField(max_length=50, help_text="Marks/Grade from last year", default="")
    
    student_roll_number = models.CharField(
        max_length=50,
        unique=True,
        blank=True, # Auto-generated
        help_text="Student's unique roll number"
    )
    
    # Additional information
    address = models.TextField(help_text="Residential address")
    city = models.CharField(max_length=100, help_text="City name")
    state = models.CharField(max_length=100, help_text="State name")
    pincode = models.CharField(
        max_length=6,
        validators=[RegexValidator(regex=r'^\d{6}$', message='Pincode must be 6 digits')]
    )
    
    # Subject preferences (for tutorial planning)
    SUBJECT_CHOICES = [
        ('MATH', 'Mathematics'),
        ('SCIENCE', 'Science'),
        ('ENGLISH', 'English'),
        ('HINDI', 'Hindi'),
        ('SOCIAL_STUDIES', 'Social Studies'),
        ('MULTIPLE', 'Multiple Subjects'),
    ]
    preferred_subjects = models.CharField(
        max_length=50,
        choices=SUBJECT_CHOICES,
        help_text="Parent's preferred subjects for tutoring"
    )
    
    # Payment Information
    PAYMENT_MODES = [
        ('CASH', 'Cash'),
        ('ONLINE', 'Online'),
        ('CHEQUE', 'Cheque'),
        ('EMI', 'EMI'),
    ]
    mode_of_payment = models.CharField(
        max_length=20,
        choices=PAYMENT_MODES,
        default='CASH',
        help_text="Mode of payment"
    )
    emi_plans = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="EMI Plan details if applicable"
    )
    
    # Registration tracking
    registration_date = models.DateTimeField(
        auto_now_add=True,
        help_text="Date and time of registration"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Is this parent's registration active?"
    )
    
    # QR code tracking
    qr_code_used = models.BooleanField(
        default=False,
        help_text="Was registered via QR code?"
    )
    qr_code_session_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="ID of the QR code session used"
    )
    
    class Meta:
        ordering = ['-registration_date']
        verbose_name_plural = "Parents"
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['student_roll_number']),
        ]
        # Ensure unique student registration per parent phone
        unique_together = ['student_name', 'phone_number']
    
    def __str__(self):
        """String representation of the parent"""
        return f"{self.father_name} & {self.mother_name} - {self.student_name}"
    
    def full_name(self):
        """Return full name of parents"""
        return f"{self.father_name} & {self.mother_name}"
    
    def full_address(self):
        """Return complete address"""
        return f"{self.address}, {self.city}, {self.state} - {self.pincode}"

    def save(self, *args, **kwargs):
        """
        Custom save method to auto-generate the Student Roll Number.
        Logic:
        1. Check if a roll number already exists. If not, generate one.
        2. Format: SUBJECT-PREFIX + 4-DIGIT-COUNT (e.g., MATH-0001).
        3. Ensure uniqueness: If the generated number exists, keep incrementing until a unique one is found.
        """
        if not self.student_roll_number:
            # Step 1: Get the first 3 letters of the subject (e.g., 'MAT' from 'MATH')
            import random
            prefix = self.preferred_subjects[:3].upper()
            
            # Step 2: Start counting from the total number of parents + 1
            count = Parent.objects.count() + 1
            self.student_roll_number = f"{prefix}-{count:04d}"
            
            # Step 3: Check if this roll number is already taken
            while Parent.objects.filter(student_roll_number=self.student_roll_number).exists():
                # If taken, try the next number
                count += 1
                self.student_roll_number = f"{prefix}-{count:04d}"
                
        # Finally, save the data to the database
        super().save(*args, **kwargs)


class QRCodeSession(models.Model):
    """
    Model to track QR code sessions
    - Each QR code generation creates a session
    - Parents scan this QR and register
    """
    # Unique identifier for each QR session
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # QR code metadata
    qr_code_image = models.ImageField(
        upload_to='qr_codes/',
        help_text="QR code image file"
    )
    session_code = models.CharField(
        max_length=50,
        unique=True,
        help_text="Unique session code embedded in QR"
    )
    
    # Session tracking
    is_active = models.BooleanField(
        default=True,
        help_text="Is this QR code session active?"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When was this QR code created"
    )
    expires_at = models.DateTimeField(
        help_text="When does this QR code expire"
    )
    
    # Registration count
    registrations_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of registrations via this QR code"
    )
    max_registrations = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Maximum registrations allowed (null = unlimited)"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "QR Code Sessions"
    
    def __str__(self):
        """String representation of QR session"""
        return f"QR Session - {self.session_code}"
    
    def is_expired(self):
        """Check if QR code session has expired"""
        from django.utils import timezone
        return timezone.now() > self.expires_at
    
    def is_registration_limit_reached(self):
        """Check if registration limit is reached"""
        if self.max_registrations is None:
            return False
        return self.registrations_count >= self.max_registrations
