from django.db import models
from django.conf import settings
from django.core.validators import MinLengthValidator
from django.utils.text import slugify
from common.models import TimeStampedModel

class Department(TimeStampedModel):
    name = models.CharField(
        max_length=80,
        unique=True,
        validators=[MinLengthValidator(2)],
    )
    slug = models.SlugField(max_length=500, unique=True, blank=True)
    description = models.TextField(max_length=500, blank=True)
    lead = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="led_departments",
    )

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def member_count(self):
        return self.members.count()

    def __str__(self):
        return self.name

