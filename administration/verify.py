"""Create one isolated PostgreSQL cluster, run Django checks, then discard it."""

import os
import secrets
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def reject_external_settings():
    if any(
        name.startswith(("PG", "DATABASE_", "DJANGO_", "SMTP_", "MAIL_", "EMAIL_"))
        for name in os.environ
    ):
        raise RuntimeError("Remove external runtime settings before testing")


def verify(directory):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection

    settings.configure(
        SECRET_KEY=secrets.token_urlsafe(64),
        DEBUG=False,
        ALLOWED_HOSTS=["testserver"],
        INSTALLED_APPS=["editorial"],
        DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
        ROOT_URLCONF="editorial.urls",
        MIDDLEWARE=[
            "django.middleware.security.SecurityMiddleware",
            "django.middleware.csrf.CsrfViewMiddleware",
            "django.middleware.clickjacking.XFrameOptionsMiddleware",
        ],
        CSRF_COOKIE_SECURE=True,
        SESSION_COOKIE_SECURE=True,
        EMAIL_BACKEND="editorial.mail.NoDelivery",
        LOGGING_CONFIG=None,
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": "postgres",
                "HOST": str(directory),
                "PORT": "5432",
                "OPTIONS": {"connect_timeout": 3},
            }
        },
    )
    django.setup()
    from django.core.mail import get_connection
    from editorial.mail import NoDelivery

    if type(get_connection()) is not NoDelivery:
        raise RuntimeError("Unsafe email transport")
    try:
        print("Django", django.get_version(), flush=True)
        with connection.cursor() as c:
            c.execute("SELECT current_setting('listen_addresses'), inet_server_addr()")
            if c.fetchone() != ("", None):
                raise RuntimeError("Expected a Unix socket without a TCP listener")
            for role in (
                "demo_content",
                "demo_privacy",
                "demo_officer",
                "demo_auditor",
            ):
                c.execute("CREATE ROLE " + connection.ops.quote_name(role) + " NOLOGIN")
        call_command("check")
        call_command("makemigrations", "editorial", dry_run=True, check_changes=True)
        call_command("migrate", interactive=False)
        call_command("migrate", "editorial", "zero", interactive=False)
        call_command("migrate", interactive=False)
        from django.test.utils import get_runner

        # Empty PostgreSQL cluster, no connection to any existing system.
        runner = get_runner(settings)(verbosity=2, interactive=False)
        if runner.run_tests(["editorial"]):
            raise SystemExit(1)
    finally:
        connection.close()


if __name__ == "__main__":
    reject_external_settings()
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python verify.py /path/to/pg17/bin")
    binaries = Path(sys.argv[1]).resolve(strict=True)
    env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
    version = subprocess.check_output(
        [binaries / "postgres", "--version"], env=env, text=True
    )
    if "PostgreSQL) 17." not in version:
        raise RuntimeError("Use PostgreSQL 17")
    print(sys.version, version.strip(), flush=True)
    with TemporaryDirectory(dir="/tmp", prefix="g2-lab-") as temp:
        directory = Path(temp)
        data = directory / "data"
        subprocess.run(
            [
                binaries / "initdb",
                "-D",
                data,
                "--auth-local=peer",
                "--auth-host=reject",
                "--encoding=UTF8",
                "--locale=C",
                "--no-sync",
            ],
            check=True,
            env=env,
            stdout=subprocess.DEVNULL,
        )
        control = [binaries / "pg_ctl", "-D", data, "-w"]
        options = f"-k {directory} -c listen_addresses='' -c unix_socket_permissions=0700 -c jit=off"
        subprocess.run(
            [*control, "-l", directory / "log", "-o", options, "start"],
            check=True,
            env=env,
        )
        try:
            verify(directory)
        finally:
            subprocess.run([*control, "-m", "fast", "stop"], check=True, env=env)
