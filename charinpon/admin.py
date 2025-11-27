from django.contrib import admin
from .models import PhotoPost, DailyLimit

admin.site.register(PhotoPost)
admin.site.register(DailyLimit)