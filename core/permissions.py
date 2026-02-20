"""
Role-based access control utilities for ECD Dashboard
"""

from functools import wraps
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required


def require_governance_level(*allowed_levels):
    """
    Decorator to restrict view access based on user's governance level.
    Usage: @require_governance_level('aww', 'sector')
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            try:
                user_level = request.user.profile.governance_level
                if user_level not in allowed_levels:
                    return HttpResponseForbidden(
                        f"Access denied. Required governance levels: {', '.join(allowed_levels)}"
                    )
            except AttributeError:
                return HttpResponseForbidden("User profile not found.")
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def get_user_governance_level(user):
    """Get the governance level of a user."""
    try:
        return user.profile.governance_level
    except AttributeError:
        return None


def get_user_location_context(user):
    """Get location context based on user's governance level."""
    profile = getattr(user, 'profile', None)
    if not profile:
        return {}
    
    return {
        'governance_level': profile.governance_level,
        'anganwadi_centre': profile.anganwadi_centre,
        'sector_name': profile.sector_name,
        'mandal_name': profile.mandal_name,
        'district_name': profile.district_name,
        'state_name': profile.state_name,
    }
