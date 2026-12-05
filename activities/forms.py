from django import forms
from gamification.models import Badge
from .models import ActivityCategory, ActivityLog


class ActivityLogForm(forms.ModelForm):
    points_summary = forms.CharField(
        disabled=True,
        required=False,
        label="Points Earned",
        help_text="Calculated automatically from duration and category rate.",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    class Meta:
        model = ActivityLog
        fields = (
            'category',
            'title',
            'duration_minutes',
            'distance_km',
            'intensity',
            'activity_date',
            'notes',
            'evidence_image',
            'is_public',
            'is_image_public',
            'requested_badge',
        )
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Morning Park Run'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': 5, 'max': 600, 'placeholder': 'duration in minutes: e.g. 45'}),
            'distance_km': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'distance in km (optional)'}),
            'intensity': forms.Select(attrs={'class': 'form-select'}),
            'activity_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'How did the session feel?'}),
            'evidence_image': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'is_public': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_image_public': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'requested_badge': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['requested_badge'].queryset = Badge.objects.filter(badge_type='SPECIAL')
        self.fields['requested_badge'].empty_label = '– None (Standard Activity) –'

        # show existing earned points when editing a log, or a preview note when creating one
        if self.instance and self.instance.pk:
            self.fields["points_summary"].initial = f"{self.instance.points_earned} pts"
        else:
            self.fields["points_summary"].initial = "Calculated automatically on save"

        # place Points Earned right after duration_minutes
        ordered = []
        for name in self.fields:
            if name != "points_summary":
                ordered.append(name)
                if name == "duration_minutes":
                    ordered.append("points_summary")
        self.order_fields(ordered)

    def clean(self):
        cleaned_data = super().clean()
        requested_badge = cleaned_data.get('requested_badge')
        evidence_image = cleaned_data.get('evidence_image')
        if requested_badge and not evidence_image:
            self.add_error(
                'evidence_image',
                'Photo evidence is required when claiming a Special Achievement badge.'
            )
        return cleaned_data



class ActivityFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search title or notes...'}),
    )
    category = forms.ModelChoiceField(
        queryset=ActivityCategory.objects.all(),
        required=False,
        empty_label='All Categories',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    intensity = forms.ChoiceField(
        choices=[('', 'All Intensities')] + ActivityLog.INTENSITY_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    scope = forms.ChoiceField(
        choices=[('mine', 'My Activities'), ('company', 'Company Feed')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )


class ActivityCategoryForm(forms.ModelForm):
    class Meta:
        model = ActivityCategory
        fields = ('name', 'points_per_minute', 'icon_name')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Swimming, Hiking, Yoga'}),
            'points_per_minute': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 100}),
            'icon_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. activity, heart, award'}),
        }