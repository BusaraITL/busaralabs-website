"""Offline sizing and loopback Chromium measurements, no requests to third parties."""

import gzip, threading, time, tempfile, io, json, zipfile, sys, statistics, functools, subprocess
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from corporate_test import verify
from playwright.sync_api import sync_playwright
from release import require, digest


class Files(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def measure(browser, blob, label):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        files = {n: z.read(n) for n in z.namelist()}
    html = files["index.html"]
    svg = html[html.index(b"<svg") : html.index(b"</svg>") + 6]
    sizes = {
        k: [len(v), len(gzip.compress(v, mtime=0))]
        for k, v in (files | {"hero.svg (in HTML)": svg}).items()
    }
    print(
        json.dumps(dict(variant=label, archive=digest(blob), sizes_raw_gzip=sizes)),
        flush=True,
    )
    with tempfile.TemporaryDirectory() as tmp:
        for name, data in files.items():
            if name.endswith((".html", ".css", ".woff2", ".js", ".svg")):
                (Path(tmp) / name).write_bytes(data)
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), functools.partial(Files, directory=tmp)
        )
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = "http://127.0.0.1:" + str(server.server_port)
        try:
            for i in range(3):
                page = browser.new_page(
                    viewport={"width": 390, "height": 844},
                    has_touch=True,
                    is_mobile=True,
                    service_workers="block",
                )
                session = page.context.new_cdp_session(page)
                session.send("Network.enable")
                session.send("Network.setCacheDisabled", {"cacheDisabled": True})
                session.send(
                    "Network.emulateNetworkConditions",
                    dict(
                        offline=False,
                        latency=150,
                        downloadThroughput=200000,
                        uploadThroughput=93750,
                        connectionType="cellular4g",
                    ),
                )
                session.send("Emulation.setCPUThrottlingRate", {"rate": 4})
                session.send("Performance.enable")
                page.add_init_script(
                    """window.lsh=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.lsh+=e.value}).observe({type:'layout-shift',buffered:true});window.ticks=0;const fn=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=cb=>fn(t=>{ticks++;cb(t)})"""
                )
                page.goto(origin + "/")
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(200)

                def task():
                    return next(
                        m["value"]
                        for m in session.send("Performance.getMetrics")["metrics"]
                        if m["name"] == "TaskDuration"
                    )

                cpu = task()
                count = page.evaluate("ticks")
                page.wait_for_timeout(400)
                require(count == page.evaluate("ticks"))
                idle = task() - cpu
                started = task()
                if label != "B":
                    # Synthetic dispatch to next two native callbacks, without automation transport.
                    ms = page.evaluate(
                        """async()=>{let b=document.querySelector('.node');let start=performance.now();b.click();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return performance.now()-start}"""
                    )
                    require(page.locator("#info0").is_visible())
                else:
                    ms = None
                page.touchscreen.tap(220, 510)
                page.wait_for_timeout(2200)
                used = task() - started
                data = page.evaluate(
                    """()=>({load:performance.getEntriesByType('navigation')[0].loadEventEnd,clsUpperBound:lsh,ticks:ticks,transfer:performance.getEntriesByType('resource').reduce((s,o)=>s+o.transferSize,performance.getEntriesByType('navigation')[0].transferSize)})"""
                )
                print(
                    json.dumps(
                        dict(
                            variant=label,
                            run=i + 1,
                            task_ms=used * 1000,
                            idle400_ms=idle * 1000,
                            dispatch_to_two_frames_ms=ms,
                            **data
                        )
                    ),
                    flush=True,
                )
                page.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    root = Path(sys.argv[1])
    with sync_playwright() as api:
        b = api.chromium.launch(
            executable_path="/usr/bin/chromium", args=["--no-sandbox"]
        )
        baseline = Path(sys.argv[2]).read_bytes()
        require(
            digest(baseline)
            == "148f0c1537b31a4149924a5f271bdafc2e6b9bcff60f905872533478edce27b5"
        )
        measure(b, baseline, "G2-003-B2")
        for v in ["B1", "B2"]:
            measure(b, verify(root / v), v)
        b.close()
