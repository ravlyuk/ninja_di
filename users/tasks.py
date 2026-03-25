from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_welcome_email(self, username: str, email: str) -> None:
    """Send a welcome email to a newly registered user."""
    try:
        send_mail(
            subject="Ласкаво просимо до Ninja DI!",
            message=(
                f"Привіт, {username}!\n\n"
                "Дякуємо за реєстрацію. Ваш акаунт успішно створено.\n\n"
                "З повагою,\nКоманда Ninja DI"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
    except Exception as exc:
        raise self.retry(exc=exc)
