import importlib
import re
from pathlib import Path

import yaml

from markio.services.task_manager import AsyncTaskManager
from markio.settings import settings


def test_runtime_falls_back_to_memory_when_redis_backend_without_redis(monkeypatch):
    monkeypatch.setattr(settings, "task_queue_backend", "redis")
    monkeypatch.setattr(settings, "redis_enabled", False)

    from markio.services import runtime

    reloaded = importlib.reload(runtime)
    manager = reloaded.get_task_manager()
    assert isinstance(manager, AsyncTaskManager)


def test_compose_redis_service_uses_redis_task_backend():
    compose_path = Path(__file__).resolve().parents[1] / "compose.yaml"
    compose = yaml.safe_load(compose_path.read_text())
    environment = compose["services"]["markio"]["environment"]
    volumes = compose["services"]["markio"]["volumes"]

    assert "PYTHONPATH=/workspace" in environment
    assert "REDIS_ENABLED=true" in environment
    assert "TASK_QUEUE_BACKEND=redis" in environment
    assert "./data:/workspace/data" in volumes
    assert "./outputs:/workspace/outputs" in volumes


def test_dockerfile_builds_console_assets_in_image():
    dockerfile_path = Path(__file__).resolve().parents[1] / "Dockerfile"
    dockerfile = dockerfile_path.read_text(encoding="utf-8")

    assert re.search(
        r"^FROM (--platform=\S+ )?node:22-bookworm-slim AS frontend-builder$",
        dockerfile,
        re.MULTILINE,
    )
    assert "corepack prepare pnpm@10.29.2 --activate" in dockerfile
    assert "pnpm install --frozen-lockfile" in dockerfile
    assert "RUN pnpm run build" in dockerfile
    assert "COPY --from=frontend-builder /markio/webapp /workspace/markio/webapp" in dockerfile


def test_frontend_dockerfile_uses_markio_branding():
    dockerfile_path = Path(__file__).resolve().parents[1] / "frontend" / "Dockerfile"
    dockerfile = dockerfile_path.read_text(encoding="utf-8")

    assert "Markio Frontend" in dockerfile
    assert "markio-frontend:latest" in dockerfile
    assert "COPY --from=builder /markio/webapp /usr/share/nginx/html/console" in dockerfile
    assert "try_files $uri $uri/ /console/index.html;" in dockerfile
    assert "Tianshu" not in dockerfile
    assert "tianshu" not in dockerfile
