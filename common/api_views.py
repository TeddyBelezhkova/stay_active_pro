from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from activities.models import ActivityCategory, ActivityLog
from departments.models import Department
from gamification.models import Challenge
from .api_serializers import (
    ActivityCategorySerializer,
    ActivityLogSerializer,
    ChallengeSerializer,
    DepartmentLeaderboardSerializer,
)


class ActivityCategoryListAPIView(generics.ListAPIView):
    queryset = ActivityCategory.objects.all()
    serializer_class = ActivityCategorySerializer
    permission_classes = [permissions.IsAuthenticated]


class ActivityLogListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ActivityLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return (
            ActivityLog.objects.select_related('user', 'user__profile', 'category')
            .filter(
                Q(user=user)
                | (
                    Q(is_public=True)
                    & (Q(requested_badge__isnull=True) | Q(badge_review_status='APPROVED'))
                )
            )
            .order_by('-activity_date', '-created_at')
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ActivityLogDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ActivityLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ActivityLog.objects.select_related('user', 'user__profile', 'category').filter(
            user=self.request.user
        )


class ChallengeListAPIView(generics.ListAPIView):
    queryset = Challenge.objects.select_related('category').order_by('-is_active', '-start_date')
    serializer_class = ChallengeSerializer
    permission_classes = [permissions.IsAuthenticated]


class DepartmentLeaderboardAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        departments = (
            Department.objects.annotate(
                annotated_points=Coalesce(Sum('members__user__activity_logs__points_earned'), 0),
            )
            .order_by('-annotated_points', 'name')
        )
        serializer = DepartmentLeaderboardSerializer(departments, many=True)
        return Response(serializer.data)

