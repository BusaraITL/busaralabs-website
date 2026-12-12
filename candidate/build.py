from core import art
from pathlib import Path
from html import escape
import shutil

root = Path(__file__).resolve().parent
base = "https://busaralabs.com"
nav = ["", "about", "solutions", "products", "careers", "contact"]
legal = ["privacy", "terms", "cookies", "disclaimer"]
services = [
    (
        "Cloud hosting and infrastructure",
        "For businesses planning where to run applications. Discuss compute, storage and network requirements. Regions and capacity depend on the hosting provider.",
    ),
    (
        "Managed IT and technical services",
        "For organisations maintaining business systems. Discuss device management, troubleshooting and ongoing maintenance. Coverage and support hours require agreement.",
    ),
    (
        "Software development and integrations",
        "For teams connecting tools or replacing manual tasks. Discuss application design, implementation and testing. Integration depends on access to each system and its API.",
    ),
    (
        "Domains and business email",
        "For businesses setting up a web address and mailboxes. Discuss domain selection, DNS and email configuration. Registration and mailbox terms depend on suppliers.",
    ),
]
products = [
    (
        "Duka",
        "Retail business operations software. Busara owns Duka and retains the core software and intellectual property. Customers are intended to control their operational data and configuration under product terms.",
    ),
    (
        "Paamoja",
        "A digital economic infrastructure initiative. Waitlist registration would express interest only. It would create no account, grant no access and reserve no service. Availability remains unconfirmed.",
    ),
]
steps = [
    ("Observe", "Watch how work happens and where it slows down."),
    ("Listen", "Ask the people doing the work what gets in their way."),
    ("Research", "Compare accounts and examine the rules behind recurring problems."),
    ("Validate", "Test whether the evidence supports the explanation."),
    (
        "Design the Institution",
        "Define responsibilities, decisions and safeguards before choosing tools.",
    ),
    (
        "Build What Can Be Trusted",
        "Translate those decisions into technology and check it against the original problem.",
    ),
]
pages = {
    "about": (
        "About Busara Labs",
        "Busara Labs is a commercial technology company. We work on business infrastructure, technical services and our own software products.",
        [
            (
                "How we work",
                "Service work starts with a business requirement. Product development asks whether the same need arises across businesses. Both begin with understanding the work.",
            ),
            ("Our products", products[0][1]),
        ],
        "/doctrine",
        "Read our doctrine",
    ),
    "doctrine": (
        "Infrastructure for Trust",
        "We believe honest effort deserves a fair chance. A recurring problem in a market or a workplace deserves investigation before anyone writes software. Problem → Understanding → Institution → Technology. Technology comes last.",
        steps,
        "/solutions",
        "Explore solutions",
    ),
    "solutions": (
        "Solutions",
        "Four areas of work for businesses. Availability and delivery terms remain unconfirmed.",
        services,
        "/contact#business",
        "Business enquiries",
    ),
    "products": (
        "Products",
        "Duka and Paamoja are both in development. Neither is available for use.",
        products,
        "/about",
        "About Busara Labs",
    ),
    "careers": (
        "Careers",
        "We are not accepting applications. Please do not send a CV or personal details.",
        [
            (
                "Engineering and infrastructure",
                "Software engineering, infrastructure and security cover how systems are built, connected and maintained.",
            ),
            (
                "Product and design",
                "These disciplines investigate business problems and shape how people use software.",
            ),
            (
                "Operations and business development",
                "This work connects business needs with delivery planning and commercial relationships.",
            ),
        ],
        "/doctrine",
        "How we work",
    ),
    "contact": (
        "Contact",
        "Online enquiries are closed. No details can be submitted and no reply will be generated.",
        [
            (
                "Business enquiries",
                "For businesses discussing a service or technical requirement.",
            ),
            (
                "Supplier enquiries",
                "For suppliers describing goods or services they offer to Busara Labs.",
            ),
        ],
        "/privacy",
        "Read the privacy notice",
    ),
    "research-journal": (
        "Research Journal",
        "The journal is under review.",
        [
            (
                "Issue identification",
                "Recognising a recurring problem before proposing a solution.",
            ),
            (
                "Discovery and listening",
                "Testing whether the problem was individual or collective.",
            ),
        ],
        "/doctrine",
        "Our approach",
    ),
    "privacy": (
        "Privacy notice",
        "Draft for this local preview. Busara Infrastructure & Technology Labs Ltd has disabled business and supplier intake.",
        [
            (
                "Your information",
                "This preview has no visitor forms or analytics. Live processing, legal bases, recipients, transfers and retention remain under review.",
            ),
            (
                "Your rights",
                "For access, correction, restriction, deletion or complaints, contact compliance@busaralabs.com. You may also raise a complaint with the Office of the Data Protection Commissioner in Kenya.",
            ),
        ],
        "/cookies",
        "Cookie notice",
    ),
    "terms": (
        "Website terms",
        "Draft for review. This site describes Busara Labs and its areas of work.",
        [
            (
                "Use and ownership",
                "Use this information lawfully. Intellectual property remains with its respective owners.",
            ),
            (
                "Limits",
                "Descriptions are informational. They do not guarantee availability or form a service agreement. External websites have their own terms.",
            ),
        ],
        "/disclaimer",
        "Disclaimer",
    ),
    "cookies": (
        "Cookie notice",
        "This local public preview sets no cookies and loads no analytics or third-party fonts.",
        [],
        "/privacy",
        "Privacy notice",
    ),
    "disclaimer": (
        "Disclaimer",
        "Product plans may change. No service level or launch date is promised.",
        [],
        "/terms",
        "Website terms",
    ),
    "404": (
        "Page not found",
        "The address may have changed. Use the navigation to find a page.",
        [],
        "/",
        "Return home",
    ),
}
redirects = {
    "services": "solutions",
    "work": "solutions",
    "paamoja": "products",
    "privacy-policy": "privacy",
    "terms-of-service": "terms",
    "cookie-policy": "cookies",
    "index": "",
}


def links(items, current):
    return "".join(
        f'<a href="/{p}" '
        + ('aria-current="page"' if current == p else "")
        + f'>{p.title() or "Home"}</a>'
        for p in items
    )


def rows(items, compact=False, status=None):
    result = ""
    for i, (title, body) in enumerate(items):
        target = "solutions" if items == services else "products"
        key = (
            ("business", "supplier")[i]
            if items == pages["contact"][2]
            else target + str(i)
        )
        state = (
            "In development"
            if items == products
            else (
                (status or {}).get(key, "Availability unconfirmed")
                if items == services
                else ""
            )
        )
        badge = f"<small>{escape(state)}</small>" if state else ""
        detail = f"<p>{body}</p>" if not compact else ""
        if items == services:
            detail += (
                f'<a href="/solutions#{key}" aria-label="Explore {title}">→</a>'
                if compact
                else '<a href="/contact#business">Business enquiries →</a>'
            )
        result += f'<article id="{key}"><span>0{i+1}</span><div><h3>{title}</h3>{detail}</div>{badge}</article>'
    return result


def render(p, edits=None, status=None, variant="B"):
    title, desc, items, url, label = pages.get(
        p,
        (
            "Building technology. Enabling possibilities.",
            "Busara Labs is a technology company focused on business software, infrastructure and technical services.",
            [],
            "/solutions",
            "Explore solutions",
        ),
    )
    desc = escape((edits or {}).get(p, desc))
    home = p == ""
    heading = (
        "Building technology.<br><em>Enabling possibilities.</em>" if home else title
    )
    action = f'<a class="button" href="{url}">{label} <b>→</b></a>'
    content = (
        "<h2>Our solutions</h2>"
        + rows(services, True, status)
        + "<h2>Our products</h2>"
        + rows(products)
        + '<a href="/products">Explore products →</a>'
        if home
        else (
            '<h2 class="sr">Details</h2>' + rows(items, False, status) if items else ""
        )
    )
    return (
        (root / "layout.html")
        .read_text()
        .format(
            art=art(variant) if home else "",
            core_script='<script src="/core.js" defer></script>' if home else "",
            title=title,
            desc=desc,
            canonical=base + "/" + p,
            nav=links(nav, p),
            footer=links(["doctrine"] + legal, p),
            mode="home" if home else "inside",
            heading=heading,
            tag="Business technology" if home else "Busara Labs",
            action=action,
            extra='<a href="/contact">Contact us →</a>' if home else "",
            content=content,
        )
    )


def build(out, variant="B"):
    out.mkdir(exist_ok=False)
    for path in [
        "nav.js",
        "style.css",
        "core.js",
        "../assets/images/logo/busara-labs-mark-light.svg",
        "../assets/fonts/dm-serif-display/DMSerifDisplay-Regular.woff2",
        "../assets/fonts/plus-jakarta-sans/PlusJakartaSans-Medium.woff2",
    ]:
        shutil.copy(root / path, out)
    paths = ["", *pages]
    for p in paths:
        (out / ((p or "index") + ".html")).write_text(render(p, variant=variant))
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (out / "sitemap.xml").write_text(
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(
            f"<url><loc>{base}/{p}</loc></url>"
            for p in paths
            if p not in ["404", "research-journal"]
        )
        + "</urlset>"
    )
    (out / "_redirects").write_text(
        "".join(f"/{a} /{b} 301\n" for a, b in redirects.items())
    )
    (out / "_headers").write_text("""/*
  Content-Security-Policy: default-src 'none'; script-src 'self'; connect-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'
  X-Robots-Tag: noindex
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  Permissions-Policy: camera=(), microphone=(), geolocation=()
""")


if __name__ == "__main__":
    build(root / "public")
