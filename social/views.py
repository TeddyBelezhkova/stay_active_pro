from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from activities.models import ActivityLog
from .forms import ActivityCommentForm
from .models import ActivityComment, Kudos

class ToggleKudosView(LoginRequiredMixin, View):
    def post(self, request, pk):
        activity = get_object_or_404(
            ActivityLog.objects.filter(Q(is_public=True) | Q(user=request.user)),
            pk=pk,
        )
        kudos, created = Kudos.objects.get_or_create(activity=activity, user=request.user)
        if not created:
            kudos.delete()
        return redirect('activities:detail', pk=pk)


class AddCommentView(LoginRequiredMixin, View):
    def post(self, request, pk):
        activity = get_object_or_404(
            ActivityLog.objects.filter(Q(is_public=True) | Q(user=request.user)),
            pk=pk,
        )
        form = ActivityCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.activity = activity
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment posted.')
        else:
            messages.error(request, 'Comment must be between 2 and 200 characters.')
        return redirect('activities:detail', pk=pk)


class DeleteCommentView(LoginRequiredMixin, View):
    def post(self, request, pk):
        comment = get_object_or_404(ActivityComment, pk=pk)
        activity_pk = comment.activity.pk
        if request.user.is_staff or comment.author == request.user:
            comment.delete()
            messages.success(request, 'Comment deleted.')
        return redirect('activities:detail', pk=activity_pk)
