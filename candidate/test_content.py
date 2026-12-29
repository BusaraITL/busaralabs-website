import tempfile
import unittest
from pathlib import Path

import content
from build import build, pages, render, redirects
from release import capture, PAGES


class PublicContent(unittest.TestCase):
    def test_duka_identity(self):
        for route in ("", "products", "products/duka"):
            self.assertEqual(render(route).count('class="duka-mark"'), 1)
        self.assertNotIn("duka-mark", render("products/paamoja"))
        self.assertIn('href="/contact#product"', render("products/duka"))

    def test_canonical(self):
        self.assertEqual(set(PAGES), {slug or 'index' for slug in pages})
        for route, expected in {
            '': [content.INTRO, content.AVAILABILITY, content.HEADLINE],
            'about': [*content.DESCRIPTION, content.VISION, content.MISSION, *content.GEOGRAPHY],
            'infrastructure': content.INFRA
        }.items():
            page = render(route)
            for paragraph in expected:
                self.assertIn(paragraph, page)
        self.assertEqual(redirects['research-journal'], 'research')
        self.assertEqual(redirects['paamoja'], 'products/paamoja')

    def test_waitlist(self):
        page = render("products/paamoja")
        self.assertNotIn("products/paamoja/waitlist", pages)
        self.assertIn('href="https://paamoja.com/waitlist"', page)
        self.assertIn("expression of interest", page)
        self.assertNotIn("<form", page)

    def test_availability(self):
        self.assertEqual(set(content.PRODUCTS), {'duka', 'paamoja'})
        for slug in content.PRODUCTS:
            self.assertIn('In development', render('products/'+slug))
        self.assertEqual(len(content.SERVICES), 4)
        for slug, (_, status, _, explanation, *_) in content.SERVICES.items():
            self.assertIn(status, ['Limited availability','Available','Market validation'])
            for page in ('', 'solutions', 'solutions/'+slug):
                self.assertIn(status, render(page))
                self.assertIn(explanation, render(page))

    def test_quotation_scope(self):
        for route in pages:
            html = render(route)
            self.assertNotRegex(html, r"(?i)(?:KES|KSh|USD|[$€£])\s*[0-9]")
            if route.startswith("solutions/") or route == "contact":
                from urllib.parse import quote
                import re
                topics = {
                    "contact": "Business services",
                    "solutions/cloud-hosting": "Cloud hosting and infrastructure",
                    "solutions/managed-it": "Managed IT and technical services",
                    "solutions/software-development": "Software development and integrations",
                    "solutions/domains-email": "Domains and business email",
                }
                expected = ["mailto:sales@busaralabs.com?subject=" + quote(
                    action + " - " + topics[route], safe="")
                    for action in ("Quotation request", "Requirements discussion")]
                if route == "contact":
                    expected.append("mailto:sales@busaralabs.com?subject=Infrastructure%20enquiry")
                self.assertCountEqual(re.findall(r'href="(mailto:sales@[^"]+)"', html), expected)
                self.assertIn("does not place an order", html)
                if route == "solutions/software-development":
                    self.assertIn("Limited availability", html)
                    self.assertIn("separate quotation", html)
                elif route == "solutions/managed-it":
                    self.assertIn("Available", html)
                    self.assertIn("once you accept the quotation", html)
                elif route != "contact":
                    self.assertIn("Market validation", html)
            elif route == "data-protection":
                self.assertIn('<a href="mailto:compliance@busaralabs.com?subject=Data%20protection%20enquiry">compliance@busaralabs.com</a>', html)
            else:
                self.assertNotIn("mailto:", html)
            self.assertNotIn("Online business enquiries are currently closed", html)

    def test_public_boundary(self):
        for route in pages:
            html = render(route)
            for forbidden in ('<form','<iframe','<input','wholesale','reseller','api_token','sourceMappingURL'):
                self.assertNotIn(forbidden.lower(), html.lower())
        self.assertEqual(len(content.CHANNELS),7)
        self.assertIn('no studies open',render('research'))
        self.assertIn('no approved publications',render('research/publications'))

    def test_nested_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            public = Path(tmp).resolve()/'public'
            build(public)
            extra = public/'research'/'draft.html'
            extra.touch()
            with self.assertRaises(ValueError):
                capture(public)
            extra.unlink()
            outside = public.parent/'outside'
            (public/'research').rename(outside)
            (public/'research').symlink_to(outside)
            with self.assertRaises((ValueError, OSError)):
                capture(public)

class Editorial(unittest.TestCase):
    def test_signed_text_only(self):
        from unittest.mock import patch
        import updates, json
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.exceptions import InvalidSignature
        key = Ed25519PrivateKey.generate()
        with tempfile.TemporaryDirectory() as d, patch.object(updates,"PUBLIC_KEY",key.public_key().public_bytes_raw()):
            path = Path(d)/"updates.json"
            def sign(sections):
                sig = key.sign(b"busara/editorial/v1\0"+json.dumps(sections,sort_keys=True,separators=(",",":")).encode())
                path.write_text(json.dumps(dict(sections=sections,signature=sig.hex())))
            sign({"about":"<script>test</script>"})
            sections = updates.read_updates(path)
            self.assertIn("&lt;script&gt;test",render("about",sections=sections))
            self.assertNotIn("&lt;script&gt;test",render("careers",sections=sections))
            path.write_text(path.read_text().replace("test","changed"))
            with self.assertRaises(InvalidSignature):
                updates.read_updates(path)
            sign({"privacy":"text"})
            with self.assertRaises(ValueError):
                updates.read_updates(path)

class MailRoutes(unittest.TestCase):
    def test_destinations(self):
        import re
        from urllib.parse import parse_qs, urlsplit
        for route in pages:
            links = re.findall(r'href="(mailto:[^"]+)"', render(route))
            service = route.startswith('solutions/')
            self.assertEqual(len(links), 8 if route == 'contact' else 2 if service else int(route == "data-protection"))
            for link in links:
                url = urlsplit(link)
                params = parse_qs(url.query, strict_parsing=True)
                self.assertEqual(list(params), ['subject'])
                subject, = params['subject']
                self.assertTrue(subject.isprintable())
                if subject == 'Data protection enquiry':
                    expected = 'compliance'
                elif subject == 'Infrastructure enquiry' or subject.startswith(('Quotation request - ', 'Requirements discussion - ')):
                    expected = 'sales'
                else:
                    expected = 'hello'
                self.assertEqual(url.path, expected + '@busaralabs.com')
                if service:
                    self.assertTrue(subject.endswith(' - ' + content.SERVICES[route.split('/')[1]][0]))
        for key in content.CHANNELS:
            section = render('contact').split('id="'+key+'"',1)[1].split('</div>',1)[0]
            mailbox = {'business': 'sales', 'infrastructure': 'sales',
                       'data-protection': 'compliance'}.get(key, 'hello')
            self.assertIn('mailto:' + mailbox + '@busaralabs.com', section)
            if key=='data-protection':
                self.assertNotIn('hello@', section)
