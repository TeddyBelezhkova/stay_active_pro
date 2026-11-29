from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models
from activities.models import ActivityLog
from common.models import TimeStampedModel

class ActivityComment(TimeStampedModel):
    activity = models.ForeignKey(
        ActivityLog,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="activity_comments",
    )
    content = models.TextField(
        max_length=200,
        validators=[MinLengthValidator(2)],
    )

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment by {self.author.email} on {self.activity.title}"

class Kudos(TimeStampedModel):
    activity = models.ForeignKey(
        ActivityLog,
        on_delete=models.CASCADE,
        related_name="kudos",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="given_kudos",
    )

    class Meta:
        verbose_name_plural = "Kudos"
        constraints = [
            models.UniqueConstraint(
                fields=["activity", "user"],
                name="unique_kudos_per_user_activity",
            )
        ]

    def __str__(self):
        return f"{self.user.email} cheered {self.activity.title}"