from django.db import models
from django.conf import settings


class Conversation(models.Model):
    """Conversation between landlord and tenant"""

    property = models.ForeignKey('properties.Property', on_delete=models.CASCADE, related_name='conversations')
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='conversations')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        participants_str = ', '.join([p.full_name for p in self.participants.all()[:2]])
        return f"Conversation: {participants_str} - {self.property.title}"


class Message(models.Model):
    """Individual messages in conversations"""

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Message from {self.sender.full_name} at {self.created_at}"


class Notification(models.Model):
    """Notifications for users"""

    NOTIFICATION_TYPES = (
        ('new_message', 'New Message'),
        ('payment_reminder', 'Payment Reminder'),
        ('maintenance_update', 'Maintenance Update'),
        ('property_approved', 'Property Approved'),
        ('new_inquiry', 'New Inquiry'),
        ('rent_due', 'Rent Due'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=25, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)

    link = models.URLField(blank=True, null=True, help_text='Link to relevant page')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_notification_type_display()} for {self.user.full_name}"
