from django.conf import settings
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile_and_assign_group(sender, instance, created, **kwargs):
    if kwargs.get("raw"):
        return
    if created:
        Profile.objects.create(user=instance)
        employees_group, _ = Group.objects.get_or_create(name='Employees')
        instance.groups.add(employees_group)