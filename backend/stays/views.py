from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from .models import Listing, BlockedDate, Booking
from .serializers import ListingSerializer, BlockedDateSerializer, BookingSerializer, ListingImageSerializer
from .models import ListingImage
from payments.paystack import paystack
from payments.models import Payment
from messaging.models import Conversation, Message, Notification


class ListingViewSet(viewsets.ModelViewSet):
    serializer_class = ListingSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = Listing.objects.select_related('owner', 'property')
        params = self.request.query_params
        mine = params.get('mine') in ['1', 'true', 'True']
        lt = params.get('type')
        max_rate = params.get('max_rate')
        city = params.get('city')
        status_q = params.get('status')
        q = params.get('q')

        method = self.request.method.lower()
        action = getattr(self, 'action', None)

        # List endpoint: allow public to see only published listings
        if method == 'get' and action == 'list':
            if mine and self.request.user.is_authenticated and not getattr(self.request.user, 'is_staff', False):
                qs = qs.filter(owner=self.request.user)
                if status_q in ['draft', 'published', 'suspended']:
                    qs = qs.filter(status=status_q)
            else:
                # Public listings only (or staff sees all)
                if getattr(self.request.user, 'is_staff', False):
                    pass  # staff sees all
                else:
                    qs = qs.filter(is_published=True, status='published')
            # Filters
            if lt:
                qs = qs.filter(listing_type=lt)
            if max_rate:
                qs = qs.filter(nightly_rate__lte=max_rate)
            if city:
                qs = qs.filter(
                    Q(property__lga__name__icontains=city)
                    | Q(property__state__name__icontains=city)
                    | Q(property__area__icontains=city)
                )
            if q:
                qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
            return qs.order_by('-created_at')

        # Detail/other actions accessed via GET (e.g., retrieve, availability, quote, blocked GET, images GET)
        if method == 'get':
            if getattr(self.request.user, 'is_staff', False):
                return qs.order_by('-created_at')
            # Allow public to access published listings; owners can access their own even if draft
            return qs.filter(Q(is_published=True, status='published') | Q(owner=self.request.user)).order_by('-created_at')

        # Non-GET (mutating) requests: restrict to owner's listings unless staff
        if getattr(self.request.user, 'is_staff', False):
            return qs.order_by('-created_at')
        if self.request.user.is_authenticated:
            return qs.filter(owner=self.request.user).order_by('-created_at')
        return Listing.objects.none()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user, status='draft')

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        listing = self.get_object()
        if listing.owner_id != request.user.id and not getattr(request.user, 'is_staff', False):
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        # Require host verification unless staff
        if not getattr(listing.owner, 'is_verified', False) and not getattr(request.user, 'is_staff', False):
            return Response({'detail': 'Host verification required before publishing.'}, status=status.HTTP_400_BAD_REQUEST)
        listing.is_published = True
        listing.status = 'published'
        listing.save(update_fields=['is_published', 'status', 'updated_at'])
        return Response(ListingSerializer(listing, context={'request': request}).data)

    @action(detail=True, methods=['post'])
    def unpublish(self, request, pk=None):
        listing = self.get_object()
        if listing.owner_id != request.user.id and not getattr(request.user, 'is_staff', False):
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        listing.is_published = False
        listing.status = 'draft'
        listing.save(update_fields=['is_published', 'status', 'updated_at'])
        return Response(ListingSerializer(listing, context={'request': request}).data)

    @action(detail=True, methods=['get'])
    def availability(self, request, pk=None):
        listing = self.get_object()
        start = request.query_params.get('start')
        end = request.query_params.get('end')
        blocks = BlockedDate.objects.filter(listing=listing)
        data = BlockedDateSerializer(blocks, many=True).data
        # Busy ranges from confirmed bookings
        busy = Booking.objects.filter(listing=listing, status='confirmed')
        busy_ranges = [{'start_date': str(b.check_in), 'end_date': str(b.check_out)} for b in busy]
        return Response({'blocked': data, 'busy': busy_ranges})

    @action(detail=True, methods=['get', 'post', 'delete'], url_path='blocked')
    def blocked(self, request, pk=None):
        """Manage blocked dates for a listing (host only for POST/DELETE)."""
        listing = self.get_object()
        if request.method.lower() == 'get':
            blocks = BlockedDate.objects.filter(listing=listing)
            return Response(BlockedDateSerializer(blocks, many=True).data)

        # Host perms
        if listing.owner_id != request.user.id and not getattr(request.user, 'is_staff', False):
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

        if request.method.lower() == 'post':
            start = request.data.get('start_date')
            end = request.data.get('end_date')
            if not start or not end:
                return Response({'detail': 'start_date and end_date required'}, status=400)
            try:
                from datetime import date
                s = date.fromisoformat(start)
                e = date.fromisoformat(end)
            except Exception:
                return Response({'detail': 'Invalid date format'}, status=400)
            if e < s:
                return Response({'detail': 'end_date must be after start_date'}, status=400)
            bd = BlockedDate.objects.create(listing=listing, start_date=s, end_date=e, note=request.data.get('note', ''))
            return Response(BlockedDateSerializer(bd).data, status=201)

        # delete
        block_id = request.data.get('id') or request.query_params.get('id')
        if not block_id:
            return Response({'detail': 'id required'}, status=400)
        try:
            bd = BlockedDate.objects.get(id=block_id, listing=listing)
        except BlockedDate.DoesNotExist:
            return Response({'detail': 'Not found'}, status=404)
        bd.delete()
        return Response(status=204)

    @action(detail=True, methods=['get', 'post'], url_path='images')
    def images(self, request, pk=None):
        listing = self.get_object()
        if request.method.lower() == 'get':
            imgs = listing.images.all()
            return Response(ListingImageSerializer(imgs, many=True, context={'request': request}).data)
        # POST upload
        if listing.owner_id != request.user.id and not getattr(request.user, 'is_staff', False):
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        file = request.FILES.get('image')
        if not file:
            return Response({'detail': 'No file uploaded (field name: image).'}, status=400)
        is_primary = str(request.data.get('is_primary', '')).lower() in ['1', 'true', 'yes']
        img = ListingImage.objects.create(listing=listing, image=file, is_primary=is_primary)
        if is_primary:
            ListingImage.objects.filter(listing=listing).exclude(id=img.id).update(is_primary=False)
        return Response(ListingImageSerializer(img, context={'request': request}).data, status=201)

    @action(detail=True, methods=['delete'], url_path='images/(?P<image_id>[^/.]+)')
    def delete_image(self, request, pk=None, image_id=None):
        listing = self.get_object()
        if listing.owner_id != request.user.id and not getattr(request.user, 'is_staff', False):
            return Response({'detail': 'Forbidden'}, status=403)
        try:
            img = ListingImage.objects.get(id=image_id, listing=listing)
        except ListingImage.DoesNotExist:
            return Response({'detail': 'Not found'}, status=404)
        img.delete()
        return Response(status=204)

    @action(detail=True, methods=['post'], url_path='images/(?P<image_id>[^/.]+)/set_primary')
    def set_primary(self, request, pk=None, image_id=None):
        listing = self.get_object()
        if listing.owner_id != request.user.id and not getattr(request.user, 'is_staff', False):
            return Response({'detail': 'Forbidden'}, status=403)
        try:
            img = ListingImage.objects.get(id=image_id, listing=listing)
        except ListingImage.DoesNotExist:
            return Response({'detail': 'Not found'}, status=404)
        ListingImage.objects.filter(listing=listing).update(is_primary=False)
        img.is_primary = True
        img.save(update_fields=['is_primary'])
        return Response(ListingImageSerializer(img, context={'request': request}).data)

    @action(detail=True, methods=['post'], url_path='images/reorder')
    def reorder_images(self, request, pk=None):
        listing = self.get_object()
        if listing.owner_id != request.user.id and not getattr(request.user, 'is_staff', False):
            return Response({'detail': 'Forbidden'}, status=403)
        order = request.data.get('order')
        if not isinstance(order, list):
            return Response({'detail': 'order must be a list of image IDs'}, status=400)
        # Set order according to array index
        mapping = {int(img_id): idx for idx, img_id in enumerate(order)}
        imgs = ListingImage.objects.filter(listing=listing, id__in=order)
        for img in imgs:
            img.order = mapping.get(img.id, img.order)
            img.save(update_fields=['order'])
        return Response({'status': 'ok'})

    @action(detail=True, methods=['get'])
    def quote(self, request, pk=None):
        listing = self.get_object()
        check_in = request.query_params.get('check_in')
        check_out = request.query_params.get('check_out')
        if not check_in or not check_out:
            return Response({'detail': 'check_in and check_out are required (YYYY-MM-DD).'}, status=400)
        from datetime import date
        try:
            ci = date.fromisoformat(check_in)
            co = date.fromisoformat(check_out)
        except Exception:
            return Response({'detail': 'Invalid date format.'}, status=400)
        nights = (co - ci).days
        if nights <= 0:
            return Response({'detail': 'check_out must be after check_in'}, status=400)
        if nights < listing.min_nights or nights > listing.max_nights:
            return Response({'detail': f'Nights must be between {listing.min_nights} and {listing.max_nights}'}, status=400)
        # Guest verification requirement
        if listing.require_guest_verification and not getattr(request.user, 'is_verified', False):
            return Response({'detail': 'Guest verification required to book this listing.'}, status=403)
        # Check conflicts
        conflict = Booking.objects.filter(listing=listing, status='confirmed').filter(check_in__lt=co, check_out__gt=ci).exists()
        if conflict:
            return Response({'detail': 'Dates not available'}, status=409)
        blocked = BlockedDate.objects.filter(listing=listing, start_date__lt=co, end_date__gt=ci).exists()
        if blocked:
            return Response({'detail': 'Dates are blocked'}, status=409)

        subtotal = (Decimal(listing.nightly_rate) * Decimal(nights)).quantize(Decimal('0.01'))
        cleaning = Decimal(listing.cleaning_fee).quantize(Decimal('0.01'))
        service = (subtotal * Decimal(listing.service_fee_rate) / Decimal('100')).quantize(Decimal('0.01'))
        total = (subtotal + cleaning + service).quantize(Decimal('0.01'))
        return Response({'nights': nights, 'amount_subtotal': str(subtotal), 'cleaning_fee': str(cleaning), 'service_fee': str(service), 'amount_total': str(total)})


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        role = self.request.query_params.get('role')
        if role == 'host':
            return Booking.objects.filter(listing__owner=user).select_related('listing', 'guest')
        return Booking.objects.filter(guest=user).select_related('listing', 'guest')

    def create(self, request, *args, **kwargs):
        user = request.user
        ser = BookingSerializer(data=request.data, context={'request': request})
        ser.is_valid(raise_exception=True)
        listing_id = ser.validated_data['listing_id']
        from datetime import date
        ci = request.data.get('check_in')
        co = request.data.get('check_out')
        try:
            ci_d = date.fromisoformat(ci)
            co_d = date.fromisoformat(co)
        except Exception:
            return Response({'detail': 'Invalid date format.'}, status=400)
        listing = Listing.objects.get(id=listing_id)
        nights = (co_d - ci_d).days
        if nights <= 0:
            return Response({'detail': 'check_out must be after check_in'}, status=400)
        if nights < listing.min_nights or nights > listing.max_nights:
            return Response({'detail': f'Nights must be between {listing.min_nights} and {listing.max_nights}'}, status=400)
        # Conflicts
        if Booking.objects.filter(listing=listing, status='confirmed').filter(check_in__lt=co_d, check_out__gt=ci_d).exists():
            return Response({'detail': 'Dates not available'}, status=409)
        if BlockedDate.objects.filter(listing=listing, start_date__lt=co_d, end_date__gt=ci_d).exists():
            return Response({'detail': 'Dates are blocked'}, status=409)

        subtotal = (Decimal(listing.nightly_rate) * Decimal(nights)).quantize(Decimal('0.01'))
        cleaning = Decimal(listing.cleaning_fee).quantize(Decimal('0.01'))
        service = (subtotal * Decimal(listing.service_fee_rate) / Decimal('100')).quantize(Decimal('0.01'))
        total = (subtotal + cleaning + service).quantize(Decimal('0.01'))

        booking = Booking.objects.create(
            listing=listing,
            guest=user,
            check_in=ci_d,
            check_out=co_d,
            nights=nights,
            amount_subtotal=subtotal,
            cleaning_fee=cleaning,
            service_fee=service,
            amount_total=total,
            status='pending',
            guest_full_name=request.data.get('guest_full_name', ''),
            guest_phone=request.data.get('guest_phone', ''),
            guest_note=request.data.get('guest_note', ''),
        )

        # Create conversation + notify host
        if listing.property and listing.owner_id:
            convo, _ = Conversation.objects.get_or_create(property=listing.property)
            convo.participants.add(listing.owner, user)
            Message.objects.create(conversation=convo, sender=user, content=f'Requested stay: {ci} to {co} for {nights} night(s).\nName: {booking.guest_full_name}\nPhone: {booking.guest_phone}\nNote: {booking.guest_note}')
            Notification.objects.create(user=listing.owner, notification_type='new_message', title='New stay request', message=f'{user.full_name} requested to book {listing.title}', link=f'/messages?conversation={convo.id}')

        return Response({'booking': BookingSerializer(booking, context={'request': request}).data}, status=201)

    @action(detail=True, methods=['post'])
    def set_status(self, request, pk=None):
        booking = self.get_object()
        user = request.user
        new_status = request.data.get('status', '').strip().lower()
        allowed = {'approved', 'confirmed', 'cancelled_guest', 'cancelled_host', 'completed'}
        if new_status not in allowed:
            return Response({'detail': 'Invalid status'}, status=400)
        if new_status in {'approved', 'cancelled_host', 'confirmed'} and booking.listing.owner_id != user.id:
            return Response({'detail': 'Only host can update to this status'}, status=403)
        if new_status == 'cancelled_guest' and booking.guest_id != user.id:
            return Response({'detail': 'Only guest can cancel their booking'}, status=403)
        booking.status = new_status
        booking.save(update_fields=['status', 'updated_at'])
        return Response(BookingSerializer(booking, context={'request': request}).data)

    @action(detail=True, methods=['post'], url_path='init_payment')
    def init_payment(self, request, pk=None):
        booking = self.get_object()
        user = request.user
        # Only guest can initialize
        if booking.guest_id != user.id:
            return Response({'detail': 'Forbidden'}, status=403)
        # Allow when approved or instant_book
        if booking.status not in ['approved', 'pending']:
            return Response({'detail': 'Cannot pay for this booking'}, status=400)
        if booking.status == 'pending' and not booking.listing.instant_book:
            return Response({'detail': 'Host approval required before payment'}, status=400)
        # Create payment if not exists
        if not booking.payment:
            payment = Payment.objects.create(
                user=user,
                payment_type='stay',
                amount=booking.amount_total,
                description=f'Stay booking for {booking.listing.title}',
                metadata={'booking_id': booking.id, 'listing_id': booking.listing.id}
            )
            ps = paystack.initialize_transaction(email=user.email, amount=booking.amount_total, reference=str(payment.reference), metadata=payment.metadata)
            if not ps.get('success'):
                return Response({'detail': ps.get('error', 'Payment initialization failed')}, status=502)
            payload = ps['data'].get('data', {})
            payment.authorization_url = payload.get('authorization_url')
            payment.paystack_access_code = payload.get('access_code')
            payment.paystack_reference = payload.get('reference')
            payment.save()
            booking.payment = payment
            booking.save(update_fields=['payment'])
        return Response({'authorization_url': booking.payment.authorization_url, 'reference': str(booking.payment.reference)})
