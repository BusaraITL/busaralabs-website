"""Non-personal revision metadata only. There is no intake or identity model."""

from django.db import models

EDITORIAL = ("home", "about", "solutions", "products", "careers", "doctrine")
LEGAL = ("privacy", "terms", "cookies", "disclaimer")


class Revision(models.Model):
    page = models.CharField(max_length=20)
    digest = models.CharField(max_length=64)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(page__in=EDITORIAL + LEGAL), name="approved_pages"
            ),
            models.CheckConstraint(
                condition=models.Q(digest__regex="^[0-9a-f]{64}$"), name="sha256_hex"
            ),
            models.UniqueConstraint(fields=("page", "digest"), name="unique_revision"),
        ]


class DraftEvent(models.Model):
    revision = models.OneToOneField(Revision, on_delete=models.PROTECT)
    principal = models.CharField(max_length=30)
    recorded = models.DateTimeField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(principal__in=("demo_content", "demo_privacy")),
                name="known_editor",
            )
        ]
