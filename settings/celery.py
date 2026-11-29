import os
from pathlib import Path

from celery import Celery
from decouple import Config, RepositoryEnv

env_file = Path(__file__).resolve().parent / ".env"
config = Config(RepositoryEnv(str(env_file)))
env_id = config("BLOG_ENV_ID", default="local")

SETTINGS_MODULE = {
    "local": "settings.env.local",
    "prod": "settings.env.prod",
}
os.environ.setdefault("DJANGO_SETTINGS_MODULE", SETTINGS_MODULE[env_id])

app = Celery("blog")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()