from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import models
from .models import Parent, QRCodeSession
from .serializers import ParentSerializer, QRCodeSessionSerializer

class ParentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Parent management
    - GET /api/parents/ - List all parents
    - POST /api/parents/ - Register a new parent
    - GET /api/parents/{id}/ - Get specific parent details
    - PUT /api/parents/{id}/ - Update parent information
    - DELETE /api/parents/{id}/ - Delete parent
    """
    queryset = Parent.objects.all()
    serializer_class = ParentSerializer
    
    def create(self, request, *args, **kwargs):
        """
        Create a new parent registration
        - Validates all required fields
        - Ensures unique email, phone, and roll number
        - Links to QR code session if provided
        """
        # Step 1: Validate the incoming data using the Serializer
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Step 2: Save the new parent to the database
        self.perform_create(serializer)
        
        # Step 3: If a QR code was used, update its usage count
        qr_session_id = request.data.get('qr_code_session_id')
        if qr_session_id:
            try:
                qr_session = QRCodeSession.objects.get(id=qr_session_id)
                qr_session.registrations_count += 1
                qr_session.save()
            except QRCodeSession.DoesNotExist:
                pass # Ignore if QR session ID is invalid, just register the parent
        
        # Step 4: Return the created parent data with 201 Created status
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def by_roll_number(self, request):
        """
        Get parent by student roll number
        - Endpoint: /api/parents/by_roll_number/?roll_number=XYZ
        """
        roll_number = request.query_params.get('roll_number')
        if not roll_number:
            return Response(
                {'error': 'roll_number parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        parent = get_object_or_404(Parent, student_roll_number=roll_number)
        serializer = self.get_serializer(parent)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_email(self, request):
        """
        Get parent by email
        - Endpoint: /api/parents/by_email/?email=xyz@example.com
        """
        email = request.query_params.get('email')
        if not email:
            return Response(
                {'error': 'email parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        parent = get_object_or_404(Parent, email=email)
        serializer = self.get_serializer(parent)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def active_parents(self, request):
        """
        Get all active parents
        - Endpoint: /api/parents/active_parents/
        """
        active_parents = Parent.objects.filter(is_active=True)
        serializer = self.get_serializer(active_parents, many=True)
        return Response({
            'count': active_parents.count(),
            'results': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def by_class(self, request):
        """
        Get all parents by student class
        - Endpoint: /api/parents/by_class/?class=10A
        """
        student_class = request.query_params.get('class')
        if not student_class:
            return Response(
                {'error': 'class parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        parents = Parent.objects.filter(student_class=student_class)
        serializer = self.get_serializer(parents, many=True)
        return Response({
            'class': student_class,
            'count': parents.count(),
            'results': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        """
        Toggle parent active status
        - Endpoint: POST /api/parents/{id}/toggle_active/
        """
        parent = self.get_object()
        parent.is_active = not parent.is_active
        parent.save()
        
        serializer = self.get_serializer(parent)
        return Response({
            'message': f'Parent is now {"active" if parent.is_active else "inactive"}',
            'parent': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get parent statistics
        - Endpoint: /api/parents/statistics/
        - Returns: Total parents, active parents, registrations by subject, etc.
        """
        total_parents = Parent.objects.count()
        active_parents = Parent.objects.filter(is_active=True).count()
        inactive_parents = total_parents - active_parents
        
        # Count by preferred subject
        subject_stats = {}
        for subject_code, subject_name in Parent.SUBJECT_CHOICES:
            count = Parent.objects.filter(preferred_subjects=subject_code).count()
            subject_stats[subject_name] = count
        
        # Count by student class
        class_stats = {}
        for parent in Parent.objects.all():
            class_name = parent.student_class
            class_stats[class_name] = class_stats.get(class_name, 0) + 1
        
        return Response({
            'total_parents': total_parents,
            'active_parents': active_parents,
            'inactive_parents': inactive_parents,
            'by_subject': subject_stats,
            'by_class': class_stats,
            'qr_registrations': Parent.objects.filter(qr_code_used=True).count()
        })


class QRCodeSessionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for QR Code Session management
    - Generate new QR codes
    - Track QR code usage
    - Validate QR codes
    """
    queryset = QRCodeSession.objects.all()
    serializer_class = QRCodeSessionSerializer
    
    @action(detail=False, methods=['get'])
    def by_session_code(self, request):
        """
        Get QR session by session code
        - Endpoint: /api/qr-codes/by_session_code/?code=ABC123
        """
        session_code = request.query_params.get('code')
        if not session_code:
            return Response(
                {'error': 'code parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            qr_session = QRCodeSession.objects.get(session_code=session_code)
            
            # Check if QR code is still valid
            if qr_session.is_expired():
                return Response(
                    {'error': 'QR code has expired'},
                    status=status.HTTP_410_GONE
                )
            
            if not qr_session.is_active:
                return Response(
                    {'error': 'QR code is inactive'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            if qr_session.is_registration_limit_reached():
                return Response(
                    {'error': 'Registration limit reached for this QR code'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            serializer = self.get_serializer(qr_session)
            return Response(serializer.data)
        
        except QRCodeSession.DoesNotExist:
            return Response(
                {'error': 'QR code session not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'])
    def active_qr_codes(self, request):
        """
        Get all active QR codes
        - Endpoint: /api/qr-codes/active_qr_codes/
        """
        from django.utils import timezone
        active_qr = QRCodeSession.objects.filter(
            is_active=True,
            expires_at__gt=timezone.now()
        )
        
        serializer = self.get_serializer(active_qr, many=True)
        return Response({
            'count': active_qr.count(),
            'results': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """
        Deactivate a QR code
        - Endpoint: POST /api/qr-codes/{id}/deactivate/
        """
        qr_session = self.get_object()
        qr_session.is_active = False
        qr_session.save()
        
        serializer = self.get_serializer(qr_session)
        return Response({
            'message': 'QR code deactivated successfully',
            'qr_code': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get QR code statistics
        - Endpoint: /api/qr-codes/statistics/
        """
        from django.utils import timezone
        
        total_qr = QRCodeSession.objects.count()
        active_qr = QRCodeSession.objects.filter(
            is_active=True,
            expires_at__gt=timezone.now()
        ).count()
        total_registrations = QRCodeSession.objects.aggregate(
            total=models.Sum('registrations_count')
        )['total'] or 0
        
        return Response({
            'total_qr_codes': total_qr,
            'active_qr_codes': active_qr,
            'total_registrations_via_qr': total_registrations,
            'average_registrations_per_qr': total_registrations / total_qr if total_qr > 0 else 0
        })

