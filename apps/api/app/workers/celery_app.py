from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "mobocal",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_default_queue="default",
    task_routes={"scrape.*": {"queue": "scrapers"}},
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    beat_schedule={
        "geekbench-weekly": {
            "task": "scrape.run",
            "schedule": crontab(day_of_week=1, hour=3),
            "args": ["geekbench"],
        },
        "antutu-weekly": {
            "task": "scrape.run",
            "schedule": crontab(day_of_week=2, hour=3),
            "args": ["antutu"],
        },
        "dxo-camera-weekly": {
            "task": "scrape.run",
            "schedule": crontab(day_of_week=3, hour=3),
            "args": ["dxomark_camera"],
        },
        "dxo-battery-weekly": {
            "task": "scrape.run",
            "schedule": crontab(day_of_week=4, hour=3),
            "args": ["dxomark_battery"],
        },
        "scores-nightly": {
            "task": "scores.recompute",
            "schedule": crontab(hour=4, minute=30),
            "args": ["phone"],
        },
    },
)
