from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    UserProfileUpdateSerializer,
    VerificationRequestSerializer,
    VerificationSubmitSerializer,
)
from .permissions import IsTenant, IsLandlord
from .models import VerificationRequest

# Related models
from properties.models import RentalAgreement, MaintenanceRequest, Property, RentalApplication
from payments.models import RentPayment, Payment, CautionFeePool
from messaging.models import Message, Notification
from django.db.models import Sum, Count, Q
from django.utils import timezone
from dateutil.relativedelta import relativedelta

User = get_user_model()


class UserRegistrationView(generics.CreateAPIView):
    """API endpoint for user registration"""

    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Return user data with tokens
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = RefreshToken.for_user(user)

        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """API endpoint for viewing and updating user profile"""

    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return UserProfileUpdateSerializer
        return UserSerializer


class TenantDashboardView(APIView):
    """Dashboard data for authenticated tenants"""

    permission_classes = [IsAuthenticated, IsTenant]

    def get(self, request):
        user = request.user

        # Active agreement
        agreement = (
            RentalAgreement.objects
            .filter(tenant=user, status='active')
            .select_related('property', 'landlord')
            .order_by('-created_at')
            .first()
        )

        agreement_data = None
        next_due_date = None
        outstanding = 0
        next_payment_amount = 0

        if agreement:
            # Next unpaid rent payment
            next_payment = (
                RentPayment.objects
                .filter(rental_agreement=agreement, is_paid=False)
                .order_by('due_date')
                .first()
            )
            if next_payment:
                next_due_date = next_payment.due_date
                next_payment_amount = next_payment.amount
                outstanding = (
                    RentPayment.objects
                    .filter(rental_agreement=agreement, is_paid=False)
                    .aggregate(total=Sum('amount'))['total'] or 0
                )
            else:
                # Fallback to agreement rent amount when schedule not generated
                next_payment_amount = agreement.rent_amount

            agreement_data = {
                'id': agreement.id,
                'status': agreement.status,
                'rent_amount': str(agreement.rent_amount),
                'start_date': agreement.start_date,
                'end_date': agreement.end_date,
                'rent_paid': agreement.rent_paid,
                'caution_fee_paid': agreement.caution_fee_paid,
                'next_due_date': next_due_date,
                'property': {
                    'id': agreement.property.id,
                    'title': agreement.property.title,
                    'address': agreement.property.address,
                },
            }

        # Caution fee summary
        caution_summary = None
        if agreement:
            pool = getattr(agreement, 'caution_pool', None)
            if pool:
                # Optionally recalc interest on the fly
                try:
                    pool.calculate_interest()
                except Exception:
                    pass
                caution_summary = {
                    'principal': str(pool.amount_deposited),
                    'interest_accrued': str(pool.interest_earned),
                    'refundable_amount': str(pool.total_amount),
                    'is_refunded': pool.is_refunded,
                }
            else:
                caution_summary = {
                    'principal': str(agreement.caution_fee),
                    'interest_accrued': '0',
                    'refundable_amount': str(agreement.caution_fee),
                    'is_refunded': False,
                }

        # Maintenance counts for tenant
        maintenance_qs = MaintenanceRequest.objects.filter(tenant=user)
        maintenance_counts = {
            'open': maintenance_qs.filter(status__in=['pending']).count(),
            'in_progress': maintenance_qs.filter(status='in_progress').count(),
            'closed': maintenance_qs.filter(status__in=['completed', 'cancelled']).count(),
        }

        # Recent payments
        payments_recent = list(
            Payment.objects
            .filter(user=user)
            .order_by('-created_at')
            .values('id', 'payment_type', 'amount', 'status', 'created_at')[:5]
        )

        # Applications summary
        apps_qs = RentalApplication.objects.filter(tenant=user)
        applications_counts = {
            'total': apps_qs.count(),
            'pending': apps_qs.filter(status='pending').count(),
            'approved': apps_qs.filter(status='approved').count(),
            'rejected': apps_qs.filter(status='rejected').count(),
        }
        applications_recent = list(
            apps_qs.order_by('-created_at').values(
                'id', 'status', 'created_at', 'property__title'
            )[:5]
        )

        # Unread messages and notifications
        unread_messages = (
            Message.objects
            .filter(conversation__participants=user, is_read=False)
            .exclude(sender=user)
            .count()
        )
        unread_notifications = Notification.objects.filter(user=user, is_read=False).count()

        data = {
            'agreement': agreement_data,
            'balances': {
                'outstanding': str(outstanding),
                'next_payment_amount': str(next_payment_amount),
            },
            'caution_fee': caution_summary,
            'maintenance_counts': maintenance_counts,
            'payments_recent': payments_recent,
            'applications_counts': applications_counts,
            'applications_recent': applications_recent,
            'unread_messages': unread_messages,
            'unread_notifications': unread_notifications,
        }

        return Response(data, status=status.HTTP_200_OK)


class LandlordDashboardView(APIView):
    """Dashboard data for authenticated landlords"""

    permission_classes = [IsAuthenticated, IsLandlord]

    def get(self, request):
        user = request.user

        # Base querysets
        properties_qs = Property.objects.filter(landlord=user)
        agreements_qs = RentalAgreement.objects.filter(landlord=user)
        active_agreements_qs = agreements_qs.filter(status='active')

        # Metrics
        properties_count = properties_qs.count()
        vacancies_count = properties_qs.filter(status='available').count()
        tenants_count = active_agreements_qs.values('tenant').distinct().count()

        # Rent due and arrears (from scheduled payments)
        rent_payments_qs = RentPayment.objects.filter(rental_agreement__landlord=user)
        rent_due_total = rent_payments_qs.filter(is_paid=False).aggregate(total=Sum('amount'))['total'] or 0
        arrears_total = rent_payments_qs.filter(is_paid=False, is_late=True).aggregate(total=Sum('amount'))['total'] or 0

        # Revenue month-to-date (paid in current month)
        now = timezone.now()
        start_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        revenue_mtd = (
            rent_payments_qs
            .filter(is_paid=True, paid_date__gte=start_month)
            .aggregate(total=Sum('amount'))['total'] or 0
        )

        # Open maintenance
        maintenance_open_qs = (
            MaintenanceRequest.objects
            .filter(property__landlord=user)
            .exclude(status='completed')
        )

        # Top properties by views/inquiries with primary image
        top_qs = (
            properties_qs
            .prefetch_related('images')
            .order_by('-views_count', '-inquiries_count')[:5]
        )
        properties_top = []
        for prop in top_qs:
            img = next((im for im in prop.images.all() if im.is_primary), None)
            if not img:
                img = next(iter(prop.images.all()), None)
            img_url = None
            try:
                if img and img.image:
                    img_url = request.build_absolute_uri(img.image.url)
            except Exception:
                img_url = None
            properties_top.append({
                'id': prop.id,
                'title': prop.title,
                'views_count': prop.views_count,
                'inquiries_count': prop.inquiries_count,
                'status': prop.status,
                'occupancy': 'Rented' if prop.status == 'rented' else 'Available',
                'primary_image': img_url,
            })

        # Recent rent payments
        payments_recent = list(
            rent_payments_qs
            .order_by('-created_at')
            .values('id', 'amount', 'due_date', 'is_paid', 'paid_date')[:5]
        )

        # Pending applications
        apps_pending_qs = RentalApplication.objects.filter(landlord=user, status='pending')
        applications_pending_count = apps_pending_qs.count()
        applications_pending = list(
            apps_pending_qs
            .order_by('-created_at')
            .values('id', 'created_at', 'message', 'tenant__first_name', 'tenant__last_name', 'tenant__email', 'property__title')[:5]
        )

        # Counts for maintenance list
        maintenance_open = list(
            maintenance_open_qs
            .order_by('-created_at')
            .values('id', 'title', 'priority', 'status', 'created_at', 'property__title')[:5]
        )

        # Properties status counts
        status_counts_map = dict(
            properties_qs.values('status').annotate(count=Count('id')).values_list('status', 'count')
        )

        # Revenue last 6 months
        revenue_last_6 = []
        for i in range(5, -1, -1):
            month_start = start_month - relativedelta(months=i)
            month_end = month_start + relativedelta(months=1)
            total = (
                rent_payments_qs
                .filter(is_paid=True, paid_date__gte=month_start, paid_date__lt=month_end)
                .aggregate(total=Sum('amount'))['total'] or 0
            )
            revenue_last_6.append({'month': month_start.strftime('%b %Y'), 'total': str(total)})

        # Arrears list (top 5 overdue)
        arrears_list = list(
            rent_payments_qs
            .filter(is_paid=False, is_late=True)
            .select_related('rental_agreement__tenant', 'rental_agreement__property')
            .order_by('due_date')
            .values(
                'id', 'amount', 'due_date',
                'rental_agreement__tenant__first_name', 'rental_agreement__tenant__last_name', 'rental_agreement__tenant__email',
                'rental_agreement__property__title'
            )[:5]
        )

        # Upcoming dues (next 5 unpaid)
        upcoming_due_list = list(
            rent_payments_qs
            .filter(is_paid=False)
            .select_related('rental_agreement__tenant', 'rental_agreement__property')
            .order_by('due_date')
            .values(
                'id', 'amount', 'due_date',
                'rental_agreement__tenant__first_name', 'rental_agreement__tenant__last_name', 'rental_agreement__tenant__email',
                'rental_agreement__property__title'
            )[:5]
        )

        # Tenants list (active agreements)
        tenants_list = list(
            active_agreements_qs
            .select_related('tenant', 'property')
            .order_by('-start_date')
            .values(
                'tenant__first_name', 'tenant__last_name', 'tenant__email',
                'property__title', 'start_date', 'end_date', 'status'
            )[:5]
        )

        # Unread messages/notifications for landlord
        unread_messages = (
            Message.objects
            .filter(conversation__participants=user, is_read=False)
            .exclude(sender=user)
            .count()
        )
        unread_notifications = Notification.objects.filter(user=user, is_read=False).count()

        data = {
            'metrics': {
                'properties': properties_count,
                'vacancies': vacancies_count,
                'tenants': tenants_count,
                'rent_due_total': str(rent_due_total),
                'arrears_total': str(arrears_total),
                'revenue_mtd': str(revenue_mtd),
                'maintenance_open': maintenance_open_qs.count(),
                'applications_pending': applications_pending_count,
                'properties_status_counts': status_counts_map,
            },
            'properties_top': properties_top,
            'payments_recent': payments_recent,
            'maintenance_open_list': maintenance_open,
            'applications_pending_list': applications_pending,
            'revenue_last_6': revenue_last_6,
            'arrears_list': arrears_list,
            'upcoming_due_list': upcoming_due_list,
            'tenants_list': tenants_list,
            'unread_messages': unread_messages,
            'unread_notifications': unread_notifications,
        }

        return Response(data, status=status.HTTP_200_OK)


class VerificationStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        latest = user.verification_requests.order_by('-created_at').first()
        data = {
            'is_verified': user.is_verified,
            'request': VerificationRequestSerializer(latest).data if latest else None,
        }
        return Response(data)


class VerificationSubmitView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        # Create or update a pending request
        req = user.verification_requests.filter(status='pending').first()
        if not req:
            req = VerificationRequest.objects.create(user=user, status='pending')
        ser = VerificationSubmitSerializer(req, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response({'detail': 'Verification submitted', 'request': VerificationRequestSerializer(req).data})


class VerificationDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, request_id):
        if not (request.user.is_staff or request.user.is_superuser):
            return Response({'detail': 'Forbidden'}, status=403)
        try:
            vr = VerificationRequest.objects.get(id=request_id)
        except VerificationRequest.DoesNotExist:
            return Response({'detail': 'Not found'}, status=404)
        decision = request.data.get('status')
        if decision not in ['approved', 'rejected']:
            return Response({'detail': 'status must be approved or rejected'}, status=400)
        vr.status = decision
        vr.reviewed_by = request.user
        vr.reviewed_at = timezone.now()
        vr.notes = request.data.get('notes', '')
        vr.save(update_fields=['status', 'reviewed_by', 'reviewed_at', 'notes'])

        if decision == 'approved':
            # Mark user verified and copy ID fields
            u = vr.user
            u.is_verified = True
            if vr.id_type:
                u.id_type = vr.id_type
            if vr.id_number:
                u.id_number = vr.id_number
            if vr.id_document:
                u.id_document = vr.id_document
            u.save(update_fields=['is_verified', 'id_type', 'id_number', 'id_document', 'updated_at'])
        return Response({'detail': f'Request {decision}.'})


class VerificationRequestsAdminView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not (request.user.is_staff or request.user.is_superuser):
            return Response({'detail': 'Forbidden'}, status=403)
        status_q = request.query_params.get('status')
        qs = VerificationRequest.objects.select_related('user').all()
        if status_q in ['pending', 'approved', 'rejected']:
            qs = qs.filter(status=status_q)
        data = VerificationRequestSerializer(qs, many=True).data
        return Response(data)
