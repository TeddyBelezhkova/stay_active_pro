from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Sum, Value
from django.db.models.functions import Coalesce
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView, DeleteView
from common.mixins import ManagerRequiredMixin
from .forms import DepartmentForm
from .models import Department


class DepartmentListView(LoginRequiredMixin, ListView):
    model = Department
    template_name = 'departments/department_list.html'
    context_object_name = 'departments'

    def get_queryset(self):
        return (
            Department.objects.select_related('lead', 'lead__profile')
            .annotate(
                total_members=Count('members', distinct=True),
                total_points=Coalesce(
                    Sum('members__user__activity_logs__points_earned'),
                    Value(0),
                ),
            )
            .order_by('-total_points', 'name')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['is_manager'] = user.is_staff or user.groups.filter(name='Managers').exists()
        return context


class DepartmentDetailView(LoginRequiredMixin, DetailView):
    model = Department
    template_name = 'departments/department_detail.html'
    context_object_name = 'department'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        members = (
            self.object.members.select_related('user')
            .annotate(points=Coalesce(Sum('user__activity_logs__points_earned'), Value(0)))
            .order_by('-points', 'first_name')
        )
        user = self.request.user
        is_manager = user.is_staff or user.groups.filter(name='Managers').exists()
        context['members'] = members
        context['department_points'] = sum(m.points for m in members)
        context['is_manager'] = is_manager
        context['can_manage'] = is_manager or self.object.lead == user
        return context


class DepartmentCreateView(ManagerRequiredMixin, CreateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'departments/department_form.html'
    success_url = reverse_lazy('departments:list')

    def form_valid(self, form):
        messages.success(self.request, f"Department '{form.instance.name}' created.")
        return super().form_valid(form)


class DepartmentUpdateView(ManagerRequiredMixin, UpdateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'departments/department_form.html'

    def get_success_url(self):
        return reverse_lazy('departments:detail', kwargs={'slug': self.object.slug})

    def form_valid(self, form):
        messages.success(self.request, f"Department '{form.instance.name}' updated.")
        return super().form_valid(form)


class DepartmentDeleteView(ManagerRequiredMixin, DeleteView):
    model = Department
    template_name = 'departments/department_confirm_delete.html'
    success_url = reverse_lazy('departments:list')

    def form_valid(self, form):
        messages.success(self.request, f"Department '{self.object.name}' deleted.")
        return super().form_valid(form)