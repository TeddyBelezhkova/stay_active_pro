from rest_framework import serializers
from activities.models import ActivityCategory, ActivityLog
from departments.models import Department
from gamification.models import Challenge


class ActivityCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityCategory
        fields = ('id', 'name', 'points_per_minute', 'icon_name')


class ActivityLogSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.profile.full_name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = ActivityLog
        fields = (
            'id',
            'user_email',
            'user_name',
            'category',
            'category_name',
            'title',
            'duration_minutes',
            'points_earned',
            'activity_date',
            'notes',
            'is_public',
            'badge_review_status',
            'created_at',
        )
        read_only_fields = ('id', 'points_earned', 'badge_review_status', 'created_at')


class ChallengeSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True, default='All Activities')
    participant_count = serializers.IntegerField(read_only=True)
    team_points = serializers.IntegerField(read_only=True)
    team_progress_percent = serializers.IntegerField(read_only=True)
    is_goal_reached = serializers.BooleanField(read_only=True)

    class Meta:
        model = Challenge
        fields = (
            'id',
            'title',
            'slug',
            'description',
            'category',
            'category_name',
            'target_points',
            'team_points',
            'team_progress_percent',
            'is_goal_reached',
            'participant_count',
            'start_date',
            'end_date',
            'is_active',
        )


class DepartmentLeaderboardSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(read_only=True)
    annotated_points = serializers.IntegerField(read_only=True)

    class Meta:
        model = Department
        fields = ('id', 'name', 'description', 'member_count', 'annotated_points')

