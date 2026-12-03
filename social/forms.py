from django import forms
from .models import ActivityComment


class ActivityCommentForm(forms.ModelForm):
    class Meta:
        model = ActivityComment
        fields = ('content',)
        widgets = {
            'content': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 2,
                    'maxlength': 200,
                    'placeholder': 'Write a supportive comment (max 200 chars)...',
                }
            ),
        }