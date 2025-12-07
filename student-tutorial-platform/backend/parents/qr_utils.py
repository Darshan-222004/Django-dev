"""
QR Code generation utility
- Generates QR codes for parent registration
- Stores QR code sessions in database
"""
import qrcode
import io
from django.core.files.base import ContentFile
import uuid
from datetime import datetime, timedelta

def generate_qr_code(session_code, size=10):
    """
    Generate QR code image for a session
    
    Args:
        session_code (str): Unique code to embed in QR
        size (int): Size of QR code boxes
        
    Returns:
        ContentFile: QR code image file ready to save
    """
    try:
        # Create QR code instance
        qr = qrcode.QRCode(
            version=1,  # Controls size
            error_correction=qrcode.constants.ERROR_CORRECT_H,  # High error correction
            box_size=size,
            border=2,
        )
        
        # Add session code data
        qr.add_data(session_code)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save to BytesIO
        img_io = io.BytesIO()
        img.save(img_io, format='PNG')
        img_io.seek(0)
        
        # Return as ContentFile for Django
        return ContentFile(img_io.getvalue(), name=f'qr_{session_code}.png')
    
    except Exception as e:
        raise Exception(f"Error generating QR code: {str(e)}")


def create_unique_session_code():
    """
    Generate unique session code
    
    Returns:
        str: Unique alphanumeric code
    """
    import string
    import random
    
    # Generate code: STUDENT-YYYYMM-XXXXXX
    timestamp = datetime.now().strftime("%Y%m")
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    
    return f"STUDENT-{timestamp}-{random_part}"


def is_qr_valid(qr_session):
    """
    Check if QR code session is valid for registration
    
    Args:
        qr_session: QRCodeSession instance
        
    Returns:
        dict: Validation result with status and message
    """
    from django.utils import timezone
    
    if not qr_session:
        return {
            'valid': False,
            'message': 'QR code not found'
        }
    
    if not qr_session.is_active:
        return {
            'valid': False,
            'message': 'QR code is inactive'
        }
    
    if qr_session.is_expired():
        return {
            'valid': False,
            'message': 'QR code has expired'
        }
    
    if qr_session.is_registration_limit_reached():
        return {
            'valid': False,
            'message': 'Registration limit reached for this QR code'
        }
    
    return {
        'valid': True,
        'message': 'QR code is valid'
    }

import qrcode
import io
from PIL import Image
from django.core.files.base import ContentFile
from .models import QRCodeSession
from datetime import datetime, timedelta


def generate_qr_code(session_code, expiry_hours=24, max_registrations=None):
    """
    Generate a QR code for parent registration
    
    Args:
        session_code: Unique code for this QR session
        expiry_hours: Hours until QR code expires (default: 24)
        max_registrations: Maximum registrations allowed (default: None = unlimited)
    
    Returns:
        QRCodeSession object with generated QR code image
    """
    
    # Create QR code instance
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    # Add session code data to QR code
    qr.add_data(session_code)
    qr.make(fit=True)
    
    # Generate image
    qr_image = qr.make_image(fill_color="black", back_color="white")
    
    # Convert image to file
    image_io = io.BytesIO()
    qr_image.save(image_io, format='PNG')
    image_io.seek(0)
    
    # Calculate expiry time
    expires_at = datetime.now() + timedelta(hours=expiry_hours)
    
    # Create QR code session in database
    qr_session = QRCodeSession(
        session_code=session_code,
        is_active=True,
        expires_at=expires_at,
        registrations_count=0,
        max_registrations=max_registrations
    )
    
    # Save QR image file
    qr_session.qr_code_image.save(
        f'qr_{session_code}.png',
        ContentFile(image_io.getvalue()),
        save=True
    )
    
    return qr_session


def validate_qr_code(session_code):
    """
    Validate if QR code is valid for registration
    
    Args:
        session_code: Session code to validate
    
    Returns:
        Tuple (is_valid, message, qr_session)
    """
    
    try:
        qr_session = QRCodeSession.objects.get(session_code=session_code)
    except QRCodeSession.DoesNotExist:
        return False, "QR code not found", None
    
    # Check if active
    if not qr_session.is_active:
        return False, "QR code is inactive", qr_session
    
    # Check if expired
    if qr_session.is_expired():
        return False, "QR code has expired", qr_session
    
    # Check registration limit
    if qr_session.is_registration_limit_reached():
        return False, "Registration limit reached for this QR code", qr_session
    
    return True, "Valid QR code", qr_session
