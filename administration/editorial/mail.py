"""No network mail transport exists in this experiment."""

from django.core.mail.backends.base import BaseEmailBackend


class NoDelivery(BaseEmailBackend):
    def send_messages(self, email_messages):
        raise PermissionError("Mail disabled")
