"""Exercise exact signed bytes locally with intercepted routes. No network fallback."""

from pathlib import Path
import sys, io, zipfile, json, mimetypes
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from release import handoff, PAGES, require


def exercise(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        files = {name: z.read(name) for name in z.namelist()}
    headers = dict(
        line.strip().split(": ", 1)
        for line in files["_headers"].decode().splitlines()[1:]
    )
    origin = "https://busara.invalid"
    counts = {}
    with sync_playwright() as api:
        browser = api.chromium.launch(
            executable_path="/usr/bin/chromium", args=["--no-sandbox"]
        )
        print("Chromium", browser.version)
        for width, height in [(1440, 960), (360, 800), (320, 720)]:
            context = browser.new_context(
                viewport=dict(width=width, height=height),
                service_workers="block",
                reduced_motion="reduce",
            )
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on(
                "console",
                lambda msg: (
                    errors.append(msg.text)
                    if msg.type == "error" and "404" not in msg.text
                    else None
                ),
            )
            page.add_init_script(
                """navigator.sendBeacon = () => { console.error('beacon attempted'); return false };"""
            )

            def intercept(route):
                r = route.request
                url = urlsplit(r.url)
                name = url.path[1:] or "index"
                if name in PAGES:
                    name += ".html"
                if (
                    r.method != "GET"
                    or url.netloc != "busara.invalid"
                    or url.scheme != "https"
                    or url.query
                    or name not in files
                ):
                    errors.append(r.method + " " + r.url)
                    return route.abort()
                counts[name] = counts.get(name, 0) + 1
                route.fulfill(
                    body=files[name],
                    headers=headers,
                    content_type=mimetypes.guess_type(name)[0]
                    or "application/octet-stream",
                    status=404 if name == "404.html" else 200,
                )

            context.route("**/*", intercept)
            for slug in PAGES:
                response = page.goto(origin + "/" + ("" if slug == "index" else slug))
                require(response.status == (404 if slug == "404" else 200))
                page.evaluate("document.fonts.ready")
                require(
                    page.locator("script").evaluate_all(
                        "els=>els.map(el=>el.getAttribute('src'))"
                    )
                    == (["/nav.js", "/core.js"] if slug == "index" else ["/nav.js"])
                )
                require(not page.locator("form,input,iframe,[style]").count())
                require(
                    page.evaluate(
                        "document.body.scrollWidth<=innerWidth && !localStorage.length && !sessionStorage.length && !document.cookie"
                    )
                )
                require(
                    page.locator("h1").count() == 1
                    and page.locator("#primary a").count() == 8
                )
                for link in page.locator("a").evaluate_all(
                    "links=>links.map(a=>a.href)"
                ):
                    if link in ("https://paamoja.com/waitlist", "mailto:hello@busaralabs.com?subject=Quotation%20request", "mailto:hello@busaralabs.com?subject=Requirements%20discussion"):
                        continue
                    target = urlsplit(link)
                    filename = (target.path[1:] or "index") + ".html"
                    require(target.netloc == "busara.invalid" and filename in files)
                    if target.fragment:
                        require(
                            ('id="' + target.fragment + '"').encode() in files[filename]
                        )
                if slug in ("index", "products"):
                    require(page.get_by_text("In development", exact=True).count() == 2)
                if slug == "doctrine":
                    require(
                        page.locator("article h3").all_text_contents()
                        == [
                            "Observe",
                            "Listen",
                            "Research",
                            "Validate",
                            "Design the Institution",
                            "Build What Can Be Trusted",
                        ]
                    )
                if width != 320 and slug in ("index", "doctrine"):
                    page.screenshot(
                        path=str(folder / f"{slug}-{width}.png"), full_page=True
                    )
                page.keyboard.press("Tab")
                require(page.locator(".skip:focus").count() == 1)
                button = page.locator("#menu")
                nav = page.locator("#primary")
                if width <= 850:
                    require(button.is_visible() and not nav.is_visible())
                    button.focus()
                    page.keyboard.press("Enter")
                    require(
                        nav.is_visible()
                        and button.get_attribute("aria-expanded") == "true"
                    )
                    page.keyboard.press("Tab")
                    require(nav.locator("a:focus").count() == 1)
                    page.keyboard.press("Escape")
                    require(
                        not nav.is_visible()
                        and button.get_attribute("aria-expanded") == "false"
                        and button.evaluate("el=>el===document.activeElement")
                    )
                    button.click()
                    require(nav.is_visible())
                    button.click()
                    require(not nav.is_visible())
                else:
                    require(nav.is_visible() and not button.is_visible())
                if errors:
                    raise AssertionError(errors)
                print("OK", width, slug)
            context.close()
        browser.close()
    print("GET inventory", json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    folder = Path(sys.argv[1])

    def read(name):
        return (folder / name).read_bytes()

    handoff(
        read("artifact.zip"),
        read("manifest.json"),
        read("manifest.sig"),
        trusted_key=bytes.fromhex(sys.argv[2]),
        expected_commit=sys.argv[3],
        approved_digest=sys.argv[4],
        receive=exercise,
    )
