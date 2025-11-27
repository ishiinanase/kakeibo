from django.urls import path
from . import views

app_name = 'charinpon'

urlpatterns = [
    path('', views.IndexView.as_view(), name='index'),
    path('post/', views.CreatePhotoView.as_view(), name='post'),
    path('limit/', views.LimitView.as_view(), name='limit'),
    path('stats/daily/', views.StatsView.as_view(), name='daily_stats'),
    path('goal/', views.GoalView.as_view(), name='goal'),
    path('calendar/', views.CalendarView.as_view(), name='calendar'),
    path('delete/<int:pk>/', views.DeletePhotoView.as_view(), name='delete_photo')
]