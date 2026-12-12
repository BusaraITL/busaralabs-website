from playwright.sync_api import sync_playwright
from pathlib import Path
import math, sys, time, subprocess

root = Path(sys.argv[1]).resolve()
with sync_playwright() as api:
    b = api.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    p = b.new_page(viewport={"width": 1200, "height": 700})
    from urllib.parse import urlsplit

    p.route(
        "**/*",
        lambda r: (
            r.fulfill(
                path=str(root / "preview" / urlsplit(r.request.url).path.lstrip("/"))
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
            str(root / "Motion.mp4"),
        ],
        stdin=subprocess.PIPE,
    )
    for variant in "ABC":
        p.goto("https://preview.invalid/" + variant + "/index.html")
        p.evaluate("document.fonts.ready")
        p.wait_for_timeout(180)
        p.evaluate(
            """label=>{const a=document.createElement('div');a.textContent=label;a.style.cssText='position:fixed;bottom:0;padding:14px 4%;background:#001a33;color:#fff;width:100%;font:16px Jakarta';document.body.append(a); const dot=document.createElement('div');dot.style.cssText='position:fixed;width:14px;height:14px;border:2px solid white;border-radius:50%;pointer-events:none';document.body.append(dot);document.onpointermove=e=>{dot.style.left=e.clientX-9+'px';dot.style.top=e.clientY-9+'px'}}""",
            {
                "A": "A   /   Flat emblem",
                "B": "B   /   Shallow extrusion",
                "C": "C   /   Architectural field",
            }[variant],
        )
        for i in range(83):
            if i < 56:
                t = i / 55 * 2 * math.pi
                p.mouse.move(910 + 207 * math.cos(t), 355 + 135 * math.sin(t))
            elif i == 56:
                p.mouse.move(600, 580)
            ff.stdin.write(p.screenshot(type="jpeg", quality=92))
    ff.stdin.close()
    assert ff.wait() == 0
    b.close()
