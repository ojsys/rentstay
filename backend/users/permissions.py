from rest_framework.permissions import BasePermission


class IsTenant(BasePermission):
    """Allows access only to users with user_type='tenant'"""

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, 'user_type', None) == 'tenant')


class IsLandlord(BasePermission):
    """Allows access only to users with user_type='landlord'"""

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, 'user_type', None) == 'landlord')

