"""Only fixed synthetic role names and hashes enter the temporary database."""

from contextlib import contextmanager
from hashlib import sha256
from unittest.mock import patch
import os

from django.core.mail import get_connection
from django.db import connection, transaction, IntegrityError, ProgrammingError
from django.test import Client, TestCase
from django.test.utils import override_settings

from verify import reject_external_settings
from .models import DraftEvent, Revision

DIGEST = sha256(b"synthetic draft").hexdigest()


@contextmanager
def role(name):
    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute("SET LOCAL ROLE " + connection.ops.quote_name("demo_" + name))
        yield cursor
        cursor.execute("RESET ROLE")


class Isolation(TestCase):
    def test_postgres_unix_only(self):
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_setting('listen_addresses'), inet_server_addr()"
            )
            self.assertEqual(cursor.fetchone(), ("", None))

    def test_external_configuration_rejected(self):
        for key in (
            "PGHOST",
            "PGSERVICE",
            "DATABASE_URL",
            "SMTP_HOST",
            "DJANGO_SETTINGS_MODULE",
        ):
            with self.subTest(key=key), patch.dict(
                os.environ, {key: "fixture.invalid"}
            ):
                with self.assertRaises(RuntimeError):
                    reject_external_settings()

    def test_collection_admin_and_exports_closed(self):
        client = Client(enforce_csrf_checks=True)
        for path in (
            "/api/contact",
            "/api/business",
            "/api/supplier",
            "/admin/",
            "/export",
            "/api/telemetry",
        ):
            with self.subTest(path=path), self.assertNumQueries(0):
                response = client.get(path, secure=True)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response["Cache-Control"], "no-store")
                self.assertEqual(client.post(path, secure=True).status_code, 403)
                self.assertEqual(self.client.post(path, secure=True).status_code, 404)
        self.assertFalse(Revision.objects.exists())

    @override_settings(EMAIL_BACKEND="editorial.mail.NoDelivery")
    def test_delivery_disabled(self):
        with self.assertRaises(PermissionError):
            get_connection().send_messages([])

    def test_scoped_read_and_transactional_event(self):
        with role("content"):
            home = Revision.objects.create(page="home", digest=DIGEST)
        with role("privacy"):
            privacy = Revision.objects.create(page="privacy", digest=DIGEST)
            self.assertFalse(Revision.objects.filter(pk=home.pk).exists())
        with role("content"):
            self.assertFalse(Revision.objects.filter(pk=privacy.pk).exists())
        with role("auditor"):
            self.assertEqual(
                list(
                    DraftEvent.objects.order_by("pk").values_list(
                        "principal", "revision_id"
                    )
                ),
                [("demo_content", home.pk), ("demo_privacy", privacy.pk)],
            )

    def test_forbidden_write_does_not_log_success(self):
        for actor, page in (
            ("content", "privacy"),
            ("privacy", "home"),
            ("officer", "careers"),
        ):
            with self.subTest(actor=actor), self.assertRaises(ProgrammingError), role(
                actor
            ):
                Revision.objects.create(page=page, digest=DIGEST)
        self.assertEqual(DraftEvent.objects.count(), 0)

    def test_officer_cannot_read_content(self):
        with self.assertRaises(ProgrammingError), role("officer"):
            Revision.objects.count()

    def test_db_rejects_invalid_or_duplicate_digest(self):
        with role("content"):
            Revision.objects.create(page="careers", digest=DIGEST)
        for value in ("fixture", DIGEST):
            with self.subTest(value=value), self.assertRaises(IntegrityError), role(
                "content"
            ):
                Revision.objects.create(page="careers", digest=value)
        self.assertEqual(DraftEvent.objects.count(), 1)

    def test_draft_append_only(self):
        with role("content"):
            Revision.objects.create(page="home", digest=DIGEST)
        with self.assertRaises(ProgrammingError), role("content"):
            Revision.objects.update(page="about")

    def test_no_direct_audit_mutation(self):
        for actor in ("content", "privacy", "officer", "auditor"):
            for sql in (
                "UPDATE editorial_draftevent SET principal='demo_content'",
                "DELETE FROM editorial_draftevent",
                "TRUNCATE editorial_draftevent",
                "INSERT INTO editorial_draftevent DEFAULT VALUES",
            ):
                with self.subTest(actor=actor, sql=sql), self.assertRaises(
                    ProgrammingError
                ), role(actor) as cursor:
                    cursor.execute(sql)
