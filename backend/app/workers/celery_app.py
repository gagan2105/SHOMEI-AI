"""SHOMEI AI - Celery Application Configuration"""

from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "shomei",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
)


@celery_app.task(name="shomei.health.ping")
def ping() -> str:
    """Simple health-check task for verifying worker connectivity."""
    return "pong"
