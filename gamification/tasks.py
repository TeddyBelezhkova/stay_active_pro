from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task
def send_badge_review_email_task(user_email, full_name, badge_name, decision):
    subject = f"StayActive Pro: Badge Claim '{badge_name}' {decision.title()}"
    if decision == 'approved':
        message = (
            f"Hi {full_name},\n\n"
            f"Great news! HR has approved your '{badge_name}' badge claim. "
            f"It is now displayed on your StayActive Pro profile.\n\n"
            f"Keep up the great work!"
        )
    else:
        message = (
            f"Hi {full_name},\n\n"
            f"Your '{badge_name}' badge claim was declined by HR. "
            f"Check the badge criteria and feel free to submit a new entry with clear photo proof.\n\n"
            f"Stay active!"
        )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user_email],
        fail_silently=True,
    )
    return f"Badge review email ({decision}) sent to {user_email}"


@shared_task
def notify_challenge_goal_reached_task(challenge_id):
    from gamification.models import Challenge

    challenge = Challenge.objects.filter(pk=challenge_id).first()
    if not challenge or not challenge.is_goal_reached:
        return "Challenge goal not reached or challenge missing."

    recipient_emails = list(
        challenge.participants.exclude(email='').values_list('email', flat=True)
    )
    if not recipient_emails:
        return "No participant emails to notify."

    send_mail(
        subject=f"Team Goal Reached: {challenge.title}!",
        message=(
            f"Congratulations!\n\n"
            f"Your team has reached the {challenge.target_points}-point goal for '{challenge.title}'. "
            f"The completed challenge achievement is now unlocked on your profile!"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=recipient_emails,
        fail_silently=True,
    )
    return f"Notified {len(recipient_emails)} participants for challenge '{challenge.title}'"