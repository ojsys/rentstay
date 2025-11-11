from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.utils import timezone

from .models import Conversation, Message, Notification
from properties.models import Property, PropertyDailyStat
from django.db import models
from .serializers import ConversationSerializer, MessageSerializer, NotificationSerializer
from properties.models import Property


class ConversationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = (
            Conversation.objects
            .filter(participants=request.user)
            .select_related('property')
            .prefetch_related('participants')
            .order_by('-updated_at')
        )
        # Attach last message efficiently
        last_map = {}
        from django.db.models import OuterRef, Subquery
        last_qs = Message.objects.filter(conversation=OuterRef('pk')).order_by('-created_at')
        # We can't annotate full objects, so fetch separately
        convos = list(qs)
        msg_map = {}
        for m in Message.objects.filter(conversation__in=convos).select_related('sender').order_by('conversation_id', '-created_at'):
            # keep first (newest) per conversation
            if m.conversation_id not in msg_map:
                msg_map[m.conversation_id] = m
        for c in convos:
            setattr(c, '_last_message', msg_map.get(c.id))
        data = ConversationSerializer(convos, many=True, context={'request': request}).data
        return Response(data)


class ConversationMessagesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, conversation_id):
        convo = get_object_or_404(Conversation, id=conversation_id)
        if not convo.participants.filter(id=request.user.id).exists():
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        qs = convo.messages.select_related('sender').order_by('created_at')

        # Mark other participants' messages as read when fetched
        qs.filter(~Q(sender=request.user), is_read=False).update(is_read=True)

        data = MessageSerializer(qs, many=True, context={'request': request}).data
        return Response(data)

    def post(self, request, conversation_id):
        convo = get_object_or_404(Conversation, id=conversation_id)
        if not convo.participants.filter(id=request.user.id).exists():
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

        content = request.data.get('content', '').strip()
        if not content:
            return Response({"detail": "Message content is required."}, status=status.HTTP_400_BAD_REQUEST)

        msg = Message.objects.create(conversation=convo, sender=request.user, content=content)
        # Create notifications for other participants
        others = convo.participants.exclude(id=request.user.id)
        Notification.objects.bulk_create([
            Notification(
                user=u,
                notification_type='new_message',
                title=f"New message in {convo.property.title}",
                message=content[:140],
                link=f"/messages?conversation={convo.id}",
            ) for u in others
        ])

        # Update convo updated timestamp
        convo.save()  # auto updates updated_at

        return Response(MessageSerializer(msg, context={'request': request}).data, status=status.HTTP_201_CREATED)


class NotificationsListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        only_unread = request.query_params.get('unread') in ['1', 'true', 'True']
        qs = Notification.objects.filter(user=request.user)
        if only_unread:
            qs = qs.filter(is_read=False)
        qs = qs.order_by('-created_at')
        data = NotificationSerializer(qs, many=True).data
        return Response(data)


class NotificationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, notification_id):
        notif = get_object_or_404(Notification, id=notification_id, user=request.user)
        is_read = request.data.get('is_read')
        if isinstance(is_read, bool):
            notif.is_read = is_read
            notif.save(update_fields=['is_read'])
        return Response(NotificationSerializer(notif).data)


class StartConversationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Create or fetch a conversation for a property between current user and landlord"""
        property_id = request.data.get('property_id')
        if not property_id:
            return Response({"detail": "property_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            prop = Property.objects.select_related('landlord').get(id=property_id)
        except Property.DoesNotExist:
            return Response({"detail": "Property not found"}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        landlord = prop.landlord

        # Ensure a conversation exists
        convo = (
            Conversation.objects
            .filter(property=prop, participants=user)
            .filter(participants=landlord)
            .first()
        )
        if not convo:
            convo = Conversation.objects.create(property=prop)
            convo.participants.add(user, landlord)
            convo.save()
            try:
                # Increment inquiries count on first conversation creation and daily stat
                Property.objects.filter(id=prop.id).update(inquiries_count=models.F('inquiries_count') + 1)
                today = timezone.now().date()
                stat, _ = PropertyDailyStat.objects.get_or_create(property=prop, date=today)
                PropertyDailyStat.objects.filter(pk=stat.pk).update(inquiries=models.F('inquiries') + 1)
            except Exception:
                pass

        return Response(ConversationSerializer(convo, context={'request': request}).data, status=status.HTTP_201_CREATED)
