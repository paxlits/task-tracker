import time
from celery import shared_task


@shared_task
def send_task_notification(user_email, task_title, action):
    """
    Заглушка для отправки уведомления.
    В реальном проекте здесь был бы вызов email-сервиса.
    """
    time.sleep(2)
    print(f"[УВЕДОМЛЕНИЕ] Пользователю {user_email}: "
          f"задача «{task_title}» — {action}")
    return f"Notification sent to {user_email}"