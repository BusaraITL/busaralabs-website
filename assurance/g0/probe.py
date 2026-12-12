"""Local Chromium comparison. No traffic leaves Playwright's route handler."""
import json, mimetypes, hashlib
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

root = Path.cwd()
with sync_playwright() as api:
    browser = api.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    print('Chromium',browser.version)
    for mode in ['main.js','main.bundle.js','diagnostic.js']:
        source = (root/'assets/js'/mode).read_bytes()
        print(mode,len(source),hashlib.sha256(source).hexdigest())
        for file in sorted(root.glob('*.html')):
            page = browser.new_page(viewport={'width':360,'height':800},service_workers='block')
            blocked,errors=[],[]
            def handle(route):
                req=route.request
                url=urlsplit(req.url)
                path=(root/url.path.lstrip('/')).resolve()
                if req.method!='GET' or url.netloc!='local.invalid' or not path.is_relative_to(root) or not path.is_file():
                    blocked.append(req.method+' '+url.path)
                    return route.abort()
                if path==file:
                    return route.fulfill(content_type='text/html',body=file.read_text().replace('/assets/js/main.js','/assets/js/'+mode))
                route.fulfill(path=str(path),content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')
            page.route('**/*',handle)
            page.on('pageerror',lambda e:errors.append(str(e)[:120]))
            page.goto('https://local.invalid/'+file.name)
            button=page.locator('.bl-nav-burger')
            state=[]
            if button.count() and button.first.is_visible():
                button.first.click(timeout=3000)
                state.append(button.first.get_attribute('aria-expanded'))
                page.keyboard.press('Escape')
                state.append(button.first.get_attribute('aria-expanded'))
            page.wait_for_timeout(120)
            print(json.dumps(dict(page=file.name,scripts=page.eval_on_selector_all('script','els=>els.map(e=>e.getAttribute("src"))'),menu=state,explorer=page.eval_on_selector_all('[data-vx]','els=>els.map(e=>e.innerText.length)'),errors=errors,blocked=blocked)))
            page.close()
    browser.close()
