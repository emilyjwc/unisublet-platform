from .models import Notification


def notification_context(request):
    if request.user.is_authenticated:
        notifications = Notification.objects.filter(user=request.user, is_read=False, shown=False)
        return {
            'unread_count': notifications.count(),
            'unread_notifications': notifications,
        }
    return {}
