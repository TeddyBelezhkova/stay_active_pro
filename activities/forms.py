from django import forms
from .models import ActivityCategory, ActivityLog


class ActivityLogForm(forms.ModelForm):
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
            'is_public',
        )
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Morning Park Run'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': 5, 'max': 600, 'placeholder': 'duration in minutes: e.g. 45'}),
            'distance_km': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'distance in km (optional)'}),
            'intensity': forms.Select(attrs={'class': 'form-select'}),
            'activity_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'How did the session feel?'}),
            'is_public': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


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