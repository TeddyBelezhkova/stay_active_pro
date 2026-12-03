from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from activities.models import ActivityLog
from common.mixins import ManagerRequiredMixin, HRRequiredMixin
from .forms import ChallengeForm
from .models import Badge, Challenge


class ChallengeListView(LoginRequiredMixin, ListView):
    model = Challenge
    template_name = 'gamification/challenge_list.html'
    context_object_name = 'challenges'

    def get_queryset(self):
        return (
            Challenge.objects.select_related('created_by', 'created_by__profile')
            .annotate(total_participants=Count('participants', distinct=True))
            .order_by('-is_active', '-start_date')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['is_manager'] = user.is_staff or user.groups.filter(name='Managers').exists()
        context['joined_ids'] = set(user.joined_challenges.values_list('id', flat=True))
        return context


class ChallengeDetailView(LoginRequiredMixin, DetailView):
    model = Challenge
    template_name = 'gamification/challenge_detail.html'
    context_object_name = 'challenge'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        challenge = self.object
        user = self.request.user

        #calculate points earned by each participant during the challenge window
        leaderboard = []
        for participant in challenge.participants.select_related('profile'):
            pts = (
                ActivityLog.objects.filter(
                    user=participant,
                    activity_date__range=(challenge.start_date, challenge.end_date),
                ).aggregate(total=Sum('points_earned'))['total'] or 0
            )
            pct = min(100, int((pts / challenge.target_points) * 100)) if challenge.target_points else 0
            leaderboard.append({
                'user': participant,
                'points': pts,
                'percent': pct,
                'completed': pts >= challenge.target_points,
            })

        leaderboard.sort(key=lambda item: (-item['points'], item['user'].profile.full_name))

        context['leaderboard'] = leaderboard
        context['is_joined'] = challenge.participants.filter(pk=user.pk).exists()
        context['can_manage'] = (
            user.is_staff
            or user.groups.filter(name='Managers').exists()
            or challenge.created_by == user
        )
        return context


class ChallengeCreateView(ManagerRequiredMixin, CreateView):
    model = Challenge
    form_class = ChallengeForm
    template_name = 'gamification/challenge_form.html'
    success_url = reverse_lazy('gamification:challenge-list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, f"Challenge '{form.instance.title}' created!")
        return super().form_valid(form)


class ChallengeUpdateView(ManagerRequiredMixin, UpdateView):
    model = Challenge
    form_class = ChallengeForm
    template_name = 'gamification/challenge_form.html'

    def get_success_url(self):
        return reverse_lazy('gamification:challenge-detail', kwargs={'slug': self.object.slug})

    def form_valid(self, form):
        messages.success(self.request, f"Challenge '{form.instance.title}' updated.")
        return super().form_valid(form)


class ChallengeToggleJoinView(LoginRequiredMixin, View):
    def post(self, request, slug):
        challenge = get_object_or_404(Challenge, slug=slug)
        if not challenge.is_active:
            messages.warning(request, "This challenge is closed.")
            return redirect('gamification:challenge-detail', slug=slug)

        if challenge.participants.filter(pk=request.user.pk).exists():
            challenge.participants.remove(request.user)
            messages.info(request, f"You left '{challenge.title}'.")
        else:
            challenge.participants.add(request.user)
            messages.success(request, f"You joined '{challenge.title}'! Now, go earn those points!")

        return redirect('gamification:challenge-detail', slug=slug)


class BadgeListView(LoginRequiredMixin, ListView):
    model = Badge
    template_name = 'gamification/badge_list.html'
    context_object_name = 'badges'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        total_points = (
            ActivityLog.objects.filter(user=user).aggregate(total=Sum('points_earned'))['total'] or 0
        )
        # backfill any badges already earned prior signal setup
        for badge in context['badges']:
            if (
                badge.badge_type == 'POINTS'
                and total_points >= badge.points_threshold
                and not badge.awarded_to.filter(pk=user.pk).exists()
            ):
                badge.awarded_to.add(user)

        is_hr = user.is_staff or user.groups.filter(name='HR').exists()
        context['user_points'] = total_points
        context['earned_badge_ids'] = set(user.badges.values_list('id', flat=True))
        context['is_hr'] = is_hr
        if is_hr:
            context['pending_review_count'] = ActivityLog.objects.filter(
                requested_badge__isnull=False,
                badge_review_status='PENDING',
            ).count()
        return context



class BadgeReviewListView(HRRequiredMixin, ListView):
    model = ActivityLog
    template_name = 'gamification/badge_review_list.html'
    context_object_name = 'pending_claims'

    def get_queryset(self):
        return (
            ActivityLog.objects.select_related('user', 'user__profile', 'category', 'requested_badge')
            .filter(requested_badge__isnull=False, badge_review_status='PENDING')
            .order_by('created_at')
        )


class BadgeReviewActionView(HRRequiredMixin, View):
    def post(self, request, pk):
        activity = get_object_or_404(
            ActivityLog,
            pk=pk,
            requested_badge__isnull=False,
            badge_review_status='PENDING',
        )
        decision = request.POST.get('decision')
        badge = activity.requested_badge

        if decision == 'approve':
            activity.badge_review_status = 'APPROVED'
            activity.save(update_fields=['badge_review_status'])
            badge.awarded_to.add(activity.user)
            messages.success(
                request,
                f"Approved! '{badge.name}' awarded to {activity.user.profile.full_name}.",
            )
        elif decision == 'reject':
            activity.badge_review_status = 'REJECTED'
            activity.save(update_fields=['badge_review_status'])
            messages.info(
                request,
                f"Rejected '{badge.name}' claim from {activity.user.profile.full_name}.",
            )
        return redirect('gamification:badge-review-list')