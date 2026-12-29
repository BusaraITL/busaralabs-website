"""Run against the local demonstration signature, with no network fallback."""

import sys, io, json, zipfile, mimetypes, subprocess
from urllib.parse import urlsplit
from pathlib import Path
from review_tools import chromium_path, axe_source
from playwright.sync_api import sync_playwright
from enquiry_mail import allowed
from release import PAGES, handoff, digest, require
from hero_test import WIDTHS


def verify(directory):
    def read(name):
        return (directory / name).read_bytes()

    return handoff(
        read("artifact.zip"),
        read("manifest.json"),
        read("manifest.sig"),
        trusted_key=read("demo.pub"),
        expected_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        approved_digest=digest(read("manifest.json")),
        receive=lambda blob: blob,
    )


def scan(browser, blob, folder, axe):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        files = {n: z.read(n) for n in z.namelist()}
    headers = dict(
        line.strip().split(": ", 1)
        for line in files["_headers"].decode().splitlines()[1:]
    )
    counts = {}
    errors = []
    findings = []
    origin = "https://busara.invalid"
    pics = folder / "pages"
    pics.mkdir(exist_ok=True)
    for width in WIDTHS:
        ctx = browser.new_context(
            viewport={"width": width, "height": 900}, service_workers="block"
        )
        p = ctx.new_page()
        p.on("pageerror", lambda exc: errors.append(str(exc)))
        p.on(
            "console",
            lambda m: (
                errors.append(m.text)
                if m.type == "error" and "404" not in m.text
                else None
            ),
        )

        def route(r):
            req = r.request
            url = urlsplit(req.url)
            name = url.path[1:] or "index"
            if name in PAGES:
                name += ".html"
            if (
                req.method != "GET"
                or not req.url.startswith(origin + "/")
                or url.query
                or name not in files
            ):
                errors.append(req.url)
                return r.abort()
            counts[name] = counts.get(name, 0) + 1
            r.fulfill(
                body=files[name],
                headers=headers,
                content_type=mimetypes.guess_type(name)[0]
                or "application/octet-stream",
                status=404 if name == "404.html" else 200,
            )

        ctx.route("**/*", route)
        p.add_init_script(
            "navigator.sendBeacon=()=>{console.error('beacon');return false}"
        )
        for slug in PAGES:
            print(width, slug, flush=True)
            res = p.goto(origin + "/" + ("" if slug == "index" else slug))
            require(res.status == (404 if slug == "404" else 200))
            p.evaluate("document.fonts.ready")
            require(p.locator(".brand").all_text_contents() == ["Busara Labs"] * 2)
            require(p.locator(".brand img").evaluate_all("els=>els.length===2 && els.every(i=>i.naturalWidth && i.src.endsWith('/busara-labs-mark-light.svg'))"))
            require("Busara Infrastructure and Technology Labs Limited" in p.locator("footer").inner_text())
            state = p.evaluate("""()=>({
   fit:document.documentElement.scrollWidth<=innerWidth,
   forbidden:document.querySelectorAll('form,iframe,input,[style],script:not([src])').length,
   scripts:[...document.scripts].map(s=>s.getAttribute('src')),
   titles:[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(h=>Number(h.tagName[1])),
   links:[...document.links].map(a=>a.href),
   stores:localStorage.length+sessionStorage.length+document.cookie.length,
   number:document.querySelectorAll('#primary a').length,
   menu:!!document.querySelector('#menu').offsetWidth,
   brand:document.querySelector('header .brand').getBoundingClientRect().bottom,
   nav:document.querySelector('#primary').getBoundingClientRect().top})""")
            require(state["fit"] and not state["forbidden"] and not state["stores"])
            require(
                state["scripts"]
                == (["/nav.js", "/core.js"] if slug == "index" else ["/nav.js"])
            )
            require(
                state["titles"].count(1) == 1
                and all(
                    b - a <= 1 for a, b in zip(state["titles"], state["titles"][1:])
                )
            )
            require(state["number"] == 8 and state["menu"] == (width <= 850))
            if width > 850:
                require(state["brand"] > state["nav"])
            for link in state["links"]:
                if link == "https://paamoja.com/waitlist" or link in allowed(slug):
                    continue
                u = urlsplit(link)
                name = (u.path[1:] or "index") + ".html"
                require(u.netloc == "busara.invalid" and name in files)
                if u.fragment:
                    require(('id="' + u.fragment + '"').encode() in files[name])
            if width in (360, 1440) or (
                width in (850, 851, 1024)
                and slug in ("index", "doctrine", "products", "solutions")
            ):
                p.screenshot(
                    path=pics / f"{slug.replace('/', '-')}-{width}.jpg",
                    type="jpeg",
                    quality=83,
                    full_page=True,
                )
            if width in (360, 1440):
                p.evaluate("()=>{" + axe + "\n}")
                result = p.evaluate(
                    """async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {passes:r.passes.length,incomplete:r.incomplete.map(i=>[i.id,i.nodes.map(n=>n.target)]),violations:r.violations.map(v=>[v.id,v.nodes.map(n=>[n.target,n.failureSummary])])}}"""
                )
                findings.append([slug, width, result])
                print("axe", slug, width, result["violations"], flush=True)
                (folder / "axe.json").write_text(json.dumps(findings, indent=2))
            if errors:
                raise AssertionError(errors)
        ctx.close()
    print("requests", counts)
    require(len(findings) == 2 * len(PAGES) and not any(i[2]["violations"] for i in findings))


if __name__ == "__main__":
    if sys.argv[3:] == ["--paired"]:
        WIDTHS = (360, 1440)
    elif sys.argv[3:]:
        raise SystemExit("Only --paired is supported")
    out = Path(sys.argv[1])
    with sync_playwright() as api:
        browser = api.chromium.launch(
            executable_path=chromium_path(), args=["--no-sandbox"]
        )
        scan(browser, verify(out / "B2"), out, axe_source(sys.argv[2]))
