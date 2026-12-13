"""Isolated signed-preview checks and offline derivatives for owner review."""

from pathlib import Path
from urllib.parse import urlsplit
import sys, io, zipfile, json, mimetypes, re, subprocess, time
from playwright.sync_api import sync_playwright
from release import handoff, require, PAGES
from core import mark
from check_build import once

root = Path(sys.argv[1]).resolve()
preview = root / "preview"
preview.mkdir()
revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
origin = "https://busara.invalid"
shots = root / "screens"
shots.mkdir()


def offline(files, variant):
    out = preview / variant
    out.mkdir()
    for name, data in files.items():
        if name.endswith(".html"):
            html = (
                data.decode()
                .replace('src="/', 'src="')
                .replace('href="/DMSerif', 'href="DMSerif')
                .replace('href="/style.css', 'href="style.css')
            )
            html = re.sub(
                'href="/([a-z-]*)',
                lambda m: 'href="' + (m[1] or "index") + ".html",
                html,
            )
            data = html.encode()
        elif name == "style.css":
            data = data.replace(b"url(/", b"url(")
        elif name.startswith("_"):
            continue
        (out / name).write_bytes(data)


from corporate_test import verify

for variant in ("B1", "B2"):
    blob = verify(root / variant)
    require(blob == once(variant))
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        files = {k: z.read(k) for k in z.namelist()}
    for p in PAGES:
        require((b'class="core"' in files[p + ".html"]) == (p == "index"))
    offline(files, variant)
(preview / "index.html").write_text(
    """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Busara Core · B1 and B2</title><link rel="stylesheet" href="review.css"></head>
<body><main><p>BUSARA LABS / G2</p><h1>The Busara Core</h1><div class="choice">
<a href="B1/index.html">B1 · Restrained →</a><a href="B2/index.html">B2 · Architectural →</a></div>
<img src="comparison.jpg" alt="Standard emblem, restrained B1 and deeper B2 with four Doctrine markers">
<p>Open either version to explore all 13 pages. On Home, move near a number, tap it or press Tab. Use Escape to dismiss the explanation. Motion can be paused without hiding the information.</p>
<p>Use Back to return to this comparison. The two versions share the same content.</p></main></body></html>"""
)
(preview / "review.css").write_text(
    """body{background:#041322;color:#faf8f2;font:16px/1.6 system-ui;margin:4vw}
main{max-width:1280px;margin:auto}h1{font:normal clamp(34px,5vw,64px) Georgia;letter-spacing:-.035em}
.choice{display:flex;gap:16px;flex-wrap:wrap}
a{display:block;background:#e1be72;color:#001a33;padding:12px 20px;text-decoration:none}
img{width:100%;margin-top:26px}p{max-width:65ch;color:#cfdeeb}
section{width:38%;text-align:center}section:first-child{width:24%;background:#faf8f2;color:#001a33}
section:first-child svg{max-width:230px;margin-top:4rem}
section h2{margin:24px 0;font:26px Display,Georgia}
#compare{display:flex}body:has(#compare){margin:0}.legend{display:none}"""
)
with sync_playwright() as api:
    b = api.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    page = b.new_page(viewport={"width": 1440, "height": 520})
    page.route(
        "**/*",
        lambda r: (
            r.fulfill(path=str(preview / urlsplit(r.request.url).path.lstrip("/")))
            if r.request.url.startswith("https://preview.invalid/")
            else r.abort()
        ),
    )
    cards = [mark.read_text().replace("'DM Serif Display'", "Display")]
    for v in ("B1", "B2"):
        page.goto(f"https://preview.invalid/{v}/index.html")
        page.evaluate("document.fonts.ready")
        require(page.locator(".node").count() == 4)
        page.locator(".node").first.focus()
        require(page.locator("#info0").is_visible())
        page.keyboard.press("Escape")
        card = page.locator(".scene").evaluate("el=>el.outerHTML")
        card = (
            card.replace("url(#", f"url(#{v}")
            .replace('id="', f'id="{v}')
            .replace('class="scene"', f'class="scene {v}"')
        )
        cards.append(card)
    import core

    (preview / "positions.css").write_text(
        "".join(
            core.node_css(v).replace(".node.", f".{v} .node.") for v in ("B1", "B2")
        )
    )
    page.set_content(
        '<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="../review.css"><link rel="stylesheet" href="../positions.css"><div id="compare">'
        + "".join(
            f"<section><h2>{t}</h2>{c}</section>"
            for t, c in zip(
                ["Original emblem", "B1 · Restrained", "B2 · Architectural"], cards
            )
        )
        + "</div>"
    )
    page.evaluate("document.fonts.ready")
    page.screenshot(path=preview / "comparison.jpg", quality=94)
    page.goto("https://preview.invalid/index.html")
    require(page.locator("img").evaluate("el=>el.naturalWidth>0"))
    b.close()
