from django import forms
from .models import Challenge, Badge


class ChallengeForm(forms.ModelForm):
    class Meta:
        model = Challenge
        fields = ('title', 'category', 'description', 'target_points', 'start_date', 'end_date', 'is_active')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. December 10K Step Sprint'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Rules and goals'}),
            'target_points': forms.NumberInput(attrs={'class': 'form-control', 'min': 50, 'placeholder': 'points number, e.g. 500'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class BadgeForm(forms.ModelForm):
    class Meta:
        model = Badge
        fields = ('name', 'description', 'badge_type', 'points_threshold', 'image', 'icon_name')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Marathon Finisher'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'badge_type': forms.Select(attrs={'class': 'form-select'}),
            'points_threshold': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/png,image/webp,image/jpeg'}),
            'icon_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. award, trophy, star'}),
        }