"""A closed Django application for local checks. No administrative endpoints."""

from django.http import HttpResponseNotFound
from django.urls import re_path


def closed(request):
    return HttpResponseNotFound(
        b"", headers={"Cache-Control": "no-store", "X-Robots-Tag": "noindex"}
    )


urlpatterns = [re_path(r"^", closed)]
