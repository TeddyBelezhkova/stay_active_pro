from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from common.mixins import HRRequiredMixin, OwnerOrStaffRequiredMixin
from .forms import ActivityCategoryForm, ActivityFilterForm, ActivityLogForm
from .models import ActivityLog, ActivityCategory
from social.forms import ActivityCommentForm


class ActivityListView(LoginRequiredMixin, ListView):
    model = ActivityLog
    template_name = 'activities/activity_list.html'
    context_object_name = 'activities'
    paginate_by = 10

    def get_queryset(self):
        scope = self.request.GET.get('scope', 'mine')
        if scope == 'company':
            qs = ActivityLog.objects.filter(is_public=True).filter(
                Q(requested_badge__isnull=True) | Q(badge_review_status="APPROVED")
            )
        else:
            qs = ActivityLog.objects.filter(user=self.request.user)

        qs = qs.select_related('user', 'user__profile', 'category')

        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(notes__icontains=q))

        category_id = self.request.GET.get('category')
        if category_id:
            qs = qs.filter(category_id=category_id)

        intensity = self.request.GET.get('intensity')
        if intensity:
            qs = qs.filter(intensity=intensity)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['filter_form'] = ActivityFilterForm(self.request.GET or {'scope': 'mine'})
        context['current_scope'] = self.request.GET.get('scope', 'mine')
        context['is_hr'] = user.is_staff or user.groups.filter(name='HR').exists()
        return context


class ActivityDetailView(LoginRequiredMixin, DetailView):
    model = ActivityLog
    template_name = 'activities/activity_detail.html'
    context_object_name = 'activity'

    def get_queryset(self):
        user = self.request.user
        is_hr = user.is_staff or user.groups.filter(name='HR').exists()
        base_qs = ActivityLog.objects.select_related('user', 'user__profile', 'category')
        if is_hr:
            return base_qs
        return base_qs.filter(
            Q(user=user)
            | (
                Q(is_public=True)
                & (Q(requested_badge__isnull=True) | Q(badge_review_status='APPROVED'))
            )
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        is_hr = user.is_staff or user.groups.filter(name='HR').exists()
        context['can_edit'] = self.request.user.is_staff or self.object.user == self.request.user
        context['can_view_image'] = (
            self.object.is_image_public or self.object.user == user or is_hr
        )
        context['comments'] = self.object.comments.select_related('author', 'author__profile')
        context['comment_form'] = ActivityCommentForm()
        context['kudos_count'] = self.object.kudos.count()
        context['user_has_kudos'] = self.object.kudos.filter(user=user).exists()
        return context


class ActivityCreateView(LoginRequiredMixin, CreateView):
    model = ActivityLog
    form_class = ActivityLogForm
    template_name = 'activities/activity_form.html'
    success_url = reverse_lazy('activities:list')

    def get_initial(self):
        initial = super().get_initial()
        badge_id = self.request.GET.get('badge')
        if badge_id:
            initial['requested_badge'] = badge_id
            special_cat = ActivityCategory.objects.filter(name__iexact='Special Badge').first()
            if special_cat:
                initial['category'] = special_cat.pk
        return initial

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"Logged '{self.object.title}' (+{self.object.points_earned} wellness points)!",
        )
        return response


class ActivityUpdateView(OwnerOrStaffRequiredMixin, UpdateView):
    model = ActivityLog
    form_class = ActivityLogForm
    template_name = 'activities/activity_form.html'

    def get_success_url(self):
        return reverse_lazy('activities:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Updated '{self.object.title}' ({self.object.points_earned} pts).")
        return response


class ActivityDeleteView(OwnerOrStaffRequiredMixin, DeleteView):
    model = ActivityLog
    template_name = 'activities/activity_confirm_delete.html'
    success_url = reverse_lazy('activities:list')

    def form_valid(self, form):
        messages.info(self.request, f"Deleted activity '{self.object.title}'.")
        return super().form_valid(form)


class FameBoardView(LoginRequiredMixin, ListView):
    model = ActivityLog
    template_name = 'activities/fame_board.html'
    context_object_name = 'fame_activities'
    paginate_by = 12

    def get_queryset(self):
        return(
            ActivityLog.objects.select_related('user', 'user__profile', 'category', 'requested_badge')
            .filter(is_public=True, is_image_public=True)
            .filter(Q(requested_badge__isnull=True) | Q(badge_review_status='APPROVED'))
            .exclude(evidence_image='')
            .exclude(evidence_image__isnull=True)
        )


class ActivityCategoryListView(HRRequiredMixin, ListView):
    model = ActivityLog
    template_name = 'activities/category_list.html'
    context_object_name = 'categories'


class ActivityCategoryCreateView(HRRequiredMixin, CreateView):
    model = ActivityCategory
    form_class = ActivityCategoryForm
    template_name = 'activities/category_form.html'
    success_url = reverse_lazy('activities:category-list')

    def form_valid(self, form):
        messages.success(self.request, f"Category '{form.instance.name}' created!")
        return super().form_valid(form)


class ActivityCategoryUpdateView(HRRequiredMixin, UpdateView):
    model = ActivityCategory
    form_class = ActivityCategoryForm
    template_name = 'activities/category_form.html'
    success_url = reverse_lazy('activities:category-list')

    def form_valid(self, form):
        messages.success(self.request, f"Category '{form.instance.name}' updated.")
        return super().form_valid(form)


