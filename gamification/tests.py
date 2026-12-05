from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core import mail
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from activities.models import ActivityCategory, ActivityLog
from gamification.models import Challenge
from gamification.tasks import notify_challenge_goal_reached_task

User = get_user_model()


class ChallengeAndGamificationTests(TestCase):
    def setUp(self):
        self.employee = User.objects.create_user(
            email='runner@test.local',
            password='Password123!',
        )
        self.non_participant = User.objects.create_user(
            email='coachpotato@test.local',
            password='Password123!',
        )
        manager_group, _ = Group.objects.get_or_create(name='Managers')
        self.manager = User.objects.create_user(
            email='manager@test.local',
            password='Password123!',
        )
        self.manager.groups.add(manager_group)

        self.running = ActivityCategory.objects.create(
            name='Running',
            points_per_minute=10,
            icon_name='activity',
        )
        self.yoga = ActivityCategory.objects.create(
            name='Yoga',
            points_per_minute=10,
            icon_name='heart',
        )

    def test_challenge_validation_rejects_end_date_before_start_date(self):
        challenge = Challenge(
            title='Invalid Dates Challenge',
            description='Broken range',
            target_points=200,
            start_date=date.today(),
            end_date=date.today() - timedelta(days=1),
        )
        with self.assertRaises(ValidationError):
            challenge.full_clean()

    def test_challenge_counts_only_matching_category_and_participants(self):
        challenge = Challenge.objects.create(
            title='Running Team Goal',
            description='Only running logs from joined members count',
            category=self.running,
            target_points=500,
            start_date=date.today() - timedelta(days=1),
            end_date=date.today() + timedelta(days=7),
            created_by=self.manager,
        )
        challenge.participants.add(self.employee)

        # Counts: participant + Running category (25 * 10 = 250 pts)
        ActivityLog.objects.create(
            user=self.employee,
            category=self.running,
            title='Park Run',
            duration_minutes=25,
            activity_date=date.today(),
        )
        # Ignored: wrong category (Yoga)
        ActivityLog.objects.create(
            user=self.employee,
            category=self.yoga,
            title='Morning Stretch',
            duration_minutes=30,
            activity_date=date.today(),
        )
        # Ignored: user has not joined this challenge
        ActivityLog.objects.create(
            user=self.non_participant,
            category=self.running,
            title='Solo Run',
            duration_minutes=40,
            activity_date=date.today(),
        )

        self.assertEqual(challenge.team_points, 250)
        self.assertEqual(challenge.team_progress_percent, 50)
        self.assertFalse(challenge.is_goal_reached)

    def test_challenge_goal_reached_triggers_participant_email_task(self):
        challenge = Challenge.objects.create(
            title='Quick 100pt Sprint',
            description='Reach 100 points together',
            category=self.running,
            target_points=100,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=5),
            created_by=self.manager,
        )
        challenge.participants.add(self.employee)

        ActivityLog.objects.create(
            user=self.employee,
            category=self.running,
            title='Sprint Session',
            duration_minutes=15,
            activity_date=date.today(),
        )

        self.assertTrue(challenge.is_goal_reached)
        result = notify_challenge_goal_reached_task(challenge.pk)
        self.assertIn('Notified 1 participants', result)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Quick 100pt Sprint', mail.outbox[0].subject)

    def test_regular_employee_cannot_access_challenge_create_page(self):
        self.client.force_login(self.employee)
        response = self.client.get(reverse('gamification:challenge-create'))
        self.assertEqual(response.status_code, 403)

    def test_manager_can_create_challenge(self):
        self.client.force_login(self.manager)
        response = self.client.post(
            reverse('gamification:challenge-create'),
            {
                'title': 'Winter Endurance',
                'description': 'Team endurance goal',
                'category': self.running.pk,
                'target_points': 1000,
                'start_date': date.today().isoformat(),
                'end_date': (date.today() + timedelta(days=10)).isoformat(),
                'is_active': True,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Challenge.objects.filter(title='Winter Endurance').exists())

    def test_employee_cannot_join_two_active_challenges_in_same_category(self):
        first = Challenge.objects.create(
            title='First Running Challenge',
            description='Active running goal 1',
            category=self.running,
            target_points=300,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=7),
            is_active=True,
        )
        second = Challenge.objects.create(
            title='Second Running Challenge',
            description='Active running goal 2',
            category=self.running,
            target_points=400,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=10),
            is_active=True,
        )

        self.client.force_login(self.employee)
        self.client.post(reverse('gamification:challenge-toggle-join', kwargs={'slug': first.slug}))
        self.assertTrue(first.participants.filter(pk=self.employee.pk).exists())

        self.client.post(reverse('gamification:challenge-toggle-join', kwargs={'slug': second.slug}))
        self.assertFalse(second.participants.filter(pk=self.employee.pk).exists())