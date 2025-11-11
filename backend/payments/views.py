from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db import transaction

from .models import Payment, RentPayment, CautionFeePool
from .serializers import PaymentSerializer, InitializePaymentSerializer, RentPaymentSerializer
from properties.models import RentalAgreement
from users.permissions import IsTenant
from .paystack import paystack
from django.conf import settings


class InitializePaymentView(APIView):
    permission_classes = [IsAuthenticated, IsTenant]

    @transaction.atomic
    def post(self, request):
        user = request.user
        # Sanity check for Paystack keys
        if not settings.PAYSTACK_SECRET_KEY or not settings.PAYSTACK_PUBLIC_KEY:
            return Response({
                "detail": "Paystack keys not configured. Please set PAYSTACK_SECRET_KEY and PAYSTACK_PUBLIC_KEY in environment."
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        serializer = InitializePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment_type = serializer.validated_data['payment_type']
        agreement_id = serializer.validated_data.get('agreement_id')
        amount = serializer.validated_data.get('amount')
        description = serializer.validated_data.get('description', '')

        # Resolve agreement
        agreement = None
        if payment_type in ['rent', 'caution_fee']:
            if agreement_id:
                agreement = RentalAgreement.objects.filter(id=agreement_id, tenant=user).select_related('property').first()
            else:
                agreement = RentalAgreement.objects.filter(tenant=user, status='active').select_related('property').order_by('-created_at').first()
            if not agreement:
                return Response({"detail": "No matching rental agreement found."}, status=status.HTTP_400_BAD_REQUEST)

        # Determine amount and metadata
        metadata = {"user_id": user.id, "payment_type": payment_type}
        rent_payment = None

        if payment_type == 'rent':
            if not amount:
                rent_payment = (
                    RentPayment.objects
                    .filter(rental_agreement=agreement, is_paid=False)
                    .order_by('due_date')
                    .first()
                )
                if rent_payment:
                    amount = rent_payment.amount
                    metadata['rent_payment_id'] = rent_payment.id
                    description = description or f"Rent payment due {rent_payment.due_date}"
                else:
                    amount = agreement.rent_amount
                    description = description or "Rent payment"
        elif payment_type == 'caution_fee':
            if agreement.caution_fee_paid:
                return Response({"detail": "Caution fee already paid."}, status=status.HTTP_400_BAD_REQUEST)
            amount = amount or agreement.caution_fee
            description = description or "Caution fee"

        # Create Payment record
        payment = Payment.objects.create(
            user=user,
            payment_type=payment_type,
            amount=amount,
            description=description,
            metadata={**metadata, "agreement_id": agreement.id if agreement else None},
        )

        # Initialize Paystack
        ps = paystack.initialize_transaction(
            email=user.email,
            amount=amount,
            reference=str(payment.reference),
            metadata=payment.metadata,
        )

        if not ps.get('success'):
            return Response({"detail": ps.get('error', 'Payment initialization failed')}, status=status.HTTP_502_BAD_GATEWAY)

        payload = ps['data']  # full response
        # Expected structure: payload['data'] has authorization_url, access_code, reference
        data = payload.get('data', {})
        payment.authorization_url = data.get('authorization_url')
        payment.paystack_access_code = data.get('access_code')
        payment.paystack_reference = data.get('reference')
        payment.save()

        return Response({
            'authorization_url': payment.authorization_url,
            'reference': str(payment.reference),
            'payment': PaymentSerializer(payment).data,
        }, status=status.HTTP_201_CREATED)


class VerifyPaymentView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def get(self, request, reference):
        user = request.user
        # Verify with Paystack
        result = paystack.verify_transaction(reference)
        if not result.get('success'):
            return Response({"detail": result.get('error', 'Verification failed')}, status=status.HTTP_400_BAD_REQUEST)

        # Find Payment by our reference or paystack reference
        payment = (
            Payment.objects.filter(reference=reference, user=user).first() or
            Payment.objects.filter(paystack_reference=reference, user=user).first()
        )
        if not payment:
            return Response({"detail": "Payment not found."}, status=status.HTTP_404_NOT_FOUND)

        # Mark as paid if not already
        if payment.status != 'success':
            payment.status = 'success'
            payment.paid_at = timezone.now()
            payment.save()

            # Post-processing
            agreement_id = payment.metadata.get('agreement_id')
            if agreement_id:
                try:
                    agreement = RentalAgreement.objects.get(id=agreement_id)
                except RentalAgreement.DoesNotExist:
                    agreement = None

                if payment.payment_type == 'rent' and agreement:
                    rent_payment_id = payment.metadata.get('rent_payment_id')
                    if rent_payment_id:
                        try:
                            rp = RentPayment.objects.get(id=rent_payment_id)
                            rp.is_paid = True
                            rp.paid_date = timezone.now()
                            rp.payment = payment
                            rp.save()
                        except RentPayment.DoesNotExist:
                            pass
                elif payment.payment_type == 'caution_fee' and agreement:
                    if not agreement.caution_fee_paid:
                        agreement.caution_fee_paid = True
                        agreement.save()
                    # Ensure CautionFeePool exists
                    CautionFeePool.objects.get_or_create(
                        tenant=user,
                        rental_agreement=agreement,
                        defaults={
                            'payment': payment,
                            'amount_deposited': payment.amount,
                        }
                    )
            # Stays booking fulfillment
            booking_id = payment.metadata.get('booking_id')
            if booking_id and payment.payment_type == 'stay':
                try:
                    from stays.models import Booking
                    booking = Booking.objects.get(id=booking_id)
                    booking.status = 'confirmed'
                    booking.payment = payment
                    booking.save(update_fields=['status', 'payment', 'updated_at'])
                    # notify host and guest
                    try:
                        from messaging.models import Conversation, Message, Notification
                        if booking.listing.property:
                            convo, _ = Conversation.objects.get_or_create(property=booking.listing.property)
                            convo.participants.add(booking.listing.owner, user)
                            Message.objects.create(conversation=convo, sender=user, content=f'Payment confirmed for stay {booking.check_in} - {booking.check_out}.')
                            Notification.objects.create(user=booking.listing.owner, notification_type='new_message', title='Stay booking confirmed', message=f'Booking confirmed for {booking.listing.title}', link=f'/messages?conversation={convo.id}')
                    except Exception:
                        pass
                except Exception:
                    pass

        return Response({'success': True, 'payment': PaymentSerializer(payment).data})


class PaymentHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Payment.objects.filter(user=request.user).order_by('-created_at')
        data = PaymentSerializer(qs, many=True).data
        return Response(data)


class CautionFeeStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, agreement_id):
        try:
            agreement = RentalAgreement.objects.get(id=agreement_id, tenant=request.user)
        except RentalAgreement.DoesNotExist:
            return Response({"detail": "Agreement not found."}, status=status.HTTP_404_NOT_FOUND)

        pool = getattr(agreement, 'caution_pool', None)
        if pool:
            try:
                pool.calculate_interest()
            except Exception:
                pass
            return Response({
                'paid': True,
                'principal': str(pool.amount_deposited),
                'interest_accrued': str(pool.interest_earned),
                'refundable_amount': str(pool.total_amount),
                'is_refunded': pool.is_refunded,
            })

        return Response({
            'paid': bool(agreement.caution_fee_paid),
            'expected': str(agreement.caution_fee),
        })


class RentPaymentsByAgreementView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, agreement_id):
        from properties.models import RentalAgreement
        try:
            ag = RentalAgreement.objects.get(id=agreement_id)
        except RentalAgreement.DoesNotExist:
            return Response({'detail': 'Agreement not found'}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        if ag.tenant_id != user.id and ag.landlord_id != user.id:
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

        qs = RentPayment.objects.filter(rental_agreement=ag).order_by('due_date')
        data = RentPaymentSerializer(qs, many=True).data
        return Response(data)
