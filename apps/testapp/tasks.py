from datetime import timedelta

from celery import shared_task
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db.models import Q
from django.utils import timezone

User = get_user_model()


@shared_task
def send_welcome_email_task(email: str, username: str = "") -> str:
    subject = "Добро пожаловать!"
    message = (
        f"Привет, {username or email}! Регистрация прошла успешно."
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=None,  
        recipient_list=[email],
        fail_silently=False,
    )
    print(f"[WELCOME EMAIL] Отправлено приветствие для {email} ({username})")
    return f"Приветственное письмо отправлено на {email}"


@shared_task
def clean_inactive_users_task(days: int = 30) -> str:
    cutoff = timezone.now() - timedelta(days=days)

    inactive_qs = User.objects.filter(is_active=False).filter(
        Q(last_login__isnull=True, date_joined__lt=cutoff)
        | Q(last_login__lt=cutoff)
    )
    count, _ = inactive_qs.delete()
    result = f"Удалено неактивных пользователей: {count}"
    print(f"[CLEAN INACTIVE] {result}")
    return result


@shared_task
def send_daily_admin_report_task() -> str:
    admin_count = User.objects.filter(is_superuser=True).count()
    moderator_count = User.objects.filter(is_staff=True, is_superuser=False).count()
    user_count = User.objects.filter(is_staff=False, is_superuser=False).count()

    report = (
        "Ежедневный отчёт по пользователям: "
        f"ADMIN={admin_count}, MODERATOR={moderator_count}, USER={user_count}"
    )
    print(report)
    return report