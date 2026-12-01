from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from common.mixins import OwnerOrStaffRequiredMixin
from .forms import ActivityFilterForm, ActivityLogForm
from .models import ActivityLog


class ActivityListView(LoginRequiredMixin, ListView):
    model = ActivityLog
    template_name = 'activities/activity_list.html'
    context_object_name = 'activities'
    paginate_by = 10

    def get_queryset(self):
        scope = self.request.GET.get('scope', 'mine')
        if scope == 'company':
            qs = ActivityLog.objects.filter(is_public=True)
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
        context['filter_form'] = ActivityFilterForm(self.request.GET or {'scope': 'mine'})
        context['current_scope'] = self.request.GET.get('scope', 'mine')
        return context


class ActivityDetailView(LoginRequiredMixin, DetailView):
    model = ActivityLog
    template_name = 'activities/activity_detail.html'
    context_object_name = 'activity'

    def get_queryset(self):
        return ActivityLog.objects.select_related('user', 'user__profile', 'category').filter(
            Q(is_public=True) | Q(user=self.request.user)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_edit'] = self.request.user.is_staff or self.object.user == self.request.user
        return context


class ActivityCreateView(LoginRequiredMixin, CreateView):
    model = ActivityLog
    form_class = ActivityLogForm
    template_name = 'activities/activity_form.html'
    success_url = reverse_lazy('activities:list')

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