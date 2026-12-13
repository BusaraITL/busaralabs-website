"""Capture actual synthetic local actions as review films. Frame rate is playback only."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import math, sys, subprocess
from urllib.parse import urlsplit

root = Path(sys.argv[1]).resolve()
with sync_playwright() as api:
    b = api.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    for mode in ["motion", "keyboard", "touch"]:
        mobile = mode == "touch"
        p = b.new_page(
            viewport=(
                {"width": 390, "height": 844}
                if mobile
                else {"width": 1280, "height": 800}
            ),
            has_touch=mobile,
            is_mobile=mobile,
        )
        p.route(
            "**/*",
            lambda r: (
                r.fulfill(
                    path=str(
                        root / "preview" / urlsplit(r.request.url).path.lstrip("/")
                    )
                )
                if r.request.url.startswith("https://preview.invalid/")
                else r.abort()
            ),
        )
        ff = subprocess.Popen(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "image2pipe",
                "-framerate",
                "15",
                "-i",
                "-",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "faststart",
                str(root / (mode + ".mp4")),
            ],
            stdin=subprocess.PIPE,
        )

        def shot(n=1):
            frame = p.screenshot(type="jpeg", quality=90)
            for _ in range(n):
                ff.stdin.write(frame)

        for v in ["B1", "B2"]:
            p.goto(f"https://preview.invalid/{v}/index.html")
            p.evaluate("document.fonts.ready")
            p.wait_for_timeout(200)
            p.locator(".pitch small").evaluate(
                "(el,label)=>el.textContent=label", v + " / " + mode + " review"
            )
            shot(12)
            if mode == "motion":
                rect = p.locator(".scene").bounding_box()
                for i in range(75):
                    t = i / 55 * 2 * math.pi
                    if i < 56:
                        p.mouse.move(
                            rect["x"] + rect["width"] * (0.5 + 0.39 * math.cos(t)),
                            rect["y"] + rect["height"] * (0.5 + 0.32 * math.sin(t)),
                        )
                    elif i == 56:
                        p.mouse.move(10, 90)
                    shot()
            else:
                if not mobile:
                    p.locator(".pitch a").last.focus()
                for i in range(4):
                    if mobile:
                        p.locator(".node").nth(i).tap()
                    else:
                        p.keyboard.press("Tab")
                    assert p.locator("#info" + str(i)).is_visible()
                    p.wait_for_timeout(280)
                    shot(25)
                p.keyboard.press("Escape")
                shot(12)
        ff.stdin.close()
        assert ff.wait() == 0
        p.close()
    b.close()
