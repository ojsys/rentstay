from django.urls import path
from .views import ConversationsView, ConversationMessagesView, NotificationsListView, NotificationDetailView, StartConversationView

app_name = 'messaging'

urlpatterns = [
    path('messaging/conversations/', ConversationsView.as_view(), name='conversations'),
    path('messaging/conversations/start/', StartConversationView.as_view(), name='conversation-start'),
    path('messaging/conversations/<int:conversation_id>/messages/', ConversationMessagesView.as_view(), name='conversation-messages'),
    path('messaging/notifications/', NotificationsListView.as_view(), name='notifications'),
    path('messaging/notifications/<int:notification_id>/', NotificationDetailView.as_view(), name='notification-detail'),
]
