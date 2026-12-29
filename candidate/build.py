import enquiry_mail as mail
import updates
from core import art, node_css
from pathlib import Path
from html import escape
import shutil

root = Path(__file__).resolve().parent
base = "https://busaralabs.com"
import content as copy

nav = ["", "about", "infrastructure", "solutions", "products", "research", "careers", "contact"]
legal = list(copy.LEGAL)
pages = {
    "": (copy.HEADLINE, copy.INTRO),
    "about": ("About Busara Labs", copy.DESCRIPTION[0]),
    "infrastructure": copy.INFRA[:2],
    "solutions": ("Solutions", "Start with the task your organisation needs to support. Explore the requirements, limitations and current status of each service."),
    "products": ("Products", "Two products in development explore how retailers work and how businesses coordinate across a market."),
    "research": ("Research", "We study how people and organisations use technology, where existing systems fall short and which questions need closer investigation."),
    "research/publications": ("Research publications", "Selected research findings, with the methods used, sample size and limitations of each study."),
    "careers": ("Careers", "We value people who can explain a problem clearly, listen to those affected and take responsibility for the systems they design."),
    "contact": ("Contact Busara Labs", "Individuals and organisations can email us about any service. Choose the topic that best describes your needs."),
    "doctrine": ("The Busara Doctrine", "Infrastructure for Trust. Explore the purpose, principles and method behind our work."),
    "404": ("Page not found", "The address may have changed. Use the navigation to find a page."),
    **{k:v[:2] for k,v in copy.LEGAL.items()},
    **{"solutions/"+k:(v[0],v[2]) for k,v in copy.SERVICES.items()},
    **{"products/"+k:(v[0],v[1]) for k,v in copy.PRODUCTS.items()},
}
redirects = {"services":"solutions", "work":"solutions", "paamoja":"products/paamoja",
             "research-journal":"research", "privacy-policy":"privacy", "terms-of-service":"terms",
             "cookie-policy":"cookies", "index":""}


def links(items, current):
    return "".join(
        f'<a href="/{p}" '
        + ('aria-current="page"' if current == p else "")
        + f'>{p.replace("-", " ").title() or "Home"}</a>'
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


def feature(title, body, url, action, tag=""):
    return f"""<section class="section wrap editorial"><div>{f'<small>{tag}</small>' if tag else ''}<h2>{title}</h2></div>
    <div><p>{body}</p>{link(url,action)}</div></section>"""


def rows(heading, items, url, label):
    parts = "".join(f'<div><h3>{title}</h3><p>{text}</p></div>' for title,text in items)
    return f'<section class="section wrap editorial"><div><h2>{heading}</h2>{link(url,label)}</div><div class="lines">{parts}</div></section>'


def channel_link(key):
    if key == "business":
        return enquiry_actions()
    address, subject = mail.CHANNELS[key]
    return f'<a class="textlink" aria-label="{subject} via {address}" href="{mail.destination(address, subject)}">{address}</a>'


def enquiry_actions(service=None, planned=False):
    quotation, discussion_url = mail.commercial_links(service)
    quote = '' if planned else f'<a class="button" href="{quotation}">Request a quotation</a>'
    discussion = 'button' if planned else 'textlink'
    return f"""<div class="enquiry-actions">{quote}
    <a class="{discussion}" href="{discussion_url}">Discuss requirements</a>
    </div><p>You can also email {mail.COMMERCIAL} directly. Describe what you need and your preferred timeline. Please leave out passwords and payment details.</p>
    <p>An enquiry does not place an order or commit either party to a service.</p>"""


def services():
    cards = ""
    for i,(slug,(title,status,question,context,*_)) in enumerate(copy.SERVICES.items()):
        cards += f"""<article id="service{i}">{icons(i)}<div><small>{status}</small><h3>{title}</h3>
        <p>{question}</p><p>{context}</p>{link('/solutions/'+slug,'Explore '+title.lower())}</div></article>"""
    return f'<section class="wrap section"><div class="intro"><div><small>Solutions</small><h2>What do you need?</h2></div><p>{copy.AVAILABILITY}</p></div><div class="services">{cards}</div></section>'


def profile(route, title, tagline):
    slug = route.split('/')[1]
    if slug == 'duka':
        action, url = 'Ask about Duka', '/contact#product'
        detail = rows('Counting stock at closing time', [
            ('On the shelf', 'A shopkeeper starts the day with 12 two-kilo packets of maize flour. A delivery brings another 24 of the same size.'),
            ('At the counter', 'By closing time, the shopkeeper has sold 19 packets. The day’s records say there should be 17 left.'),
            ('One packet short', 'There are 16 on the shelf. Was a sale missed, a packet damaged or the delivery short? These are the everyday questions behind Duka.')
        ], '/products', 'All products')
        art = duka_mark()
    else:
        # Inline the repository mark without changing the geometry.
        art = (root.parent / 'assets/images/logo/paamoja-mark.svg').read_text()
        action, url = 'Waitlist information on Paamoja.com', 'https://paamoja.com/waitlist'
        detail = rows('One order, three perspectives', [
            ('The buyer', 'What can I buy, and how will it reach me?'),
            ('The merchant', 'Is the item in stock, and when can it leave the shop?'),
            ('The courier', 'Where do I collect the order, and who is expecting it?')
        ], '/products', 'All products')
    description = copy.PRODUCTS[slug][2]
    if slug == 'paamoja':
        description += ' Joining the waitlist is an expression of interest. It does not create an account, involve payment or guarantee access.'
    status = 'In development'
    return f"""<section class="profile {slug}"><div class="wrap section profile-grid">
    <div><span class="status">{status}</span><h1>{title}</h1>
    <p class="promise">{tagline}</p><p>{description}</p>
    <a class="button" href="{url}">{action} <span aria-hidden="true">→</span></a></div>
    <div class="product-art" aria-hidden="true">{art}</div></div></section>{detail}"""


def duka_mark():
    return (root.parent / "assets/images/logo/duka-concept.svg").read_text()


def products():
    cards = ""
    for i,(slug,(title,tag,desc)) in enumerate(copy.PRODUCTS.items()):
        cards += f"""<article id="{slug}">{duka_mark() if slug == 'duka' else pattern(i)}<div><span class="status">In development</span>
        <h3>{title}</h3><p>{desc}</p>{link('/products/'+slug,'About '+title)}</div></article>"""
    return f'<div class="neutral"><section class="products section wrap"><h2>Products in development</h2><div class="pair">{cards}</div></section></div>'


def band(tag, title, desc):
    return f'<div class="band"><div class="wrap"><div><small>{tag}</small><h1>{title}</h1></div><p>{desc}</p></div></div>'


def engagement():
    return feature("Discuss a project", "Whether you are asking for yourself or for a company, tell us what you need and when. We can discuss your requirements and assess your project for an individual quotation.", "/contact#business", "Explore enquiry options", "Enquiries")


def home_content(desc, variant):
    return f"""<section class="hero"><div class="wrap split">
 <div class="pitch"><small>Busara Labs · Kenya</small>
 <h1>Building technology.<br><em>Enabling possibilities.</em></h1>
 <p>{desc}</p><div class="actions"><a class="button" href="/infrastructure">Explore infrastructure <span aria-hidden="true">→</span></a>{link('/solutions','Explore solutions')}</div></div>
 {art(variant)}</div></section>
 {feature(copy.GEOGRAPHY[0],copy.DESCRIPTION[0],'/about','Learn about Busara Labs','Company')}
 <div class="neutral">{feature(copy.INFRA[0],copy.INFRA[1],'/infrastructure','Explore infrastructure','Infrastructure')}</div>
 {services()}{products()}
 {feature('How we make decisions','Reliability, security and privacy matter throughout the life of a system. We consider who can use it, who maintains it and how it works with other tools.','/doctrine','Read the Doctrine','Principles')}
 <div class="neutral">{feature('Research and participation','Explore our approach to voluntary studies and approved publications. There are currently no open studies.','/research','Explore research','Research')}</div>
 {engagement()}"""


def inside(p, title, desc):
    if p == 'doctrine':
        from doctrine import doctrine
        return doctrine()
    if p in copy.LEGAL:
        body = ''.join(f'<h2>{k}</h2><p>{v}</p>' for k,v in copy.LEGAL[p][2])
        if p == 'data-protection':
            target = mail.destination(*mail.CHANNELS[p])
            body = body.replace(mail.PRIVACY, f'<a href="{target}">{mail.PRIVACY}</a>')
        return f'<div class="wrap section document"><nav aria-label="Legal documents">{links(legal,p)}</nav><article><small>Review draft</small><h1>{title}</h1><p>{desc}</p>{body}</article></div>'
    if p == 'about':
        return (band('Company', title, desc) +
                feature('Our purpose',copy.DESCRIPTION[1],'/doctrine','Read the Doctrine') +
                '<div class="neutral">'+rows('Our direction',[('Vision',copy.VISION),('Mission',copy.MISSION),copy.GEOGRAPHY],'/infrastructure','Explore infrastructure')+'</div>'+
                rows('Our responsibilities',copy.PRINCIPLES,'/solutions','Explore solutions')+
                feature('Our areas of focus','Our work spans digital infrastructure, technology solutions and the development of our own products, Duka and Paamoja.','/products','Explore products'))
    if p == 'infrastructure':
        return (band('Infrastructure', title, desc) +
                feature('What keeps a business connected?', 'A domain helps people find a business. Computing environments run its applications, and storage keeps records available. A change to any one of these can affect the others.', '/solutions','Explore solutions') +
                '<div class="neutral">'+rows('Our areas of focus',[
                    ('Cloud and hosting', 'The right environment depends on workload, connectivity, access controls and where information needs to stay.'),
                    ('Computing and applications', 'Capacity needs can change with the number of users and the work each application performs. Planning for growth starts with understanding demand.'),
                    ('Internet presence and resilience','Domain ownership, DNS configuration and recovery arrangements all affect whether customers can reach a business.'),
                    ('Continuity and portability','Reliable operations depend on recovery plans, interoperable systems and the ability to move records between environments.')],'/research','Explore research participation')+'</div>'+
                feature('Developing our capabilities',copy.INFRA[2]+' '+copy.AVAILABILITY,'/contact#infrastructure','Infrastructure enquiries'))
    if p == 'solutions':
        return band('Technology',title,desc)+services()+engagement()
    if p.startswith('solutions/'):
        _,status,_,context,customer,scope,limit = copy.SERVICES[p.split('/')[1]]
        availability = f'<section class="section wrap editorial"><div><small>Service availability</small><h2>{status}</h2></div><div><p>{context}</p>{enquiry_actions(p.split("/")[1], planned=status == "Planned")}</div></section>'
        return (band('Solutions',title,desc)+rows('Who this is for', [
            ('Business requirements',customer),('Scope',scope),('Limitations',limit)],'/solutions','All solutions')+
            '<div class="neutral">'+availability+'</div>')
    if p == 'products':
        return band('Product development',title,desc)+products()
    if p.startswith('products/'):
        return profile(p, title, desc)
    if p == 'research':
        return band('Research',title,desc)+rows('Taking part',[
            ('Active studies','There are currently no studies open for participation.'),
            ('Voluntary participation','Each open study will explain its purpose, the questions involved and how responses are handled before you choose whether to take part.'),
            ('Our approach','We start by listening to people who encounter a problem. We then examine whether their experience is shared and where the evidence is limited.')],'/research/publications','Research publications')
    if p == 'research/publications':
        return band('Research',title,desc)+feature('Publication archive','There are no approved publications to display yet.','/research','Back to research')
    if p == 'careers':
        return band('Careers',title,desc)+rows('Areas of work',[
            ('Infrastructure engineering','Consider how applications run, recover from interruptions and adapt to changing demand.'),
            ('Software engineering','Design and test systems that people can understand and maintain.'),
            ('Product development','Translate day-to-day business tasks into useful tools.'),
            ('Research','Listen to participants, examine evidence and explain its limits.'),
            ('Business operations','Connect customer requirements with planning and delivery.')],'/doctrine','Our working philosophy')+feature('Recruitment','We are not accepting applications. Please do not send a CV or personal details.','/about','About Busara Labs')
    if p == 'contact':
        channels = ''.join(f'<div id="{k}"><h2>{t}</h2><p>{v}</p>{channel_link(k)}</div>' for k,(t,v) in copy.CHANNELS.items())
        return band('Enquiries',title,desc)+f'<div class="section wrap routes">{channels}<div><h2>Before sharing information</h2><p>Keep passwords, identity documents and financial details private.</p>{link("/privacy","Privacy notice")}</div></div>'
    if p == '404':
        return band('404',title,desc)+'<div class="wrap section">'+link('/','Return home')+'</div>'
    raise ValueError('No approved template')


def footer(p):
    return f"""<div class="wrap section columns"><div><a href="/" class="brand"><img src="/busara-labs-mark-light.svg" width="48" height="48" alt="">Busara Labs</a><p>{copy.LEGAL_NAME}</p></div>
 <nav aria-label="Company"><strong>Company</strong>{links(['about','doctrine','careers','contact'],p)}</nav>
 <nav aria-label="Services and products"><strong>Our work</strong>{links(['infrastructure','solutions','products','research'],p)}<a href="/products/duka">Duka</a><a href="/products/paamoja">Paamoja</a></nav>
 <nav aria-label="Legal">{'<strong>Legal</strong>'}{links(legal,p)}</nav></div>"""


def render(p, variant="B2", sections=None):
    title, desc = pages[p]
    content = home_content(desc, variant) if not p else inside(p,title,desc)
    content += updates.section(p, sections or {})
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


def build(out, variant="B2"):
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
    paths = list(pages)
    sections = updates.read_updates()
    for p in paths:
        (out / p).parent.mkdir(exist_ok=True,parents=True)
        (out / ((p or "index") + ".html")).write_text(render(p, variant=variant, sections=sections))
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (out / "sitemap.xml").write_text(
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(
            f"<url><loc>{base}/{p}</loc></url>"
            for p in paths
            if p != "404"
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
