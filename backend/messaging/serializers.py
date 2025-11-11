from rest_framework import serializers
from .models import Conversation, Message, Notification
from properties.serializers import PropertyListSerializer
from users.serializers import UserSerializer


class ConversationSerializer(serializers.ModelSerializer):
    property = PropertyListSerializer(read_only=True)
    participants = UserSerializer(many=True, read_only=True)
    last_message = serializers.SerializerMethodField()
    last_message_at = serializers.SerializerMethodField()
    last_sender = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'property', 'participants', 'last_message', 'last_message_at', 'last_sender', 'created_at', 'updated_at']

    def get_last_message(self, obj):
        msg = getattr(obj, '_last_message', None)
        if msg is None:
            msg = obj.messages.order_by('-created_at').first()
        return msg.content if msg else None

    def get_last_message_at(self, obj):
        msg = getattr(obj, '_last_message', None)
        if msg is None:
            msg = obj.messages.order_by('-created_at').first()
        return msg.created_at if msg else None

    def get_last_sender(self, obj):
        msg = getattr(obj, '_last_message', None)
        if msg is None:
            msg = obj.messages.select_related('sender').order_by('-created_at').first()
        return UserSerializer(getattr(msg, 'sender', None)).data if msg else None


class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'conversation', 'sender', 'content', 'is_read', 'created_at']
        read_only_fields = ['conversation', 'sender', 'is_read', 'created_at']


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'notification_type', 'title', 'message', 'is_read', 'link', 'created_at']
        read_only_fields = ['notification_type', 'title', 'message', 'link', 'created_at']
