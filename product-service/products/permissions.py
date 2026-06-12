import os

import jwt
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminOrStaffOrReadOnly(BasePermission):
    """Admin and staff can write; anyone can read."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        auth = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth.startswith('Bearer '):
            return False
        try:
            token = auth.split(' ')[1]
            secret = os.getenv('SECRET_KEY', 'django-dev-secret-key-change-in-production')
            payload = jwt.decode(token, secret, algorithms=['HS256'])
            role = payload.get('role', '')
            return role in ('admin', 'staff')
        except Exception:
            return False


class IsAdminOnly(BasePermission):
    def has_permission(self, request, view):
        auth = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth.startswith('Bearer '):
            return False
        try:
            token = auth.split(' ')[1]
            secret = os.getenv('SECRET_KEY', 'django-dev-secret-key-change-in-production')
            payload = jwt.decode(token, secret, algorithms=['HS256'])
            return payload.get('role') == 'admin'
        except Exception:
            return False
