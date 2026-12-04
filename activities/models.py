from django.conf import settings
from django.core.validators import MaxValueValidator, MinLengthValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from common.models import TimeStampedModel
from .validators import validate_not_future_date


class ActivityCategory(TimeStampedModel):
    name = models.CharField(
        max_length=60,
        unique=True,
        validators=[MinLengthValidator(2)],
    )
    slug = models.SlugField(max_length=80, unique=True, blank=True)
    points_per_minute = models.PositiveSmallIntegerField(
        default=10,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        help_text="Wellness points awarded per minute of activity.",
    )
    icon_name = models.CharField(
        max_length=40,
        default="activity",
        help_text="Bootstrap/Lucide icon identifier for UI badges.",
    )

    class Meta:
        verbose_name_plural = "Activity Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.points_per_minute} pts/min)"


class ActivityLog(TimeStampedModel):
    INTENSITY_CHOICES = [
        ("LOW", "Low"),
        ("MODERATE", "Moderate"),
        ("HIGH", "High"),
    ]
    REVIEW_STATUS_CHOICES = [
        ("NONE", "No Badge Requested"),
        ("PENDING", "Pending HR Review"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="activity_logs",
    )
    category = models.ForeignKey(
        ActivityCategory,
        on_delete=models.PROTECT,
        related_name="logs",
    )
    title = models.CharField(
        max_length=100,
        validators=[MinLengthValidator(3)],
    )
    duration_minutes = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(5), MaxValueValidator(600)],
        help_text="Duration in minutes (5 to 600).",
    )
    distance_km = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0.1), MaxValueValidator(500.0)],
    )
    intensity = models.CharField(
        max_length=10,
        choices=INTENSITY_CHOICES,
        default="MODERATE",
    )
    activity_date = models.DateField(
        default=timezone.localdate,
        validators=[validate_not_future_date],
    )
    notes = models.TextField(max_length=500, blank=True)
    points_earned = models.PositiveIntegerField(default=0, editable=False)
    is_public = models.BooleanField(
        default=True,
        help_text="Show this activity in the company wellness feed.",
    )
    evidence_image = models.ImageField(
        upload_to="activities/evidence/%Y/%m/",
        null=True,
        blank=True,
        help_text="Optional photo proof of your workout or special badge pose.",
    )
    is_image_public = models.BooleanField(
        default=True,
        help_text="Show this photo on the Wall of Fame and public activity details.",
    )
    requested_badge = models.ForeignKey(
        "gamification.Badge",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={"badge_type": "SPECIAL"},
        related_name="claim_activities",
        help_text="Optional special achievement badge to claim with photo evidence.",
    )
    badge_review_status = models.CharField(
        max_length=10,
        choices=REVIEW_STATUS_CHOICES,
        default="NONE",
    )

    class Meta:
        ordering = ["-activity_date", "-created_at"]

    def save(self, *args, **kwargs):
        if self.requested_badge and self.badge_review_status == "NONE":
            self.badge_review_status = "PENDING"
        elif not self.requested_badge:
            self.badge_review_status = "NONE"

        if (
                self.badge_review_status == "REJECTED"
                and self.category
                and self.category.name.lower() == "special badge"
        ):
            self.points_earned = 0
        elif self.category and self.duration_minutes:
            self.points_earned = self.duration_minutes * self.category.points_per_minute

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} - {self.user.email} ({self.duration_minutes} min)"