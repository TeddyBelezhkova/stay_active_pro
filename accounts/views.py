from django.contrib import messages
from django.contrib.auth import login, get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Sum, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from common.mixins import HRRequiredMixin
from gamification.models import Badge
from .forms import AppUserLoginForm, AppUserRegistrationForm, ProfileUpdateForm
from .models import Profile
from departments.models import Department

User = get_user_model()


class RegisterView(CreateView):
    form_class = AppUserRegistrationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('common:dashboard')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, f"Welcome to StayActive Pro, {self.object.profile.full_name}!")
        return response


class UserLoginView(LoginView):
    form_class = AppUserLoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True


class UserLogoutView(LogoutView):
    next_page = reverse_lazy('common:home')


class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = Profile
    template_name = 'accounts/profile_detail.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        return self.request.user.profile

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        logs = user.activity_logs.select_related('category')
        context['total_points'] = logs.aggregate(total=Sum('points_earned'))['total'] or 0
        context['total_minutes'] = logs.aggregate(total=Sum('duration_minutes'))['total'] or 0
        context['recent_logs'] = logs[:5]
        context['earned_badges'] = user.badges.all()
        context['completed_challenges'] = [
            c for c in user.joined_challenges.all() if c.is_goal_reached
        ]
        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = Profile
    form_class = ProfileUpdateForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('accounts:profile-detail')

    def get_object(self, queryset=None):
        return self.request.user.profile

    def form_valid(self, form):
        messages.success(self.request, "Your profile has been updated.")
        return super().form_valid(form)


class HRProfileListView(HRRequiredMixin, ListView):
    model = Profile
    template_name = 'accounts/hr_profile_list.html'
    context_object_name = 'profiles'

    def get_queryset(self):
        qs = (
            Profile.objects.select_related('user', 'department')
            .prefetch_related('user__badges')
            .annotate(total_points=Sum('user__activity_logs__points_earned'))
            .order_by('first_name', 'last_name', 'user__email')
        )

        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
                | Q(user__email__icontains=q)
                | Q(job_title__icontains=q)
            )

        department_id = self.request.GET.get('department')
        if department_id:
            qs = qs.filter(department_id=department_id)

        badge_id = self.request.GET.get('badge')
        if badge_id:
            qs = qs.filter(user__badges__id=badge_id).distinct()

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['all_badges'] = Badge.objects.all()
        context['departments'] = Department.objects.all()
        context['current_q'] = self.request.GET.get('q', '')
        context['current_department'] = self.request.GET.get('department', '')
        context['current_badge'] = self.request.GET.get('badge', '')
        return context


class HRManageBadgeView(HRRequiredMixin, View):
    def post(self, request, user_pk):
        target_user = get_object_or_404(User, pk=user_pk)
        badge_id = request.POST.get('badge_id')
        action = request.POST.get('action')
        badge = get_object_or_404(Badge, pk=badge_id)

        if action == 'assign':
            badge.awarded_to.add(target_user)
            messages.success(
                request,
                f"Assigned '{badge.name}' to {target_user.profile.full_name}.",
            )
        elif action == 'revoke':
            badge.awarded_to.remove(target_user)
            messages.info(
                request,
                f"Revoked '{badge.name}' from {target_user.profile.full_name}.",
            )

        return redirect('accounts:hr-profile-list')