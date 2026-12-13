from core import art, node_css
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


def link(url, label):
    return f'<a class="textlink" href="{url}">{label} <span aria-hidden="true">→</span></a>'


def icons(i):
    paths = [
        "M6 28 24 19 42 28 24 37Z M6 21 24 12 42 21 M6 14 24 5 42 14 M6 35 24 44 42 35",
        "M5 6H43V33H5Z M24 33V41 M14 41H34 M10 21H17L21 13 27 26 31 19H38",
        "M14 11 2 24 14 37 M34 11 46 24 34 37 M28 6 20 42",
        "M3 24A21 21 0 1 0 45 24 21 21 0 1 0 3 24 M3 24H45 M24 3C9 12 9 36 24 45 39 36 39 12 24 3 M8 11Q24 19 40 11 M8 37Q24 29 40 37",
    ]
    return f'<svg class="glyph" viewBox="0 0 48 48" width="44" height="44" aria-hidden="true"><path d="{paths[i]}"/></svg>'


def pattern(i):
    from math import sin, cos, pi

    paths = []
    for k in range(26):
        if i == 0:
            x, y = k * 6, 82 + 31 * sin(k * 0.19)
            d = f"M{x:.1f},{y:.1f}l70,-38 0,90 -70,38Z"
        else:
            a = k * pi / 26
            x, y = 110 + 57 * cos(a), 104 + 57 * sin(a)
            d = f"M{x:.1f},{y:.1f} Q110 0 {220-x:.1f},{208-y:.1f} Q110 208 {x:.1f},{y:.1f}Z"
        paths.append(f'<path d="{d}"/>')
    return (
        '<svg class="print" viewBox="-4 0 232 212" aria-hidden="true">'
        + "".join(paths)
        + "</svg>"
    )


topics = [
    "Plan a hosting environment",
    "Manage business systems",
    "Connect business software",
    "Set up a business identity",
]
summaries = [
    "Plan the computing, storage and network resources your applications need.",
    "Identify the systems that need maintenance, troubleshooting or day-to-day support.",
    "Define a workflow, design an application or connect tools that need to share information.",
    "Coordinate a domain name, DNS records and mailboxes for your organisation.",
]
answers = [
    "Start with what the application handles, where information must stay and what happens if access is interrupted. Hosting regions, capacity and facilities depend on the provider.",
    "Start with the devices and applications people rely on, who administers them and where work stops when something fails. Responsibilities, coverage and support hours require agreement.",
    "Describe how information moves today and where the same task gets repeated. Access permissions, documentation and existing interfaces determine which connections are possible.",
    "Start with ownership of the domain, who can change records and how many people need addresses. Registration, renewal and mailbox terms depend on suppliers.",
]


def service_content(detail=False):
    cards = []
    for i, (title, _) in enumerate(services):
        action = (
            link("/contact#business", "Business enquiries")
            if detail
            else link(f"/solutions#service{i}", topics[i])
        )
        extra = f"<p>{answers[i]}</p>" if detail else ""
        cards.append(
            f'<article id="service{i}">{icons(i)}<div><h3>{title}</h3><p>{summaries[i]}</p>{extra}{action}</div></article>'
        )
    lead = (
        "<h2>Planning a project</h2>"
        if detail
        else "<div><small>Solutions</small><h2>What does your business need?</h2></div>"
    )
    return f'<section class="wrap section"><div class="intro">{lead}<p>Availability depends on the project and any suppliers involved. No service is currently listed as available to order.</p></div><div class="services {"detail" if detail else ""}">{"".join(cards)}</div></section>'


def product_content(detail=False):
    cards = []
    for i, (title, _) in enumerate(products):
        slug = title.lower()
        body = [
            "Business operations software for retailers. Duka is being designed around the day-to-day work of running a retail business.",
            "A digital economic infrastructure initiative exploring how people and businesses could coordinate across a market.",
        ][i]
        more = [
            "Busara Labs owns Duka and retains the core software and intellectual property. Customers are intended to control their operational data and configuration under product terms.",
            "Paamoja has a separate system for registering interest. Registration does not create an account, reserve a service, provide access or confirm availability. This website collects no waitlist information.",
        ][i]
        action = (
            f"<p>{more}</p>" if detail else link("/products#" + slug, "About " + title)
        )
        cards.append(
            f'<article id="{slug}">{pattern(i)}<div><span class="status">In development</span><h3>{title}</h3><p>{body}</p>{action}</div></article>'
        )
    heading = "Product profiles" if detail else "Products in development"
    return f'<section class="products section wrap"><h2>{heading}</h2><div class="pair {"expanded" if detail else ""}">{"".join(cards)}</div></section>'


def band(tag, title, desc):
    return f'<div class="band"><div class="wrap"><div><small>{tag}</small><h1>{title}</h1></div><p>{desc}</p></div></div>'


def home_content(desc, variant):
    return f"""<section class="hero"><div class="wrap split">
 <div class="pitch"><small>Busara Labs · Business technology</small>
 <h1>Building technology.<br><em>Enabling possibilities.</em></h1>
 <p>{desc}</p><div class="actions"><a class="button" href="/solutions">Explore solutions <span aria-hidden="true">→</span></a>{link('/contact','Contact us')}</div></div>
 {art(variant)}</div></section>
 {service_content()}<div class="neutral">{product_content()}</div>"""


def inside(p, title, desc, items, url, label):
    if p == "doctrine":
        from doctrine import doctrine

        return doctrine()
    if p == "about":
        return (
            band(
                "Company",
                title,
                "Busara Infrastructure &amp; Technology Labs Ltd is a commercial technology company focused on business software, infrastructure and technical services.",
            )
            + f"""
  <section class="section wrap editorial"><div><small>Our starting point</small><h2>Understand the work before designing the system.</h2></div><div><p>A request for software can point to a problem in how decisions are made. Before choosing a tool, we ask where the work breaks down, who deals with it and who has the authority to fix it.</p>{link('/doctrine','Read our Doctrine')}</div></section>
  <div class="neutral"><section class="section wrap editorial"><div><h2>Business services</h2><p>A company may need to host an application, maintain its systems or connect existing tools. The scope starts with that company’s requirements.</p>{link('/solutions','Explore services')}</div><div><h2>Our own products</h2><p>Duka and Paamoja explore needs shared across businesses. Both are in development. Busara owns Duka and retains its core software and intellectual property.</p>{link('/products','Read the product profiles')}</div></section></div>"""
        )
    if p == "solutions":
        return band(
            "Services",
            title,
            "From hosting an application to connecting business systems, start with the work your organisation needs to support.",
        ) + service_content(True)
    if p == "products":
        return band(
            "Product development",
            title,
            "Busara Labs develops its own products alongside business services. Neither product is available for use yet.",
        ) + product_content(True)
    if p == "contact":
        return (
            band(
                "Enquiries",
                title,
                "Online enquiries are closed. No details can be submitted here and no reply will be generated.",
            )
            + f"""<section class="section wrap"><div class="routes"><div id="business"><small>Business</small><h2>Project and service enquiries</h2><p>For organisations with a software, hosting or technical requirement.</p>{link('/solutions','Review the service areas')}</div><div id="supplier"><small>Suppliers</small><h2>Goods and services</h2><p>For suppliers offering goods or services to Busara Labs. Please do not send invoices, banking information or identification documents.</p>{link('/privacy','Read the privacy notice')}</div></div><aside><h2>Data protection</h2><p>For privacy rights and complaints, contact compliance@busaralabs.com. This address is reserved for data protection matters.</p></aside></section>"""
        )
    if p in ("careers", "research-journal"):
        rows = "".join(f"<div><h3>{t}</h3><p>{d}</p></div>" for t, d in items)
        return (
            band("Areas of work" if p == "careers" else "Research", title, desc)
            + f'<section class="wrap section editorial"><div><h2>{"Disciplines" if p=="careers" else "Research themes"}</h2>{link(url,label)}</div><div class="lines">{rows}</div></section>'
        )
    if p == "404":
        return f'<div class="wrap section error"><small>404</small><h1>{title}</h1><p>{desc}</p>{link(url,label)}</div>'
    if p == "cookies":
        items = [
            (
                "Local interaction",
                "Artwork motion and navigation respond in this browser. The site does not store the motion setting. Reloading resets it.",
            ),
            (
                "Additional services",
                "The preview has no marketing or analytics scripts. Hosting and delivery settings require a separate check before release.",
            ),
        ]
    if p == "disclaimer":
        items = [
            (
                "Service descriptions",
                "Any project would require a separate agreement on scope, pricing and delivery.",
            ),
            (
                "Product development",
                "Descriptions of Duka and Paamoja explain their intended purpose. They are not offers of access.",
            ),
        ]
    if p == "privacy":
        items = [
            (
                "Business and supplier enquiries",
                "The preview does not accept business or supplier submissions. It does not collect job applications or Paamoja waitlist details.",
            ),
            (
                "Website interaction",
                "The artwork responds locally to pointer, keyboard and touch input. This site sends no interaction analytics and saves no motion preference.",
            ),
            (
                "Before publication",
                "Live hosting, recipients, security logs, lawful bases, transfers and retention remain subject to verification.",
            ),
            items[1],
        ]
    return (
        f'<div class="wrap section document"><nav aria-label="Legal documents">{links(legal,p)}</nav><article><small>Review draft</small><h1>{title}</h1><p>{desc}</p>'
        + "".join(f"<h2>{t}</h2><p>{d}</p>" for t, d in items)
        + link(url, label)
        + "</article></div>"
    )


def footer(p):
    return f"""<div class="wrap section columns"><div><a href="/" class="brand"><img src="/busara-labs-mark-light.svg" width="48" height="48" alt="">Busara Labs</a><p>Busara Infrastructure &amp; Technology Labs Ltd</p></div>
 <nav aria-label="Company"><strong>Company</strong>{links(['about','doctrine','careers','contact'],p)}</nav>
 <nav aria-label="Services and products"><strong>Our work</strong>{links(['solutions','products'],p)}<a href="/products#duka">Duka</a><a href="/products#paamoja">Paamoja</a></nav>
 <nav aria-label="Legal">{'<strong>Legal</strong>'}{links(legal,p)}</nav></div>"""


def render(p, variant="B1"):
    title, desc, items, url, label = pages.get(
        p,
        (
            "Building technology. Enabling possibilities.",
            "We work with businesses on cloud infrastructure, IT support and software. We also develop our own products, Duka and Paamoja.",
            [],
            None,
            None,
        ),
    )
    content = (
        home_content(desc, variant)
        if not p
        else inside(p, title, desc, items, url, label)
    )
    return (
        (root / "layout.html")
        .read_text()
        .format(
            content=content,
            footer=footer(p),
            title=title,
            desc=escape(desc),
            canonical=base + "/" + p,
            nav=links(nav, p),
            mode=p or "home",
            core_script='<script src="/core.js" defer></script>' if not p else "",
        )
    )


def build(out, variant="B1"):
    out.mkdir(exist_ok=False)
    for path in [
        "nav.js",
        "FontNotices.txt",
        "../assets/fonts/plus-jakarta-sans/PlusJakartaSans-SemiBold.woff2",
        "core.js",
        "../assets/images/logo/busara-labs-mark-light.svg",
        "../assets/fonts/dm-serif-display/DMSerifDisplay-Regular.woff2",
        "../assets/fonts/plus-jakarta-sans/PlusJakartaSans-Medium.woff2",
    ]:
        shutil.copy(root / path, out)
    (out / "style.css").write_text(
        (root / "style.css").read_text()
        + "\n"
        + node_css(variant)
        + "\n"
        + (root / "doctrine.css").read_text()
    )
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
