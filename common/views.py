from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Q
from django.shortcuts import render
from django.views.generic import TemplateView
from activities.models import ActivityLog
from departments.models import Department
from gamification.models import Challenge


class HomeView(TemplateView):
    template_name = 'common/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_activities'] = ActivityLog.objects.count()
        context['active_challenges'] = Challenge.objects.filter(is_active=True).count()
        context['departments_count'] = Department.objects.count()
        return context


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'common/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_logs = self.request.user.activity_logs.select_related('category')
        context['user_points'] = user_logs.aggregate(total=Sum('points_earned'))['total'] or 0
        context['user_minutes'] = user_logs.aggregate(total=Sum('duration_minutes'))['total'] or 0
        context['recent_user_logs'] = user_logs[:5]
        context['community_feed'] = (
            ActivityLog.objects.filter(is_public=True)
            .filter(Q(requested_badge__isnull=True) | Q(badge_review_status='APPROVED'))
            .select_related('user', 'user__profile', 'category')[:10]
        )
        context['active_challenges'] = Challenge.objects.filter(is_active=True)[:3]
        return context

def custom_403_view(request, exception=None):
    return render(request, '403.html', status=403)

def custom_404_view(request, exception=None):
    return render(request, '404.html', status=404)
