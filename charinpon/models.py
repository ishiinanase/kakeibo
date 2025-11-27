from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class DailyLimit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.PositiveIntegerField(default=0)
    start_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.start_date} - {self.amount}円"

class PhotoPost(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    amount = models.PositiveIntegerField()
    category = models.CharField(max_length=50, blank=True)
    photo = models.ImageField(upload_to='photos/')
    posted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.amount}円"

class SavingGoal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    amount = models.PositiveIntegerField(default=0) 
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - 目標: {self.amount}円"