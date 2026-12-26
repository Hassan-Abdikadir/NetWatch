from celery import Celery
from app.config import settings

celery_app = Celery(
    "netwatch_workers",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "poll-all-devices-every-minute": {
            "task": "app.workers.tasks.poll_all_devices",
            "schedule": 60.0,
        }
    },
)
