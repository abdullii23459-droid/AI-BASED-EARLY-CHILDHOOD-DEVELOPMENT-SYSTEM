from django.db import models
from django.contrib.auth.models import User

# User Role Choices for ECD Dashboard
GOVERNANCE_LEVELS = [
    ('aww', 'Anganwadi Centre (AWW)'),
    ('sector', 'Sector Supervisor'),
    ('mandal', 'Mandal / CDPO'),
    ('district', 'District Officer'),
    ('state', 'State-Level Strategic'),
]


class UserProfile(models.Model):
    """Extended user profile to track governance levels and dashboard access."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    governance_level = models.CharField(
        max_length=20,
        choices=GOVERNANCE_LEVELS,
        default='aww',
        help_text='Hierarchical governance level for dashboard access'
    )
    anganwadi_centre = models.CharField(
        max_length=100,
        blank=True,
        help_text='Name of the Anganwadi Centre (for AWW level users)'
    )
    sector_name = models.CharField(
        max_length=100,
        blank=True,
        help_text='Sector name (for Supervisor level users)'
    )
    mandal_name = models.CharField(
        max_length=100,
        blank=True,
        help_text='Mandal name (for CDPO level users)'
    )
    district_name = models.CharField(
        max_length=100,
        blank=True,
        help_text='District name (for District Officer level users)'
    )
    state_name = models.CharField(
        max_length=100,
        blank=True,
        help_text='State name (for State-level users)'
    )
    date_joined_system = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_governance_level_display()}"

    class Meta:
        verbose_name_plural = "User Profiles"
