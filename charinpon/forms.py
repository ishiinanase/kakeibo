from django import forms
from .models import PhotoPost, DailyLimit, SavingGoal

class PhotoPostForm(forms.ModelForm):
    class Meta:
        model = PhotoPost
        fields = ['title', 'amount', 'category', 'photo']

class LimitForm(forms.ModelForm):
    class Meta:
        model = DailyLimit
        fields = ['amount']

class SavingGoalForm(forms.ModelForm):
    class Meta:
        model = SavingGoal
        fields = ['amount']
        labels = {'amount': '目標金額 (円)'}
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '例: 50000'
            })
        }