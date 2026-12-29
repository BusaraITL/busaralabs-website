"""G2 homepage assertions. Run python hero_test.py DIR containing {B1,B2}/artifact.zip.

Chromium routing never falls through to the network. Screens and JSONL are
written below DIR. This is an interaction audit, not a release-signing authority.
"""

from hashlib import sha256
from io import BytesIO
import json
import mimetypes
from pathlib import Path
import re
import sys
import time
import traceback
from urllib.parse import urlsplit
from zipfile import ZipFile
from review_tools import chromium_path
from playwright.sync_api import sync_playwright

ORIGIN = "https://busara.invalid"
WIDTHS = (320, 360, 390, 768, 850, 851, 900, 1024, 1100, 1280, 1440, 1920)
CONCEPTS = (
    ("Problem", "Identify the underlying problem."),
    ("Understanding", "Investigate before making assumptions."),
    ("Institution", "Establish rules, responsibilities and safeguards."),
    ("Technology", "Build technology around the established understanding."),
)
FIELD = '.core .field[data-active="true"]'
NODE = ".core button.node"
INFO = ".core .reveal [data-info]"
PROBE = """
window.__frames=0;
const original=window.requestAnimationFrame.bind(window);
window.requestAnimationFrame=fn=>original(t=>{window.__frames++; fn(t)});
navigator.sendBeacon=()=>{console.error('Unexpected beacon'); return false};
"""
GEOMETRY = """() => {
  const rect = el => {
    const b=el.getBoundingClientRect();
    return [b.x,b.y,b.right,b.bottom];
  };
  function intersect(a,b) {
    const r=rect(a),s=rect(b);
    return Math.min(r[2],s[2])-Math.max(r[0],s[0]) > .75
        && Math.min(r[3],s[3])-Math.max(r[1],s[1]) > .75;
  }
  const errors=[];
  const one=s=>document.querySelector(s);
  const scene=one('.scene'), pitch=one('.pitch');
  if (document.documentElement.scrollWidth>innerWidth+1) errors.push('horizontal overflow');
  if (intersect(scene,pitch)) errors.push('scene and pitch overlap');
  if (intersect(scene,pitch.querySelector('h1'))) errors.push('scene and headline overlap');
  const nodes=Array.from(document.querySelectorAll('button.node')).filter(n=>n.getClientRects().length);
  const motion=one('#motion');
  if(motion && motion.getClientRects().length) nodes.push(motion);
  nodes.forEach((n,i)=>{
    const [left,top,right,bottom]=rect(n);
    if(right-left<44 || bottom-top<44) errors.push('undersized target '+i);
    if(left<-.5 || right>innerWidth+.5) errors.push('target outside viewport '+i);
    if(nodes.slice(i+1).some(m=>intersect(n,m))) errors.push('overlapping targets '+i);
    const cx=(left+right)/2,cy=(top+bottom)/2;
    if(cy>=0 && cy<innerHeight && !n.contains(document.elementFromPoint(cx,cy))) errors.push('obscured target '+i);
  });
  const local=Array.from(scene.querySelectorAll('.local-title')).filter(n=>n.getClientRects().length);
  const expanded=scene.querySelector('[aria-expanded=true]');
  if(local.length!==(expanded && innerWidth>=851 ? 1 : 0)) errors.push('local title count');
  for(const title of local){
    const [x,y,r,b]=rect(title), [l,t,h,k]=rect(scene);
    if(title.parentNode!==expanded || title.textContent!==expanded.ariaLabel ||
       getComputedStyle(title).writingMode!=='horizontal-tb' || x<l-1 || r>h+1 || y<t-1 || b>k+1 ||
       nodes.some(m=>m!==expanded && intersect(title,m))) errors.push('local title geometry '+[x,y,r,b,l,t,h,k]);
  }
  const labels=[...document.querySelectorAll('.reveal [data-info]')].filter(n=>n.getClientRects().length);
  labels.forEach(n=>{
    const [left,top,right,bottom]=rect(n);
    if(nodes.some(m=>intersect(n,m))) errors.push('label touches a control');
    if(intersect(pitch,n)) errors.push('label and pitch overlap');
    if(left<-.5 || right>innerWidth+.5) errors.push('label outside viewport');
    if(n.scrollWidth>n.clientWidth+1 || n.scrollHeight>n.clientHeight+1) errors.push('label overflow');
    for (let el=n;el;el=el.parentElement) {
      const css=getComputedStyle(el);
      if(css.writingMode!=='horizontal-tb') errors.push('vertical text');
      if(css.transform!=='none'){
        const mat=new DOMMatrixReadOnly(css.transform);
        if (mat.b || mat.c || mat.a<=0 || mat.d<=0 || !mat.is2D) errors.push('rotated or distorted label');
      }
      const bounds=rect(el);
      if(['hidden','clip'].includes(css.overflowX) && (left<bounds[0]-1 || right>bounds[2]+1)) errors.push('label clipped on x');
      if(['hidden','clip'].includes(css.overflowY) && (top<bounds[1]-1 || bottom>bounds[3]+1)) errors.push('label clipped on y');
    }
  });
  return {errors,scene:rect(scene),pitch:rect(pitch),targets:nodes.map(rect),labels:labels.map(rect)};
}"""


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def box_center(el):
    box = el.bounding_box()
    return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2


def inspect_layout(page):
    measured = page.evaluate(GEOMETRY)
    check(not measured["errors"], measured)
    return measured


def state(page, index):
    data = page.evaluate(
        """([node,info,field])=>{
      const all=s=>Array.from(document.querySelectorAll(s));
      const marked=(s,f)=>all(s).flatMap((el,i)=>f(el)?[i]:[]);
      const texts=all(info).filter(el=>el.getClientRects().length).map(el=>el.innerText);
      return {texts,
        buttons:marked(node,el=>el.getAttribute('aria-expanded')==='true'),
        labels:marked(info,el=>el.getClientRects().length>0),
        fields:marked('.core .field',el=>el.matches(field))};
    }""",
        [NODE, INFO, FIELD],
    )
    expected = [] if index is None else [index]
    check(
        all(data[k] == expected for k in ("buttons", "labels", "fields")),
        f"{index=} {data}",
    )
    if index is not None:
        text = " ".join(data["texts"][0].split()).casefold()
        check(
            all(part.casefold() in text for part in CONCEPTS[index]), f"{index=} {text}"
        )


def wait_rest(page):
    until = time.monotonic() + 5
    while page.locator(".field[transform]").count():
        check(time.monotonic() < until, "motion did not settle")
        page.wait_for_timeout(60)
    before = page.evaluate("__frames")
    page.wait_for_timeout(180)
    check(before == page.evaluate("__frames"), "animation frame loop still running")
    return before


def rest_signature(page):
    return page.evaluate(
        """()=>[...document.querySelectorAll('.field,#solid,.side')].map(el=>[el.getAttribute('transform'),el.getAttribute('points')])"""
    )


def test_page(browser, files, variant, width, mode, pictures, report):
    mobile = width <= 850
    height = {
        320: 720,
        360: 800,
        390: 844,
        768: 1024,
        850: 1050,
        851: 780,
        900: 800,
        1024: 768,
        1100: 800,
        1280: 850,
        1440: 960,
        1920: 1080,
    }[width]
    context = browser.new_context(
        viewport=dict(width=width, height=height),
        service_workers="block",
        has_touch=mobile,
        is_mobile=mobile,
        reduced_motion="reduce" if mode == "reduced" else "no-preference",
        java_script_enabled=mode != "static",
    )
    page = context.new_page()
    page.set_default_timeout(3000)
    page.add_init_script(PROBE)
    errors = report["errors"]
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "console", lambda msg: errors.append(msg.text) if msg.type == "error" else None
    )
    headers = dict(
        line.strip().split(": ", 1)
        for line in files["_headers"].decode().splitlines()[1:]
    )

    def intercept(route):
        r = route.request
        url = urlsplit(r.url)
        name = url.path[1:] or "index.html"
        report["requests"].append([r.method, r.url])
        if (
            r.method != "GET"
            or not r.url.startswith(ORIGIN + "/")
            or url.query
            or name not in files
        ):
            errors.append("unexpected request " + r.url)
            return route.abort()
        route.fulfill(
            body=files[name],
            headers=headers,
            content_type=mimetypes.guess_type(name)[0] or "application/octet-stream",
        )

    context.route("**/*", intercept)

    def shot(label):
        if label != "failure" and (
            mode == "reflow"
            or (mode == "reduced" and label not in {"rest", "keyboard-4-Technology"})
        ):
            return
        if width in (360, 1440) or label in ("failure", "850-851"):
            path = pictures / f"{variant}-{width}-{mode}-{label}.jpg"
            if label.startswith("touch") or label == "menu":
                page.wait_for_timeout(300)  # allow the browser's tap overlay to clear
            elif label.startswith(("keyboard", "hover")):
                page.wait_for_timeout(150)
            if mode != "static":
                page.screenshot(path=path, quality=84)
                return
            bottom = page.locator(".hero").evaluate(
                "el=>Math.ceil(el.getBoundingClientRect().bottom+scrollY)"
            )
            page.screenshot(
                path=path,
                quality=88,
                full_page=True,
                clip={"x": 0, "y": 0, "width": width, "height": bottom},
            )

    try:
        response = page.goto(ORIGIN + "/")
        check(response.status == 200, "homepage unavailable")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(80)
        scene = page.locator(".scene")
        nodes = page.locator(NODE)
        motion = page.locator("#motion")
        nav = page.locator("#primary")
        menu = page.locator("#menu")
        check(
            page.locator(".core").get_attribute("data-variant") == variant,
            "variant mismatch",
        )
        check(
            page.locator("#face").get_attribute("points")
            == "30,40 170,40 135,160 65,160",
            "incorrect official geometry",
        )
        check(page.locator(".core .field").count() == 4, "contour group count")
        check(
            page.locator(".core svg text").first.text_content().strip() == "B",
            "letter B missing",
        )
        check(
            page.locator('.core a[href^="/doctrine"]').count() >= 1,
            "Doctrine path missing",
        )
        check(nav.locator("a").count() == 8, "primary links absent")
        check(
            page.locator("form,input,iframe,[style]").count() == 0,
            "intake, iframe or inline styling",
        )
        check(
            page.evaluate(
                "!localStorage.length && !sessionStorage.length && !document.cookie"
            ),
            "storage present",
        )
        report["geometry"] = inspect_layout(page)
        shot("rest")
        if mode == "static":
            check(
                scene.is_visible() and nav.is_visible() and not motion.is_visible(),
                "static access",
            )
            for title, body in CONCEPTS:
                content = " ".join(
                    page.locator(".core").inner_text().casefold().split()
                )
                check(
                    title.casefold() in content and body.casefold() in content,
                    title + " missing without JS",
                )
            return
        check(nodes.count() == 4, "interactive node count")
        check(
            motion.is_visible() and "motion" in motion.aria_snapshot().lower(),
            "missing motion control",
        )
        state(page, None)
        check(
            motion.get_attribute("aria-pressed")
            == ("false" if mode == "reduced" else "true"),
            "motion state",
        )
        check(
            motion.is_disabled() == (mode == "reduced"),
            "motion toggle reduced-motion lock",
        )
        distances = page.evaluate(
            """()=>Array.from(document.querySelectorAll('.field')).map((field,i)=>{
            const [x,y]=field.dataset.anchor.split(',').map(Number);
            const point=new DOMPoint(x,y).matrixTransform(field.getScreenCTM());
            const box=document.querySelectorAll('.node')[i].getBoundingClientRect();
            return Math.hypot(box.x+box.width/2-point.x,box.y+box.height/2-point.y);
        })"""
        )
        report["anchor_error_px"] = distances
        check(max(distances) < 2, "detached node " + str(distances))
        if width in (360, 1440):
            session = context.new_cdp_session(page)
            ax = session.send("Accessibility.getFullAXTree")["nodes"]
            report["screen_reader_proxy"] = [
                (el["name"]["value"], el.get("description", {}).get("value"))
                for el in ax
                if el.get("role", {}).get("value") == "button"
                and el.get("name", {}).get("value") in {c[0] for c in CONCEPTS}
            ]
            check(
                report["screen_reader_proxy"] == list(CONCEPTS),
                report["screen_reader_proxy"],
            )
            session.detach()
        for index, (title, _) in enumerate(CONCEPTS):
            check(
                page.get_by_role("button", name=re.compile(title, re.I)).count() == 1,
                "missing accessible name " + title,
            )
        if mobile:
            check(
                menu.is_visible() and not nav.is_visible(), "mobile menu initially open"
            )
            menu.tap()
            check(
                nav.is_visible() and menu.get_attribute("aria-expanded") == "true",
                "menu opening",
            )
            shot("menu")
            page.keyboard.press("Escape")
            check(
                not nav.is_visible() and menu.evaluate("n=>document.activeElement===n"),
                "menu dismissal focus",
            )
        else:
            check(nav.is_visible() and not menu.is_visible(), "desktop menu visibility")
        # Start at the top and reach all four in natural focus order.
        report["focus_order"] = []
        for _ in range(32):
            page.keyboard.press("Tab")
            n = nodes.evaluate_all("els=>els.indexOf(document.activeElement)")
            if n < 0:
                continue
            report["focus_order"].append(n)
            state(page, n)
            check(
                nodes.nth(n).evaluate(
                    """el=>{const c=getComputedStyle(el);return el.matches(':focus-visible') && (parseFloat(c.outlineWidth)>0 || c.boxShadow!=='none')}"""
                ),
                "focus ring missing",
            )
            inspect_layout(page)
            shot(f"keyboard-{n+1}-{CONCEPTS[n][0]}")
            if len(report["focus_order"]) == 4:
                break
        check(report["focus_order"] == [0, 1, 2, 3], report["focus_order"])
        page.keyboard.press("Escape")
        state(page, None)
        page.evaluate("document.activeElement.blur()")
        if width in (850, 851, 900, 1024, 1100):
            shot("850-851")
        if mode == "reflow":
            # Emulate mobile pinch zoom, then independently enlarge root type.
            session = context.new_cdp_session(page)
            session.send("Emulation.setPageScaleFactor", {"pageScaleFactor": 2})
            report["emulated_pinch"] = page.evaluate("visualViewport.scale")
            check(report["emulated_pinch"] > 1.9, "pinch enlargement")
            session.send("Emulation.setPageScaleFactor", {"pageScaleFactor": 1})
            session.detach()
            page.evaluate("document.documentElement.style.fontSize='200%'")
            page.wait_for_timeout(120)
            report["root_font"] = page.evaluate(
                "getComputedStyle(document.documentElement).fontSize"
            )
            report["large_type"] = inspect_layout(page)
            for n in range(4):
                nodes.nth(n).focus()
                state(page, n)
                inspect_layout(page)
            return
        if mode == "live" and width not in (360, 1440):
            return
        scene.evaluate("el=>el.scrollIntoView({block:'center'})")
        page.wait_for_timeout(100)
        rest = rest_signature(page)
        if mobile:
            for n in range(4):
                nodes.nth(n).tap()
                state(page, n)
                inspect_layout(page)
                shot(f"touch-{n+1}")
                page.keyboard.press("Escape")
                state(page, None)
            page.evaluate("document.activeElement.blur()")
            motion_count = page.evaluate("__frames")
            x, y = box_center(scene)
            page.touchscreen.tap(x + 42, y + 12)
            page.wait_for_timeout(120)
            if mode == "live":
                check(page.evaluate("__frames") > motion_count, "touch motion missing")
                report["after_touch"] = wait_rest(page)
            cdp = context.new_cdp_session(page)
            start = page.evaluate("scrollY")
            for kind, dy in [
                ("touchStart", 0),
                ("touchMove", -45),
                ("touchMove", -115),
                ("touchMove", -180),
                ("touchEnd", 0),
            ]:
                cdp.send(
                    "Input.dispatchTouchEvent",
                    {
                        "type": kind,
                        "touchPoints": (
                            [{"x": x, "y": y + dy}] if kind != "touchEnd" else []
                        ),
                    },
                )
                page.wait_for_timeout(45)
            report["scroll_delta"] = page.evaluate("scrollY") - start
            check(report["scroll_delta"] > 60, "swipe failed")
        else:
            if mode == "live":
                x, y = box_center(scene)
                page.mouse.move(x + 85, y - 20)
                page.wait_for_timeout(110)
                check(rest_signature(page) != rest, "unresponsive motion")
                shot("pointer")
                report["settled_frames"] = wait_rest(page)
                check(rest_signature(page) == rest, "rest transform changed")
                page.mouse.move(x - 50, y + 30)
                page.wait_for_timeout(100)
                page.evaluate("window.scrollTo(0,document.body.scrollHeight)")
                page.wait_for_timeout(200)
                wait_rest(page)
                check(rest_signature(page) == rest, "offscreen rendering")
                scene.evaluate("el=>el.scrollIntoView({block:'center'})")
                page.wait_for_timeout(120)
                page.mouse.move(x + 40, y - 35)
                page.wait_for_timeout(120)
                page.evaluate(
                    """Object.defineProperty(document,'hidden',{configurable:true,value:true});document.dispatchEvent(new Event('visibilitychange'))"""
                )
                wait_rest(page)
                check(rest_signature(page) == rest, "hidden page rendering")
                page.evaluate(
                    """delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))"""
                )
                page.mouse.move(x + 35, y - 52)
                page.wait_for_timeout(100)
                motion.click()
                check(
                    motion.get_attribute("aria-pressed") == "false"
                    and rest_signature(page) == rest,
                    "pause failed",
                )
                page.wait_for_timeout(80)
            # Exercise exact entry and release radii with decorative motion suppressed.
            ix, iy = box_center(nodes.first)
            cx, cy = box_center(scene)
            d = ((cx - ix) ** 2 + (cy - iy) ** 2) ** 0.5

            def offset(length):
                page.mouse.move(
                    ix + length * (cx - ix) / d, iy + length * (cy - iy) / d
                )
                page.wait_for_timeout(45)

            offset(59)
            offset(30)
            state(page, 0)
            offset(41)
            page.wait_for_timeout(420)
            state(page, 0)
            offset(59)
            page.wait_for_timeout(480)
            state(page, None)
            offset(41)
            state(page, None)
            for n in range(4):
                nodes.nth(n).hover()
                state(page, n)
                inspect_layout(page)
                title = nodes.nth(n).locator('.local-title')
                if title.is_visible():
                    page.mouse.move(*box_center(title), steps=25)
                    page.wait_for_timeout(450)
                    state(page, n)
                shot(f"hover-{n+1}")
                if title.is_visible() and mode == 'live':
                    start = box_center(nodes.nth(n))
                    end = box_center(page.locator(INFO).nth(n))
                    page.mouse.move(*start)
                    for step in range(1, 21):
                        page.mouse.move(*(a + (b-a)*step/20 for a,b in zip(start,end)))
                        page.wait_for_timeout(55)
                        state(page, n)
                page.locator(INFO).nth(n).hover()
                page.wait_for_timeout(430)
                state(page, n)
                page.keyboard.press("Escape")
                state(page, None)
            nodes.first.click()
            page.mouse.move(5, 5)
            page.wait_for_timeout(430)
            state(page, 0)
            page.keyboard.press("Escape")
            state(page, None)
            check(
                rest_signature(page) == rest, "decoration during paused or reduced mode"
            )
            if mode == "live":
                motion.click()
                check(motion.get_attribute("aria-pressed") == "true", "resume failed")
                page.mouse.move(cx + 80, cy)
                page.wait_for_timeout(100)
                page.emulate_media(reduced_motion="reduce")
                wait_rest(page)
                check(rest_signature(page) == rest, "dynamic reduced-motion reset")
        if mode == "reduced":
            check(page.evaluate("__frames") == 0, "unexpected animation frames")
            report["reduced_frames"] = 0
    except Exception:
        shot("failure")
        raise
    finally:
        context.close()
    check(not errors, errors)


def run(folder):
    pictures = folder / "hero-screens"
    pictures.mkdir(exist_ok=True)
    with sync_playwright() as pw, (folder / "hero-results.jsonl").open("w") as log:
        browser = pw.chromium.launch(
            executable_path=chromium_path(), args=["--no-sandbox"]
        )
        print("Chromium", browser.version, flush=True)
        failed = 0
        cases = [(w, "live") for w in WIDTHS] + [
            (w, m) for w in (360, 1440) for m in ["static", "reduced", "reflow"]
        ]
        for variant in ("B1", "B2"):
            data = (folder / variant / "artifact.zip").read_bytes()
            with ZipFile(BytesIO(data)) as z:
                files = {name: z.read(name) for name in z.namelist()}
            for width, mode in cases:
                report = dict(
                    variant=variant,
                    width=width,
                    mode=mode,
                    digest=sha256(data).hexdigest(),
                    errors=[],
                    requests=[],
                )
                try:
                    test_page(browser, files, variant, width, mode, pictures, report)
                except Exception as exc:
                    report["errors"].append(traceback.format_exc())
                ok = not report["errors"]
                failed += not ok
                print(
                    "OK" if ok else "FAIL",
                    variant,
                    width,
                    mode,
                    "" if ok else report["errors"][-1][-460:],
                    flush=True,
                )
                log.write(json.dumps(report) + "\n")
                log.flush()
        browser.close()
    print("Complete", len(cases) * 2, "failures", failed, flush=True)
    check(failed == 0, "unsuccessful interaction scenarios")


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
