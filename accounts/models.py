from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    """
    Extends Django's built-in User model with additional fields.
    
    Relationship: One User has exactly One UserProfile (OneToOneField).
    
    Why not modify the User model directly?
    → Django's built-in User model is tightly integrated with auth, admin, 
      sessions, etc. It's best practice to extend it with a separate profile
      model rather than replacing it.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,   # If User is deleted, delete profile too
        related_name='profile'      # Access as: user.profile
    )
    avatar = models.ImageField(
        upload_to='avatars/',        # Files saved to: media/avatars/
        default='avatars/default.png',
        blank=True
    )
    bio = models.TextField(
        max_length=500,
        blank=True,                  # Optional in forms
        help_text="Tell us about yourself"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'