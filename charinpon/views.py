from django.shortcuts import render, redirect
from django.views.generic import ListView, CreateView, TemplateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from .models import PhotoPost, DailyLimit, SavingGoal
from .forms import PhotoPostForm, LimitForm, SavingGoalForm
from django.db.models import Sum
from calendar import monthrange
from datetime import date
from django.utils.safestring import mark_safe
import json
from django.db.models.functions import TruncDay


@method_decorator(login_required, name='dispatch')
class IndexView(ListView):
    template_name = 'charinpon/index.html'
    model = PhotoPost
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        return PhotoPost.objects.filter(user=self.request.user).order_by('-posted_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = date.today()

        today_spent = PhotoPost.objects.filter(
            user=self.request.user,
            posted_at__date=today
        ).aggregate(total=Sum('amount'))['total'] or 0
        context['today_spent'] = today_spent

        latest_limit = DailyLimit.objects.filter(
            user=self.request.user,
            start_date__lte=today
        ).order_by('-start_date').first()
        context['daily_limit'] = latest_limit.amount if latest_limit else None

        budget = SavingGoal.objects.filter(user=self.request.user).first()
        if budget:
            context['budget_amount'] = budget.amount
            context['spent'] = today_spent
            context['remaining'] = max(budget.amount - today_spent, 0)
        else:
            context['budget_amount'] = 0
            context['spent'] = 0
            context['remaining'] = 0

        return context


@method_decorator(login_required, name='dispatch')
class CreatePhotoView(CreateView):
    form_class = PhotoPostForm
    template_name = "charinpon/post_photo.html"
    success_url = reverse_lazy('charinpon:index')

    def form_valid(self, form):
        postdata = form.save(commit=False)
        postdata.user = self.request.user
        postdata.save()
        return super().form_valid(form)


@method_decorator(login_required, name='dispatch')
class LimitView(CreateView):
    form_class = LimitForm
    template_name = "charinpon/limit.html"
    success_url = reverse_lazy('charinpon:index')

    def form_valid(self, form):
        limitdata = form.save(commit=False)
        limitdata.user = self.request.user
        limitdata.save()
        return super().form_valid(form)


@method_decorator(login_required, name='dispatch')
class StatsView(TemplateView):
    template_name = 'charinpon/stats.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        today = date.today()
        posts = PhotoPost.objects.filter(
            user=self.request.user,
            posted_at__year=today.year,
            posted_at__month=today.month
        )

        daily = (
            posts.annotate(day=TruncDay("posted_at"))
                 .values("day")
                 .annotate(total=Sum("amount"))
                 .order_by("day")
        )

        labels = [d["day"].day for d in daily]
        totals = [d["total"] for d in daily]

        context["daily_labels"] = json.dumps(labels)
        context["daily_totals"] = json.dumps(totals)
        context["posts"] = posts.order_by("-posted_at")

        return context


@method_decorator(login_required, name='dispatch')
class GoalView(TemplateView):
    template_name = "charinpon/goal.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = date.today()

        budget, created = SavingGoal.objects.get_or_create(
            user=self.request.user,
            defaults={'amount': 0}
        )

        posts = PhotoPost.objects.filter(
            user=self.request.user,
            posted_at__year=today.year,
            posted_at__month=today.month
        )
        spent = posts.aggregate(total=Sum('amount'))['total'] or 0

        remaining = max(budget.amount - spent, 0)

        progress = int((spent / budget.amount) * 100) if budget.amount else 0

        context['budget_amount'] = budget.amount
        context['spent'] = spent
        context['remaining'] = remaining
        context['progress'] = progress
        context['form'] = SavingGoalForm(instance=budget)
        return context

    def post(self, request, *args, **kwargs):
        budget, created = SavingGoal.objects.get_or_create(
            user=request.user,
            defaults={'amount': 0}
        )
        form = SavingGoalForm(request.POST, instance=budget)
        if form.is_valid():
            form.save()
        return redirect('charinpon:goal')


@method_decorator(login_required, name='dispatch')
class CalendarView(TemplateView):
    template_name = 'charinpon/calendar.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = date.today()
        year, month = today.year, today.month

        posts = PhotoPost.objects.filter(
            user=self.request.user,
            posted_at__year=year,
            posted_at__month=month
        )

        day_posts = {}
        for post in posts:
            day = post.posted_at.day
            day_posts.setdefault(day, []).append({
                'title': post.title,
                'amount': post.amount
            })

        context['day_posts'] = mark_safe(json.dumps(day_posts))
        context['year'] = year
        context['month'] = month
        return context


@method_decorator(login_required, name='dispatch')
class DeletePhotoView(DeleteView):
    model = PhotoPost
    template_name = 'charinpon/delete_confirm.html'
    success_url = reverse_lazy('charinpon:index')