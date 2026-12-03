from django.db.models import Sum
from django.db.models.signals import post_save
from django.dispatch import receiver
from activities.models import ActivityLog
from .models import Badge

@receiver(post_save, sender=ActivityLog)
def award_unlocked_badge(sender, instance, **kwargs):
    user = instance.user
    total_points = (
        ActivityLog.objects.filter(user=user).aggregate(total=Sum('points_earned'))['total'] or 0
    )
    eligible_badges = Badge.objects.filter(
        badge_type='POINTS',
        points_threshold__lte=total_points,
    ).exclude(awarded_to=user)
    for badge in eligible_badges:
        badge.awarded_to.add(user)