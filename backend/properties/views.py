from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from .models import Property, PropertyImage, RentalAgreement, MaintenanceRequest, PropertyReview, RentalApplication, PropertyDailyStat, LandlordAgreementTemplate, PropertyVisit
from .serializers import (
    PropertySerializer, PropertyListSerializer, PropertyImageSerializer,
    RentalAgreementSerializer, MaintenanceRequestSerializer, PropertyReviewSerializer, RentalApplicationSerializer,
    LandlordAgreementTemplateSerializer, PropertyVisitSerializer
)
from django.db.models import Q, Max
from rest_framework import permissions
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from messaging.models import Notification
from payments.models import RentPayment
from decimal import Decimal, ROUND_HALF_UP
from datetime import timedelta
from dateutil.relativedelta import relativedelta
import csv
from io import TextIOWrapper
from messaging.models import Conversation, Message


class PropertyViewSet(viewsets.ModelViewSet):
    """
    API endpoint for property CRUD operations
    """
    queryset = Property.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {
        'property_type': ['exact'],
        'area': ['icontains', 'exact'],
        'status': ['exact'],
        'bedrooms': ['gte', 'exact'],
        'bathrooms': ['gte', 'exact'],
        'is_verified': ['exact'],
        'state': ['exact'],
        'lga': ['exact'],
        'state__name': ['iexact', 'icontains'],
        'lga__name': ['iexact', 'icontains'],
    }
    search_fields = ['title', 'description', 'address', 'area', 'lga__name', 'state__name']
    ordering_fields = ['rent_amount', 'created_at', 'bedrooms']
    ordering = ['-created_at', '-is_premium']

    def get_serializer_class(self):
        if self.action == 'list':
            return PropertyListSerializer
        return PropertySerializer

    def get_queryset(self):
        queryset = Property.objects.select_related('landlord', 'state', 'lga').prefetch_related('images')

        # Filter by price range
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')

        if min_price:
            queryset = queryset.filter(rent_amount__gte=min_price)
        if max_price:
            queryset = queryset.filter(rent_amount__lte=max_price)

        # Backward-compat: city param maps to state/lga name
        city = self.request.query_params.get('city')
        if city:
            queryset = queryset.filter(
                Q(lga__name__icontains=city) |
                Q(state__name__icontains=city) |
                Q(area__icontains=city)
            )

        # Filter by current landlord's properties
        mine = self.request.query_params.get('mine')
        if mine and self.request.user and self.request.user.is_authenticated:
            queryset = queryset.filter(landlord=self.request.user)

        return queryset

    def perform_create(self, serializer):
        serializer.save(landlord=self.request.user)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.landlord != request.user:
            return Response({'detail': 'Only the landlord can update this property.'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.landlord != request.user:
            return Response({'detail': 'Only the landlord can update this property.'}, status=status.HTTP_403_FORBIDDEN)
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.landlord != request.user:
            return Response({'detail': 'Only the landlord can delete this property.'}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # Register a de-duplicated view event (6h window) then return details
        try:
            from .models import PropertyViewEvent
            now = timezone.now()
            lookback = now - timedelta(hours=6)
            # Ensure session key for anonymous users
            session_key = getattr(request, 'session', None) and request.session.session_key
            if getattr(request, 'session', None) and not session_key:
                try:
                    request.session.save()
                    session_key = request.session.session_key
                except Exception:
                    session_key = ''
            ip = request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[0].strip() or request.META.get('REMOTE_ADDR')
            ua = (request.META.get('HTTP_USER_AGENT') or '')[:255]

            q = PropertyViewEvent.objects.filter(property=instance, viewed_at__gte=lookback)
            if request.user.is_authenticated:
                q = q.filter(user=request.user)
            else:
                # fallback to session or ip de-duplication
                from django.db.models import Q as _Q
                cond = _Q(user__isnull=True)
                if session_key:
                    cond &= (_Q(session_key=session_key) | _Q(ip_address=ip))
                elif ip:
                    cond &= _Q(ip_address=ip)
                q = q.filter(cond)

            if not q.exists():
                PropertyViewEvent.objects.create(
                    property=instance,
                    user=request.user if request.user.is_authenticated else None,
                    session_key=session_key or '',
                    ip_address=ip or None,
                    user_agent=ua,
                )
                # Increment counters
                instance.views_count = models.F('views_count') + 1
                instance.save(update_fields=['views_count'])
                try:
                    today = now.date()
                    stat, _ = PropertyDailyStat.objects.get_or_create(property=instance, date=today)
                    PropertyDailyStat.objects.filter(pk=stat.pk).update(views=models.F('views') + 1)
                except Exception:
                    pass
        except Exception:
            # Do not block detail retrieval if tracking fails
            pass

        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='images')
    def upload_image(self, request, pk=None):
        """Upload property image"""
        property_obj = self.get_object()

        if property_obj.landlord != request.user:
            return Response(
                {'error': 'Only the landlord can upload images'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = PropertyImageSerializer(data=request.data)
        if serializer.is_valid():
            # Compute next order
            max_order = PropertyImage.objects.filter(property=property_obj).aggregate(m=Max('order'))['m'] or 0
            instance = serializer.save(property=property_obj, order=max_order + 1)
            # If first image, make it primary
            if not PropertyImage.objects.filter(property=property_obj, is_primary=True).exists():
                instance.is_primary = True
                instance.save(update_fields=['is_primary'])
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], url_path='images/(?P<image_id>[^/.]+)/set_primary')
    def set_primary_image(self, request, pk=None, image_id=None):
        property_obj = self.get_object()
        if property_obj.landlord != request.user:
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        try:
            img = PropertyImage.objects.get(id=image_id, property=property_obj)
        except PropertyImage.DoesNotExist:
            return Response({'detail': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)
        # Unset others
        PropertyImage.objects.filter(property=property_obj, is_primary=True).update(is_primary=False)
        img.is_primary = True
        img.save(update_fields=['is_primary'])
        return Response(PropertyImageSerializer(img).data)

    @action(detail=True, methods=['delete'], url_path='images/(?P<image_id>[^/.]+)')
    def delete_image(self, request, pk=None, image_id=None):
        property_obj = self.get_object()
        if property_obj.landlord != request.user:
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        try:
            img = PropertyImage.objects.get(id=image_id, property=property_obj)
        except PropertyImage.DoesNotExist:
            return Response({'detail': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)
        img.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=['post'], url_path='bulk_upload')
    def bulk_upload(self, request):
        """Bulk upload properties from a CSV file.

        Expected columns: title, description, property_type, address, area, state_id, lga_id, rent_amount,
        bedrooms, bathrooms, toilets, square_feet, available_from, has_parking, has_kitchen, has_water,
        has_electricity, is_furnished, has_security, has_compound, status
        """
        file = request.FILES.get('file')
        if not file:
            return Response({'detail': 'No file uploaded (field name: file).'}, status=status.HTTP_400_BAD_REQUEST)
        created = 0
        errors = []
        try:
            wrapper = TextIOWrapper(file.file, encoding='utf-8')
            reader = csv.DictReader(wrapper)
            for idx, row in enumerate(reader, start=2):  # header is line 1
                try:
                    payload = {
                        'title': row.get('title', '').strip(),
                        'description': row.get('description', '').strip(),
                        'property_type': row.get('property_type', 'apartment').strip() or 'apartment',
                        'address': row.get('address', '').strip(),
                        'area': row.get('area', '').strip(),
                        'state_id': int(row.get('state_id')) if row.get('state_id') else None,
                        'lga_id': int(row.get('lga_id')) if row.get('lga_id') else None,
                        'rent_amount': row.get('rent_amount'),
                        'bedrooms': int(row.get('bedrooms') or 0),
                        'bathrooms': int(row.get('bathrooms') or 0),
                        'toilets': int(row.get('toilets') or 0),
                        'square_feet': int(row.get('square_feet') or 0) if row.get('square_feet') else None,
                        'available_from': row.get('available_from') or None,
                        'has_parking': (row.get('has_parking', '').lower() in ['1', 'true', 'yes']),
                        'has_kitchen': (row.get('has_kitchen', '').lower() in ['1', 'true', 'yes']),
                        'has_water': (row.get('has_water', '').lower() in ['1', 'true', 'yes']),
                        'has_electricity': (row.get('has_electricity', '').lower() in ['1', 'true', 'yes']),
                        'is_furnished': (row.get('is_furnished', '').lower() in ['1', 'true', 'yes']),
                        'has_security': (row.get('has_security', '').lower() in ['1', 'true', 'yes']),
                        'has_compound': (row.get('has_compound', '').lower() in ['1', 'true', 'yes']),
                        'status': row.get('status', 'pending').strip() or 'pending',
                    }
                    ser = PropertySerializer(data=payload)
                    ser.is_valid(raise_exception=True)
                    ser.save(landlord=request.user)
                    created += 1
                except Exception as e:
                    errors.append({'line': idx, 'error': str(e)})
        except Exception as e:
            return Response({'detail': 'Failed to process CSV', 'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'created': created, 'errors': errors})

    @action(detail=True, methods=['post'], url_path='images/reorder')
    def reorder_images(self, request, pk=None):
        property_obj = self.get_object()
        if property_obj.landlord != request.user:
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        order = request.data.get('order')
        if not isinstance(order, list):
            return Response({'detail': 'order must be a list of image IDs'}, status=status.HTTP_400_BAD_REQUEST)
        order_map = {img_id: idx for idx, img_id in enumerate(order)}
        imgs = PropertyImage.objects.filter(property=property_obj, id__in=order)
        for img in imgs:
            img.order = order_map.get(img.id, img.order)
            img.save(update_fields=['order'])
        return Response({'status': 'ok'})

    @action(detail=True, methods=['get'])
    def analytics(self, request, pk=None):
        property_obj = self.get_object()
        # Only landlord can see analytics
        if property_obj.landlord != request.user:
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        days = int(request.query_params.get('period', '30'))
        days = max(1, min(days, 180))
        end = timezone.now().date()
        start = end - relativedelta(days=days-1)
        stats = PropertyDailyStat.objects.filter(property=property_obj, date__gte=start, date__lte=end)
        stat_map = {s.date: s for s in stats}
        dates = []
        views = []
        inquiries = []
        d = start
        while d <= end:
            dates.append(d.strftime('%Y-%m-%d'))
            s = stat_map.get(d)
            views.append((s.views if s else 0))
            inquiries.append((s.inquiries if s else 0))
            d = d + relativedelta(days=1)
        return Response({'dates': dates, 'views': views, 'inquiries': inquiries})

    @action(detail=True, methods=['post'])
    def broadcast(self, request, pk=None):
        property_obj = self.get_object()
        # Only landlord can broadcast for this property
        if property_obj.landlord != request.user:
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        title = request.data.get('title', '').strip() or f"Update: {property_obj.title}"
        content = request.data.get('message', '').strip()
        if not content:
            return Response({'detail': 'Message is required'}, status=status.HTTP_400_BAD_REQUEST)

        # Targets: tenants with active agreements
        targets = RentalAgreement.objects.filter(property=property_obj, status='active').select_related('tenant')
        count = 0
        for ag in targets:
            tenant = ag.tenant
            # Create or get conversation
            convo, _ = Conversation.objects.get_or_create(property=property_obj)
            convo.participants.add(request.user, tenant)
            # Send message
            Message.objects.create(conversation=convo, sender=request.user, content=content)
            # Bump conversation timestamp so it shows up on top
            try:
                convo.save(update_fields=['updated_at'])
            except Exception:
                pass
            # Notification
            Notification.objects.create(
                user=tenant,
                notification_type='new_message',
                title=title,
                message=content[:140],
                link=f"/messages?conversation={convo.id}"
            )
            count += 1
        return Response({'sent': count})


class RentalAgreementViewSet(viewsets.ModelViewSet):
    """
    API endpoint for rental agreements
    """
    serializer_class = RentalAgreementSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'landlord':
            return RentalAgreement.objects.filter(landlord=user)
        elif user.user_type == 'tenant':
            return RentalAgreement.objects.filter(tenant=user)
        return RentalAgreement.objects.none()

    def perform_create(self, serializer):
        property_obj = Property.objects.get(id=self.request.data['property_id'])
        serializer.save(
            tenant=self.request.user,
            landlord=property_obj.landlord,
            rent_amount=property_obj.rent_amount,
            caution_fee=property_obj.caution_fee
        )

    def update(self, request, *args, **kwargs):
        if not (request.user and (getattr(request.user, 'is_staff', False) or getattr(request.user, 'is_superuser', False))):
            return Response({'detail': 'Only admins can modify agreements. Use dedicated actions instead.'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        if not (request.user and (getattr(request.user, 'is_staff', False) or getattr(request.user, 'is_superuser', False))):
            return Response({'detail': 'Only admins can modify agreements. Use dedicated actions instead.'}, status=status.HTTP_403_FORBIDDEN)
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not (request.user and (getattr(request.user, 'is_staff', False) or getattr(request.user, 'is_superuser', False))):
            return Response({'detail': 'Only admins can delete agreements.'}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=['post'], url_path='upload_document')
    def upload_document(self, request, pk=None):
        ag = self.get_object()
        if ag.landlord_id != request.user.id:
            return Response({'detail': 'Only landlord can upload agreement document.'}, status=status.HTTP_403_FORBIDDEN)
        file = request.FILES.get('file')
        if not file:
            return Response({'detail': 'No file uploaded (field name: file).'}, status=status.HTTP_400_BAD_REQUEST)
        # Validate PDF by content type and extension
        ctype = getattr(file, 'content_type', '') or ''
        name = getattr(file, 'name', '') or ''
        if not (ctype in ['application/pdf', 'application/x-pdf'] or name.lower().endswith('.pdf')):
            return Response({'detail': 'Only PDF files are allowed.'}, status=status.HTTP_400_BAD_REQUEST)
        ag.custom_document = file
        ag.save(update_fields=['custom_document'])
        return Response(self.get_serializer(ag).data)

    @action(detail=True, methods=['get'], url_path='default_document')
    def default_document(self, request, pk=None):
        ag = self.get_object()
        text = RentalAgreementSerializer(ag, context={'request': request}).data.get('default_text')
        resp = Response(text)
        resp['Content-Type'] = 'text/plain; charset=utf-8'
        resp['Content-Disposition'] = f'attachment; filename="agreement_{ag.id}.txt"'
        return resp

    @action(detail=True, methods=['post'], url_path='use_document')
    def use_document(self, request, pk=None):
        """Toggle whether to use the uploaded custom PDF or the default template text."""
        ag = self.get_object()
        if ag.landlord_id != request.user.id:
            return Response({'detail': 'Only landlord can change document source.'}, status=status.HTTP_403_FORBIDDEN)
        source = (request.data or {}).get('source', '').strip().lower()
        if source not in ('custom', 'default'):
            return Response({'detail': 'source must be "custom" or "default".'}, status=status.HTTP_400_BAD_REQUEST)
        if source == 'custom':
            if not ag.custom_document:
                return Response({'detail': 'No custom document uploaded.'}, status=status.HTTP_400_BAD_REQUEST)
            ag.use_custom_document = True
        else:
            ag.use_custom_document = False
        ag.save(update_fields=['use_custom_document', 'updated_at'])
        return Response(self.get_serializer(ag).data)

    @action(detail=True, methods=['post'], url_path='set_status')
    def set_status(self, request, pk=None):
        """Allow the landlord to set the agreement status to active/expired/terminated."""
        ag = self.get_object()
        if ag.landlord_id != request.user.id:
            return Response({'detail': 'Only landlord can change agreement status.'}, status=status.HTTP_403_FORBIDDEN)
        new_status = (request.data or {}).get('status', '').strip().lower()
        allowed = {'active', 'expired', 'terminated'}
        if new_status not in allowed:
            return Response({'detail': 'Invalid status. Must be one of: active, expired, terminated.'}, status=status.HTTP_400_BAD_REQUEST)
        ag.status = new_status
        ag.save(update_fields=['status', 'updated_at'])
        return Response(self.get_serializer(ag).data)


from rest_framework.views import APIView


class AgreementTemplateView(APIView):
    """Get/Update the landlord's reusable default agreement template."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if getattr(request.user, 'user_type', '') != 'landlord':
            return Response({'detail': 'Only landlords can manage templates.'}, status=status.HTTP_403_FORBIDDEN)
        tpl = getattr(request.user, 'agreement_template', None)
        if tpl:
            data = LandlordAgreementTemplateSerializer(tpl).data
            data['has_template'] = True
        else:
            # Provide a robust default HTML template (editable in the UI)
            sample = (
                "<h2 style=\"margin:0 0 12px 0;\">Residential Tenancy Agreement</h2>"
                "<p><em>This template is provided for convenience and does not constitute legal advice. Please consult a lawyer for your specific circumstances.</em></p>"
                "<h3>1. Parties and Premises</h3>"
                "<p>This Residential Tenancy Agreement (the “Agreement”) is made between <strong>{{landlord}}</strong> (the “Landlord”) and <strong>{{tenant}}</strong> (the “Tenant”). The Landlord lets to the Tenant the residential premises located at <strong>{{address}}</strong> (the “Premises”).</p>"
                "<h3>2. Term</h3>"
                "<p>The tenancy commences on <strong>{{start_date}}</strong> and ends on <strong>{{end_date}}</strong> (the “Term”), unless terminated earlier in accordance with this Agreement.</p>"
                "<h3>3. Rent and Payment</h3>"
                "<ul>"
                "<li>Rent Amount: <strong>{{rent_amount}}</strong>.</li>"
                "<li>Due Date: Rent is due in advance on or before the first day of each rental period unless the parties agree otherwise in writing.</li>"
                "<li>Payment Method: Electronically via the platform or any other method agreed in writing.</li>"
                "<li>Late Payment: The Landlord may charge a reasonable late fee and/or interest permitted by law for overdue rent upon written notice.</li>"
                "</ul>"
                "<h3>4. Caution Fee (Security Deposit)</h3>"
                "<p>The Tenant shall pay a caution fee of <strong>{{caution_fee}}</strong> prior to possession. The caution fee may be applied towards unpaid rent, utilities, damages beyond fair wear and tear, missing items, or cleaning costs. Any remainder shall be refunded within a reasonable time after the Tenant vacates and returns possession, subject to inspection.</p>"
                "<h3>5. Utilities and Services</h3>"
                "<p>Unless otherwise agreed in writing, the Tenant is responsible for utilities consumed at the Premises (such as electricity, water, gas, internet). The Tenant shall promptly pay all utility bills and maintain evidence of payment when requested.</p>"
                "<h3>6. Use and Occupancy</h3>"
                "<ul>"
                "<li>The Premises shall be used solely for private residential purposes by the Tenant and immediate household only.</li>"
                "<li>No unlawful, hazardous, or nuisance activities are permitted. The Tenant shall comply with house rules and applicable laws.</li>"
                "<li>No subletting, assignment, or sharing possession without the Landlord’s prior written consent.</li>"
                "</ul>"
                "<h3>7. Maintenance and Repairs</h3>"
                "<ul>"
                "<li>Tenant: Keep the Premises clean, use fixtures reasonably, promptly report faults, and bear the cost of tenant-caused damage.</li>"
                "<li>Landlord: Keep the Premises structurally sound and habitable, and handle repairs not caused by the Tenant’s misuse, subject to reasonable access.</li>"
                "<li>Alterations: No alterations, additions, or installations (including satellite dishes, grills, or security devices) without the Landlord’s prior written consent. Approved works become the Landlord’s property unless otherwise agreed.</li>"
                "</ul>"
                "<h3>8. Access</h3>"
                "<p>The Landlord (or agents/contractors) may enter the Premises upon reasonable notice to inspect, carry out repairs, or show the Premises to prospective tenants or buyers, except in emergencies where immediate access is permitted.</p>"
                "<h3>9. Insurance and Risk</h3>"
                "<p>The Tenant is encouraged to obtain contents insurance. The Landlord is not responsible for loss or damage to the Tenant’s belongings unless caused by the Landlord’s negligence or willful misconduct.</p>"
                "<h3>10. Defaults and Remedies</h3>"
                "<ul>"
                "<li>Material breach (including non-payment of rent) after any required statutory notice may permit the Landlord to terminate the tenancy and seek possession in accordance with applicable law.</li>"
                "<li>Either party may pursue available legal remedies for breach, including recovery of reasonable costs and charges where permitted.</li>"
                "</ul>"
                "<h3>11. Handover and Condition</h3>"
                "<p>At the end of the Term, the Tenant shall vacate, return all keys/access devices, and hand over the Premises in substantially the same condition (fair wear and tear excepted). The Landlord may deduct lawful amounts from the caution fee for damages or arrears.</p>"
                "<h3>12. Notices</h3>"
                "<p>Notices shall be in writing and delivered by hand, email, or recognized courier to the parties’ last known addresses. Electronic notices via the platform may constitute written notice where permitted.</p>"
                "<h3>13. Governing Law and Dispute Resolution</h3>"
                "<p>This Agreement is governed by the laws of the Federal Republic of Nigeria. The parties shall first attempt amicable settlement; failing which, they may resort to mediation or the courts with jurisdiction over the Premises.</p>"
                "<h3>14. General</h3>"
                "<ul>"
                "<li>Entire Agreement: This document constitutes the entire agreement and supersedes prior discussions.</li>"
                "<li>Severability: If any provision is invalid, the remainder remains enforceable.</li>"
                "<li>No Waiver: Failure to enforce a provision is not a waiver.</li>"
                "<li>Counterparts/Electronic Signatures: This Agreement may be executed electronically and in counterparts.</li>"
                "</ul>"
                "<h3>15. Signatures</h3>"
                "<p>Landlord: <strong>{{landlord}}</strong><br/>Tenant: <strong>{{tenant}}</strong></p>"
            )
            data = {'body': sample, 'has_template': False}
        data['placeholders'] = ['{{landlord}}', '{{tenant}}', '{{address}}', '{{start_date}}', '{{end_date}}', '{{rent_amount}}', '{{caution_fee}}']
        return Response(data)

    def put(self, request):
        if getattr(request.user, 'user_type', '') != 'landlord':
            return Response({'detail': 'Only landlords can manage templates.'}, status=status.HTTP_403_FORBIDDEN)
        body = (request.data or {}).get('body', '').strip()
        if not body:
            return Response({'detail': 'Template body is required.'}, status=status.HTTP_400_BAD_REQUEST)
        tpl = getattr(request.user, 'agreement_template', None)
        if not tpl:
            tpl = LandlordAgreementTemplate.objects.create(landlord=request.user, body=body)
        else:
            tpl.body = body
            tpl.save(update_fields=['body', 'updated_at'])
        return Response(LandlordAgreementTemplateSerializer(tpl).data)

class MaintenanceRequestViewSet(viewsets.ModelViewSet):
    """
    API endpoint for maintenance requests
    """
    serializer_class = MaintenanceRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'tenant':
            return MaintenanceRequest.objects.filter(tenant=user)
        elif user.user_type == 'landlord':
            # Get maintenance requests for landlord's properties
            return MaintenanceRequest.objects.filter(property__landlord=user)
        return MaintenanceRequest.objects.all()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def set_status(self, request, pk=None):
        """Allow landlord of the property to update maintenance status"""
        obj = self.get_object()
        user = request.user
        if getattr(obj.property, 'landlord_id', None) != user.id:
            return Response({'detail': 'Only the landlord can update status.'}, status=status.HTTP_403_FORBIDDEN)

        new_status = request.data.get('status')
        allowed = {'pending', 'in_progress', 'completed', 'cancelled'}
        if new_status not in allowed:
            return Response({'detail': 'Invalid status.'}, status=status.HTTP_400_BAD_REQUEST)

        obj.status = new_status
        if new_status == 'completed' and not obj.completed_at:
            from django.utils import timezone
            obj.completed_at = timezone.now()
        obj.save()
        return Response(MaintenanceRequestSerializer(obj, context={'request': request}).data)


class PropertyReviewViewSet(viewsets.ModelViewSet):
    """
    API endpoint for property reviews
    """
    serializer_class = PropertyReviewSerializer
    permission_classes = [IsAuthenticated]
    queryset = PropertyReview.objects.all()

    def get_queryset(self):
        queryset = PropertyReview.objects.all()
        property_id = self.request.query_params.get('property_id')
        if property_id:
            queryset = queryset.filter(property_id=property_id)
        return queryset

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.user)


class RentalApplicationViewSet(viewsets.ModelViewSet):
    """API endpoint for rental applications"""
    serializer_class = RentalApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'tenant':
            return RentalApplication.objects.filter(tenant=user).select_related('property', 'tenant', 'landlord')
        elif user.user_type == 'landlord':
            return RentalApplication.objects.filter(landlord=user).select_related('property', 'tenant', 'landlord')
        return RentalApplication.objects.none()

    def perform_create(self, serializer):
        user = self.request.user
        property_id = self.request.data.get('property_id')
        try:
            prop = Property.objects.select_related('landlord').get(id=property_id)
        except Property.DoesNotExist:
            raise serializers.ValidationError({'property_id': 'Invalid property'})

        if prop.landlord_id == user.id:
            raise permissions.PermissionDenied('You cannot apply to your own property.')

        app = serializer.save(tenant=user, landlord=prop.landlord, property=prop)

        # Notify landlord
        Notification.objects.create(
            user=prop.landlord,
            notification_type='new_inquiry',
            title='New rental application',
            message=f'{user.full_name or user.email} applied for {prop.title}',
            link='/applications'
        )
        try:
            send_mail(
                subject=f'New rental application - {prop.title}',
                message=f'{user.full_name or user.email} applied to rent "{prop.title}".\n\nMessage:\n{app.message or "(No message)"}',
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@myrentstay.com'),
                recipient_list=[prop.landlord.email] if prop.landlord.email else [],
                fail_silently=True,
            )
        except Exception:
            pass

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        app = self.get_object()
        if app.landlord_id != request.user.id:
            return Response({'detail': 'Only the landlord can approve.'}, status=status.HTTP_403_FORBIDDEN)
        message = request.data.get('response_message', '')
        app.status = 'approved'
        app.response_message = message
        app.save(update_fields=['status', 'response_message', 'updated_at'])

        # Auto-create agreement if requested (default True)
        create_agreement = request.data.get('create_agreement', True)
        if isinstance(create_agreement, str):
            create_agreement = create_agreement.lower() in ['1', 'true', 'yes']
        agreement = None
        if create_agreement:
            start = timezone.now().date()
            try:
                agreement = RentalAgreement.objects.create(
                    property=app.property,
                    tenant=app.tenant,
                    landlord=app.landlord,
                    rent_amount=app.property.rent_amount,
                    caution_fee=app.property.caution_fee,
                    start_date=start,
                    end_date=start.replace(year=start.year + 1),
                    status='active',
                )
                # Mark property rented
                app.property.status = 'rented'
                app.property.save(update_fields=['status'])

                # Generate 12-month rent schedule if none exists
                monthly = (Decimal(agreement.rent_amount) / Decimal('12')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                total_scheduled = Decimal('0.00')
                for i in range(12):
                    due = agreement.start_date + relativedelta(months=i)
                    amount = monthly
                    total_scheduled += amount
                    RentPayment.objects.create(
                        rental_agreement=agreement,
                        amount=amount,
                        due_date=due,
                        is_paid=False,
                        is_late=False,
                    )
                # Adjust last installment if rounding drift
                drift = Decimal(agreement.rent_amount) - total_scheduled
                if drift != 0:
                    last = agreement.rent_payments.order_by('due_date').last()
                    if last:
                        last.amount = (Decimal(last.amount) + drift).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                        last.save(update_fields=['amount'])
            except Exception:
                agreement = None

        # Notify tenant
        Notification.objects.create(
            user=app.tenant,
            notification_type='new_message',
            title='Application approved',
            message=f'Your application for {app.property.title} was approved.',
            link='/applications'
        )
        try:
            send_mail(
                subject='Your rental application was approved',
                message=f'Good news! Your application for "{app.property.title}" was approved.\n\n{message}',
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@myrentstay.com'),
                recipient_list=[app.tenant.email] if app.tenant.email else [],
                fail_silently=True,
            )
        except Exception:
            pass
        return Response(self.get_serializer(app).data)


class PropertyVisitViewSet(viewsets.ModelViewSet):
    """API endpoint for property visit bookings"""
    serializer_class = PropertyVisitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'user_type', '') == 'landlord':
            return PropertyVisit.objects.filter(landlord=user).select_related('property', 'tenant', 'landlord')
        return PropertyVisit.objects.filter(tenant=user).select_related('property', 'tenant', 'landlord')

    def perform_create(self, serializer):
        obj = serializer.save()
        # Notify landlord
        try:
            from messaging.models import Notification
            Notification.objects.create(
                user=obj.landlord,
                notification_type='new_inquiry',
                title='New visit request',
                message=f'{obj.tenant.full_name} requested a visit for {obj.property.title}',
                link=f'/properties/{obj.property.id}'
            )
        except Exception:
            pass

    @action(detail=True, methods=['post'])
    def set_status(self, request, pk=None):
        visit = self.get_object()
        user = request.user
        new_status = (request.data or {}).get('status', '').strip().lower()
        allowed = {'approved', 'declined', 'cancelled', 'completed'}
        if new_status not in allowed:
            return Response({'detail': 'Invalid status.'}, status=status.HTTP_400_BAD_REQUEST)
        # Landlord can approve/decline/complete; tenant can cancel
        if new_status == 'cancelled':
            if visit.tenant_id != user.id:
                return Response({'detail': 'Only tenant can cancel.'}, status=status.HTTP_403_FORBIDDEN)
        else:
            if visit.landlord_id != user.id:
                return Response({'detail': 'Only landlord can update this status.'}, status=status.HTTP_403_FORBIDDEN)
        visit.status = new_status
        visit.save(update_fields=['status', 'updated_at'])
        # Notify counterparty
        try:
            from messaging.models import Notification
            target = visit.tenant if user.id == visit.landlord_id else visit.landlord
            Notification.objects.create(
                user=target,
                notification_type='new_inquiry',
                title='Visit status updated',
                message=f'Visit for {visit.property.title} is now {new_status}.',
                link=f'/properties/{visit.property.id}'
            )
        except Exception:
            pass
        return Response(PropertyVisitSerializer(visit, context={'request': request}).data)

    @action(detail=True, methods=['post'])
    def reschedule(self, request, pk=None):
        visit = self.get_object()
        user = request.user
        if visit.landlord_id != user.id:
            return Response({'detail': 'Only landlord can reschedule.'}, status=status.HTTP_403_FORBIDDEN)
        new_dt = (request.data or {}).get('scheduled_at')
        if not new_dt:
            return Response({'detail': 'scheduled_at is required (ISO datetime).'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            from django.utils.dateparse import parse_datetime
            dt = parse_datetime(new_dt)
            if not dt:
                raise ValueError('Invalid datetime format')
        except Exception as e:
            return Response({'detail': f'Invalid datetime: {e}'}, status=status.HTTP_400_BAD_REQUEST)
        visit.scheduled_at = dt
        visit.status = 'approved'
        visit.save(update_fields=['scheduled_at', 'status', 'updated_at'])
        # Notify tenant
        try:
            from messaging.models import Notification
            Notification.objects.create(
                user=visit.tenant,
                notification_type='new_inquiry',
                title='Visit rescheduled',
                message=f'Your visit for {visit.property.title} was rescheduled.',
                link=f'/properties/{visit.property.id}'
            )
        except Exception:
            pass
        return Response(PropertyVisitSerializer(visit, context={'request': request}).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        app = self.get_object()
        if app.landlord_id != request.user.id:
            return Response({'detail': 'Only the landlord can reject.'}, status=status.HTTP_403_FORBIDDEN)
        message = request.data.get('response_message', '')
        app.status = 'rejected'
        app.response_message = message
        app.save(update_fields=['status', 'response_message', 'updated_at'])

        Notification.objects.create(
            user=app.tenant,
            notification_type='new_message',
            title='Application rejected',
            message=f'Your application for {app.property.title} was rejected.',
            link='/applications'
        )
        try:
            send_mail(
                subject='Your rental application was rejected',
                message=f'We are sorry. Your application for "{app.property.title}" was rejected.\n\n{message}',
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@myrentstay.com'),
                recipient_list=[app.tenant.email] if app.tenant.email else [],
                fail_silently=True,
            )
        except Exception:
            pass
        return Response(self.get_serializer(app).data)
