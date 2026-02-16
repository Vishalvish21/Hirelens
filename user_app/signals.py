# In user_app/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import PhotographerProfile
from photographers.models import Photographerreg

@receiver(post_save, sender=Photographerreg)
def create_photographer_profile(sender, instance, created, **kwargs):
    if created:
        user, created = User.objects.get_or_create(
            email=instance.email,
            defaults={
                'username': instance.email.split('@')[0],
                'first_name': instance.fullname.split()[0] if instance.fullname else '',
                'last_name': ' '.join(instance.fullname.split()[1:]) if instance.fullname and len(instance.fullname.split()) > 1 else ''
            }
        )
        PhotographerProfile.objects.create(user=user, photographer=instance)