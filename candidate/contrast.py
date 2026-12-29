"""Resolve axe's text contrast referrals on the signed B2 build."""
import csv, io, json, re, sys, zipfile, mimetypes
from pathlib import Path
from urllib.parse import urlsplit
from review_tools import chromium_path
from playwright.sync_api import sync_playwright
from corporate_test import verify
from release import PAGES

root = Path(sys.argv[1])
with zipfile.ZipFile(io.BytesIO(verify(root / 'B2'))) as z:
    files = {k: z.read(k) for k in z.namelist()}

def luminance(rgb):
    def linear(v):
        return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return sum(linear(x / 255) * w for x,w in zip(rgb,(.2126,.7152,.0722)))

def rgb(s):
    return tuple(map(int, re.findall(r'\d+', s)))

def serve(r):
    name = urlsplit(r.request.url).path[1:]
    assert r.request.url.startswith('https://review.invalid/') and name in files
    r.fulfill(body=files[name],content_type=mimetypes.guess_type(name)[0])

with sync_playwright() as api, (root/'contrast.csv').open('w') as f:
    browser = api.chromium.launch(executable_path=chromium_path())
    page = browser.new_page()
    page.route('**/*',serve)
    writer = csv.writer(f)
    writer.writerow(['route','width','component','foreground','background','ratio','WCAG 1.4.3','action'])
    cases = failures = 0
    scans = json.loads((root/'axe.json').read_text())
    expected = {(slug, width) for slug in PAGES for width in (360, 1440)}
    assert len(scans) == len(expected)
    assert {(slug, width) for slug, width, _ in scans} == expected
    assert all(not result['violations'] for _, _, result in scans)
    for slug,width,result in scans:
        for rule,targets in result['incomplete']:
            assert rule == 'color-contrast'
            cases += 1
            page.set_viewport_size(dict(width=width,height=900))
            page.goto('https://review.invalid/'+slug+'.html')
            page.evaluate('document.fonts.ready')
            for selector, in targets:
                matches = page.locator(selector).all()
                assert matches
                for el in matches:
                    if selector == 'text':
                        # Bound the brightest possible face under the gradient.
                        fg = rgb(el.evaluate("e=>getComputedStyle(e).fill"))
                        face = rgb(page.locator('#face').evaluate("e=>getComputedStyle(e).fill"))
                        light = page.locator('#light stop').first
                        tint = rgb(light.evaluate("e=>getComputedStyle(e).stopColor"))
                        alpha = float(light.get_attribute('stop-opacity')) * float(
                            page.locator('#face + polygon').get_attribute('opacity'))
                        bg = tuple(round(a*(1-alpha)+b*alpha) for a,b in zip(face,tint))
                        assert all(a<=b for a,b in zip(face,tint))
                    else:
                        front,back = el.evaluate("""e=>{
                            const c=getComputedStyle(e).color;
                            for(;e;e=e.parentElement){
                                const s=getComputedStyle(e);
                                if(s.opacity!='1'||s.backgroundImage!='none')throw Error('unsupported blend');
                                if(s.backgroundColor.startsWith('rgb('))return [c,s.backgroundColor];
                            }
                        }""")
                        fg,bg = rgb(front),rgb(back)
                    a,b = sorted([luminance(fg),luminance(bg)])
                    ratio = (b+.05)/(a+.05)
                    logo = selector == 'text'
                    failures += not logo and ratio < 4.5
                    status = 'EXEMPT logotype (gradient bound)' if logo else ('PASS' if ratio>=4.5 else 'FAIL')
                    writer.writerow([slug,width,selector,fg,bg,round(ratio,3),status,'adjust colour' if status=='FAIL' else 'none'])
    print(cases,'page-width cases',failures,'failures')
    assert cases == sum(len(result["incomplete"]) for _, _, result in scans)
    assert not failures
    page.emulate_media(forced_colors='active',reduced_motion='reduce')
    page.goto('https://review.invalid/index.html')
    for i,node in enumerate(page.locator('.node').all()):
        node.focus()
        assert node.evaluate("n=>n.matches(':focus-visible') && getComputedStyle(n).outlineStyle!='none'")
        assert node.locator('.local-title').is_visible()
        assert page.locator(f'#info{i}').is_visible()
        page.keyboard.press('Escape')
        assert not page.locator('[data-info]:visible').count()
    print('Forced colours, keyboard outline, reduced motion and Escape on all four nodes')
    browser.close()
