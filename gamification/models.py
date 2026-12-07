from django.conf import settings
from django.contrib.staticfiles.finders import find
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator, MinValueValidator
from django.db import models
from django.db.models import Sum
from django.utils.text import slugify
from common.models import TimeStampedModel


class Challenge(TimeStampedModel):
    title = models.CharField(
        max_length=100,
        unique=True,
        validators=[MinLengthValidator(4)],
    )
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(max_length=1000)
    category = models.ForeignKey(
        'activities.ActivityCategory',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='challenges',
        help_text="Select a specific activity category, or leave blank to count all categories.",
    )
    target_points = models.PositiveIntegerField(
        validators=[MinValueValidator(50)],
        help_text="Total wellness points required to complete this challenge.",
    )
    start_date = models.DateField()
    end_date = models.DateField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_challenges',
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='joined_challenges',
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-start_date', 'title']

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date cannot be earlier than start date."})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    @property
    def participant_count(self):
        return self.participants.count()

    @property
    def team_points(self):
        from activities.models import ActivityLog
        participant_ids = self.participants.values_list('id', flat=True)
        logs = ActivityLog.objects.filter(
            user_id__in=participant_ids,
            activity_date__range=(self.start_date, self.end_date),
        )
        if self.category_id:
            logs = logs.filter(category_id=self.category_id)
        return logs.aggregate(total=Sum('points_earned'))['total'] or 0

    @property
    def team_progress_percent(self):
        if not self.target_points:
            return 0
        return min(100, int((self.team_points / self.target_points) * 100))

    @property
    def is_goal_reached(self):
        return self.team_points >= self.target_points

    def __str__(self):
        return self.title


class Badge(TimeStampedModel):
    BADGE_TYPE_CHOICES = [
        ("POINTS", "Points Milestone"),
        ("SPECIAL", "Special Achievement (HR Verified)"),
    ]

    name = models.CharField(
        max_length=80,
        unique=True,
        validators=[MinLengthValidator(3)],
    )
    description = models.TextField(max_length=250)
    badge_type = models.CharField(
        max_length=10,
        choices=BADGE_TYPE_CHOICES,
        default="POINTS",
    )
    points_threshold = models.PositiveIntegerField(
        default=10,
        validators=[MinValueValidator(0)],
        help_text="Total wellness points required (for Points Milestone badges).",
    )
    icon_name = models.CharField(max_length=40, default="award")
    image = models.ImageField(
        upload_to="badges/",
        blank=True,
        null=True,
        help_text="Upload a transparent PNG badge emblem (optional).",
    )
    awarded_to = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='badges',
    )

    class Meta:
        ordering = ["badge_type", "points_threshold", "name"]

    @property
    def image_static_path(self):
        filename = self.icon_name if self.icon_name and self.icon_name != "award" else slugify(self.name)
        candidate = f"images/badges/{filename}.png"
        if find(candidate):
            return candidate
        slug_candidate = f"images/badges/{slugify(self.name)}.png"
        if find(slug_candidate):
            return slug_candidate
        return None

    def __str__(self):
        if self.badge_type == "SPECIAL":
            return f"{self.name} (Special Achievement)"
        return f"{self.name} ({self.points_threshold} pts)"