from django.test import TestCase, override_settings
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core import mail
from django.urls import reverse
from rest_framework.test import APIClient
from activities.forms import ActivityLogForm
from activities.models import ActivityCategory, ActivityLog
from departments.models import Department
from gamification.models import Badge, Challenge
from gamification.tasks import send_badge_review_email_task

User = get_user_model()


class StayActiveCoreAndAPITests(TestCase):
    def setUp(self):
        self.dept = Department.objects.create(
            name='Engineering',
            description='Build a better Ironman',
        )
        self.employee = User.objects.create_user(
            email='emp@test.local',
            password='Password123!',
        )
        self.employee.profile.first_name = 'Elena'
        self.employee.profile.last_name = 'Dimova'
        self.employee.profile.department = self.dept
        self.employee.profile.save()

        self.coworker = User.objects.create_user(
            email='peer@test.local',
            password='Password123!',
        )
        self.coworker.profile.first_name = 'Bozhidar'
        self.coworker.profile.last_name = 'Todorov'
        self.coworker.profile.department = self.dept
        self.coworker.profile.save()

        hr_group, _ = Group.objects.get_or_create(name='HR')
        self.hr_user = User.objects.create_user(
            email='hr@test.local',
            password='Password123!',
        )
        self.hr_user.groups.add(hr_group)
        self.hr_user.profile.first_name = 'Kalina'
        self.hr_user.profile.last_name = 'Ivanova'
        self.hr_user.profile.save()

        self.running = ActivityCategory.objects.create(
            name='Running',
            points_per_minute=10,
            icon_name='activity',
        )
        self.special_cat = ActivityCategory.objects.create(
            name='Special Badge',
            points_per_minute=10,
            icon_name='award',
        )
        self.badge = Badge.objects.create(
            name='Crow Pose Master',
            description='Hold crow pose for 30s',
            badge_type='SPECIAL',
        )

    def test_profile_created_automatically_for_new_user(self):
        new_user = User.objects.create_user(
            email='newcomer@test.local',
            password='Password123!',
        )
        self.assertTrue(hasattr(new_user, 'profile'))
        self.assertEqual(new_user.profile.user, new_user)

    def test_activity_log_calculates_points_automatically(self):
        log = ActivityLog.objects.create(
            user=self.employee,
            category=self.running,
            title='Morning 5K Run',
            duration_minutes=30,
            activity_date=date.today(),
        )
        self.assertEqual(log.points_earned, 300)

    def test_activity_log_form_rejects_future_date(self):
        form = ActivityLogForm(
            data={
                'category': self.running.pk,
                'title': 'Future Workout',
                'duration_minutes': 20,
                'activity_date': date.today() + timedelta(days=2),
                'is_public': True,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn('activity_date', form.errors)

    def test_custom_404_page_renders(self):
        response = self.client.get('/non-existent-page-xyz/')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_employee_blocked_from_hr_badge_review_gets_403(self):
        self.client.force_login(self.employee)
        response = self.client.get(reverse('gamification:badge-review-list'))
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, '403.html')

    def test_peer_cannot_access_another_users_activity_detail_via_api(self):
        private_log = ActivityLog.objects.create(
            user=self.employee,
            category=self.running,
            title='Private Jog',
            duration_minutes=15,
            activity_date=date.today(),
            is_public=False,
        )
        api_client = APIClient()
        api_client.force_authenticate(user=self.coworker)
        response = api_client.get(f'/api/activities/{private_log.pk}/')
        self.assertEqual(response.status_code, 404)

    def test_pending_special_badge_hidden_from_peer_api_feed(self):
        pending_log = ActivityLog.objects.create(
            user=self.employee,
            category=self.special_cat,
            title='Crow Pose Attempt',
            duration_minutes=10,
            activity_date=date.today(),
            is_public=True,
            requested_badge=self.badge,
            badge_review_status='PENDING',
        )

        api_client = APIClient()
        api_client.force_authenticate(user=self.coworker)
        response = api_client.get('/api/activities/')
        self.assertEqual(response.status_code, 200)
        returned_ids = [item['id'] for item in response.data['results']]
        self.assertNotIn(pending_log.id, returned_ids)

    @override_settings(CELERY_TASK_ALWAYS_EAGER=True)
    def test_hr_reject_special_badge_zeros_points_and_sends_email(self):
        claim = ActivityLog.objects.create(
            user=self.employee,
            category=self.special_cat,
            title='Crow Pose Claim',
            duration_minutes=10,
            activity_date=date.today(),
            is_public=True,
            requested_badge=self.badge,
            badge_review_status='PENDING',
        )
        self.assertEqual(claim.points_earned, 100)

        self.client.force_login(self.hr_user)
        response = self.client.post(
            reverse('gamification:badge-review-decide', kwargs={'pk': claim.pk}),
            {'decision': 'reject'},
        )
        self.assertEqual(response.status_code, 302)

        claim.refresh_from_db()
        self.assertEqual(claim.badge_review_status, 'REJECTED')
        self.assertEqual(claim.points_earned, 0)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Rejected', mail.outbox[0].subject)

    def test_drf_token_auth_and_endpoints_return_data(self):
        anon_client = APIClient()
        self.assertEqual(anon_client.get('/api/leaderboard/').status_code, 403)

        token_res = anon_client.post(
            '/api/token/',
            {'username': 'emp@test.local', 'password': 'Password123!'},
            format='json',
        )
        self.assertEqual(token_res.status_code, 200)
        token = token_res.data['token']

        Challenge.objects.create(
            title='December Sprint',
            slug='december-sprint',
            description='Run together',
            category=self.running,
            target_points=500,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=14),
            is_active=True,
        )

        token_client = APIClient()
        token_client.credentials(HTTP_AUTHORIZATION=f'Token {token}')

        self.assertEqual(token_client.get('/api/categories/').status_code, 200)
        self.assertEqual(token_client.get('/api/challenges/').status_code, 200)
        leaderboard_res = token_client.get('/api/leaderboard/')
        self.assertEqual(leaderboard_res.status_code, 200)
        self.assertEqual(leaderboard_res.data[0]['name'], 'Engineering')

    def test_celery_task_direct_execution(self):
        result = send_badge_review_email_task(
            'emp@test.local',
            'Alice Employee',
            'Crow Pose Master',
            'approved',
        )
        self.assertIn('sent to emp@test.local', result)
        self.assertEqual(len(mail.outbox), 1)