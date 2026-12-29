"""Browser dependencies used only by offline review scripts."""
import hashlib
import os
import shutil
from pathlib import Path


def chromium_path():
    # None selects the Chromium installed by Playwright.
    return (os.environ.get("BUSARA_CHROMIUM") or shutil.which("chromium")
            or shutil.which("chromium-browser"))


def axe_source(path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != "880970c081707360e64f34cea25ff91892f5bc95675b0776925b9709dd8a68bb":
        raise ValueError("Expected the review copy of axe-core 4.10.3 (axe.js)")
    return data.decode("utf-8")
