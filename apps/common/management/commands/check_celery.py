from __future__ import annotations

from django.core.management.base import BaseCommand, CommandError

from config import celery_app


class Command(BaseCommand):
    help = "Comprueba broker, workers activos y tareas críticas registradas."

    def add_arguments(self, parser):
        parser.add_argument("--timeout", type=float, default=5.0)

    def handle(self, *args, **options):
        timeout = options["timeout"]
        try:
            with celery_app.connection_for_read() as connection:
                connection.ensure_connection(max_retries=1)
        except Exception as exc:  # noqa: BLE001
            raise CommandError(f"Broker no disponible ({exc.__class__.__name__}).") from exc

        inspector = celery_app.control.inspect(timeout=timeout)
        replies = inspector.ping() or {}
        if not replies:
            raise CommandError("No respondió ningún Celery Worker.")

        registered = inspector.registered() or {}
        required = {
            "apps.common.tasks.system_heartbeat",
            "apps.continuity.tasks.run_backup_task",
            "apps.continuity.tasks.schedule_policy_backups",
        }
        missing = {}
        for worker, tasks in registered.items():
            absent = sorted(required.difference(tasks or []))
            if absent:
                missing[worker] = absent
        if missing:
            raise CommandError(f"Workers sin tareas críticas registradas: {missing}")

        self.stdout.write(self.style.SUCCESS(f"Broker disponible. Workers activos: {', '.join(sorted(replies))}"))
