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


def inspect(blob, variant):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        files = {n: z.read(n) for n in z.namelist()}
    require(blob == once(variant))
    for name in PAGES:
        require((b'class="core"' in files[name + ".html"]) == (name == "index"))
    offline(files, variant)
    headers = dict(
        line.strip().split(": ", 1)
        for line in files["_headers"].decode().splitlines()[1:]
    )
    for width, height in [(1440, 960), (360, 800)]:
        mobile = width == 360
        for mode in ["live", "static", "reduced"]:
            context = browser.new_context(
                viewport={"width": width, "height": height},
                has_touch=mobile,
                is_mobile=mobile,
                service_workers="block",
                java_script_enabled=mode != "static",
                reduced_motion="reduce" if mode == "reduced" else "no-preference",
            )
            page = context.new_page()
            errors = []
            requests = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on(
                "console",
                lambda msg: errors.append(msg.text) if msg.type == "error" else None,
            )
            page.add_init_script(
                """window.framesRun=0;const original=window.requestAnimationFrame.bind(window);
   window.requestAnimationFrame=fn=>original(t=>{window.framesRun++;fn(t)});
   navigator.sendBeacon=()=>{console.error('unexpected beacon');return false}"""
            )

            def route(r):
                req = r.request
                url = urlsplit(req.url)
                name = url.path[1:] or "index.html"
                requests.append(req.method + " " + req.url)
                if (
                    req.method != "GET"
                    or url.query
                    or not req.url.startswith(origin + "/")
                    or name not in files
                ):
                    errors.append(req.url)
                    return r.abort()
                r.fulfill(
                    body=files[name],
                    headers=headers,
                    content_type=mimetypes.guess_type(name)[0]
                    or "application/octet-stream",
                )

            context.route("**/*", route)
            page.goto(origin + "/")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(150)
            require(page.locator(".core").get_attribute("data-variant") == variant)
            require(
                page.locator("#face").get_attribute("points")
                == "30,40 170,40 135,160 65,160"
            )
            require(page.locator(".side").count() == (0 if variant == "A" else 2))
            require(page.locator("#primary a").count() == 6)
            button = page.locator("#motion")
            page.screenshot(path=shots / f"{variant}-{width}-{mode}.png")
            box = page.locator(".core").bounding_box()
            x = box["x"] + box["width"] * 0.8
            y = box["y"] + box["height"] * 0.35
            field = page.locator(".field").last
            solid = page.locator("#solid")
            rest = solid.get_attribute("transform")
            if mode == "static":
                require(
                    not button.is_visible() and page.locator("#primary").is_visible()
                )
            else:
                if mobile:
                    page.locator("#menu").tap()
                    require(page.locator("#primary").is_visible())
                    page.locator("#menu").tap()
                    require(not page.locator("#primary").is_visible())
                if mobile:
                    page.touchscreen.tap(x, y)
                else:
                    page.mouse.move(x, y)
                page.wait_for_timeout(250)
                if mode == "reduced":
                    require(
                        button.is_disabled()
                        and field.get_attribute("transform") is None
                        and page.evaluate("framesRun") == 0
                    )
                else:
                    require(field.get_attribute("transform") is not None)
                    require(
                        (solid.get_attribute("transform") == rest) == (variant == "A")
                    )
                    page.screenshot(path=shots / f"{variant}-{width}-response.png")
                    until = time.monotonic() + 4
                    while field.get_attribute("transform") is not None:
                        require(time.monotonic() < until)
                        page.wait_for_timeout(80)
                    n = page.evaluate("framesRun")
                    page.wait_for_timeout(200)
                    require(
                        n == page.evaluate("framesRun")
                        and solid.get_attribute("transform") == rest
                    )
                    button.click()
                    require(button.get_attribute("aria-pressed") == "false")
                    page.mouse.move(x - 20, y)
                    page.wait_for_timeout(100)
                    require(field.get_attribute("transform") is None)
                    button.click()
                    if mobile:
                        session = context.new_cdp_session(page)
                        for event, yp in [
                            ("touchStart", 600),
                            ("touchMove", 530),
                            ("touchMove", 440),
                            ("touchMove", 350),
                            ("touchEnd", 0),
                        ]:
                            session.send(
                                "Input.dispatchTouchEvent",
                                {
                                    "type": event,
                                    "touchPoints": [{"x": 170, "y": yp}] if yp else [],
                                },
                            )
                            page.wait_for_timeout(50)
                        require(page.evaluate("scrollY") > 60)
                    else:
                        page.mouse.move(x, y)
                        page.wait_for_timeout(90)
                        page.evaluate("window.scrollTo(0,document.body.scrollHeight)")
                        page.wait_for_timeout(180)
                        require(field.get_attribute("transform") is None)
                        page.evaluate("scrollTo(0,0)")
                        page.wait_for_timeout(100)
                        page.mouse.move(x - 80, y + 15)
                        page.wait_for_timeout(90)
                        require(field.get_attribute("transform") is not None)
                        page.evaluate(
                            """Object.defineProperty(document,"hidden",{configurable:true,value:true});document.dispatchEvent(new Event("visibilitychange"))"""
                        )
                        require(field.get_attribute("transform") is None)
                        page.evaluate(
                            """delete document.hidden;document.dispatchEvent(new Event("visibilitychange"))"""
                        )
                        page.mouse.move(x - 55, y + 5)
                        page.wait_for_timeout(80)
                        page.emulate_media(reduced_motion="reduce")
                        page.wait_for_timeout(100)
                        require(
                            button.is_disabled()
                            and field.get_attribute("transform") is None
                        )
            if errors:
                raise AssertionError(errors)
            print(
                json.dumps(
                    dict(
                        variant=variant,
                        width=width,
                        mode=mode,
                        load_ms=page.evaluate(
                            "performance.getEntriesByType('navigation')[0].loadEventEnd"
                        ),
                        frames=page.evaluate("window.framesRun||0"),
                        scroll=page.evaluate("scrollY"),
                        requests=requests,
                    )
                ),
                flush=True,
            )
            context.close()


with sync_playwright() as api:
    browser = api.chromium.launch(
        executable_path="/usr/bin/chromium", args=["--no-sandbox"]
    )
    for variant in "ABC":
        directory = root / variant

        def read(n):
            return (directory / n).read_bytes()

        from release import digest

        handoff(
            read("artifact.zip"),
            read("manifest.json"),
            read("manifest.sig"),
            trusted_key=read("demo.pub"),
            expected_commit=revision,
            approved_digest=digest(read("manifest.json")),
            receive=lambda blob: inspect(blob, variant),
        )
    page = browser.new_page(viewport={"width": 1360, "height": 420})
    page.route(
        "**/*",
        lambda route: (
            route.fulfill(
                path=str(preview / urlsplit(route.request.url).path.lstrip("/"))
            )
            if route.request.url.startswith("https://preview.invalid/")
            else route.abort()
        ),
    )
    page.goto("https://preview.invalid/B/index.html")
    page.evaluate("document.fonts.ready")
    require(page.locator("#motion").is_visible())
    page.mouse.move(1100, 300)
    page.wait_for_timeout(160)
    require(page.locator(".field").first.get_attribute("transform") is not None)
    cards = []
    for v in "ABC":
        html = (preview / v / "index.html").read_text()
        cards.append(html[html.index("<svg") : html.index("</svg>") + 6])
    source = mark.read_text().replace("'DM Serif Display'", "Display")
    cards.insert(0, source)
    blocks = "".join(
        f'<section><h2>{title}</h2>{svg.replace("url(#","url(#"+str(i)+"-").replace("id=\"","id=\""+str(i)+"-")}</section>'
        for i, (title, svg) in enumerate(
            zip(
                ["Repository mark", "A · Flat", "B · Extruded", "C · Architectural"],
                cards,
            )
        )
    )
    page.set_content(
        '<link rel="stylesheet" href="style.css"><style>body{display:flex;background:#051523;color:white}section{width:25%;text-align:center}section:first-child{background:#f8f6f1;color:#001a33}svg{width:100%;height:280px}section:first-child svg{width:175px}h2{font-size:25px}</style>'
        + blocks
    )
    page.evaluate("document.fonts.ready")
    page.screenshot(path=shots / "comparison.png")
    browser.close()
(preview / "index.html").write_text(
    """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Busara Core | Design review</title><link rel="stylesheet" href="review.css"><main><p>BUSARA LABS / G2</p><h1>The Busara Core</h1><img src="comparison.png" alt="Repository emblem beside the flat, extruded and architectural refinements"><nav><a href="A/index.html">A · Flat →</a><a href="B/index.html">B · Extruded →</a><a href="C/index.html">C · Architectural →</a></nav><p>Move your pointer across the emblem or touch it. Use the motion button to pause. Return here with your browser’s Back button.</p></main></html>"""
)
(preview / "review.css").write_text(
    """body{margin:6vw;background:#051523;color:#f8f6f1;font:16px/1.65 system-ui}h1{font:normal clamp(32px,5vw,82px) Georgia}img{width:100%}nav{display:flex;flex-wrap:wrap;gap:18px;margin:24px 0}a{color:#051523;background:#e0bd66;padding:12px 24px;text-decoration:none}p{color:#d3dce5}"""
)
(preview / "comparison.png").write_bytes((shots / "comparison.png").read_bytes())
