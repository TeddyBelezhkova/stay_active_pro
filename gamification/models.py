from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify
from common.models import TimeStampedModel


class Challenge(TimeStampedModel):
    title = models.CharField(
        max_length=100,
        unique=True,
        validators=[MinLengthValidator(4)],
    )
    slug=models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(max_length=1000)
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

    def __str__(self):
        return self.title

class Badge(TimeStampedModel):
    name = models.CharField(
        max_length=80,
        unique=True,
        validators=[MinLengthValidator(3)],
    )
    description = models.TextField(max_length=250)
    points_threshold = models.PositiveIntegerField(
        validators=[MinValueValidator(10)],
        help_text="Total wellness points required to unlock this badge.",
    )
    icon_name = models.CharField(max_length=40, default="award")
    awarded_to = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='badges',
    )

    class Meta:
        ordering = ["points_threshold", "name"]

    def __str__(self):
        return f"{self.name} ({self.points_threshold} pts)"