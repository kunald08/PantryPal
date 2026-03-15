from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Signal: Automatically create a UserProfile when a new User is created.
    
    How signals work:
    1. A User object is saved to the database
    2. Django sends a 'post_save' signal
    3. This function receives that signal
    4. If the User was just created (not updated), create a profile for them
    """
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save the profile whenever the user is saved."""
    instance.profile.save()