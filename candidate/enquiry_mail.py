"""Static destinations. No visitor input, message body or tracking parameters."""
from urllib.parse import quote
from content import SERVICES

GENERAL = "hello@busaralabs.com"
COMMERCIAL = "sales@busaralabs.com"
PRIVACY = "compliance@busaralabs.com"
CHANNELS = {
    "general": (GENERAL, "General enquiry"),
    "infrastructure": (COMMERCIAL, "Infrastructure enquiry"),
    "product": (GENERAL, "Product enquiry"),
    "partnership": (GENERAL, "Partnership enquiry"),
    "supplier": (GENERAL, "Supplier enquiry"),
    "data-protection": (PRIVACY, "Data protection enquiry"),
}


def destination(address, subject):
    if address not in (GENERAL, COMMERCIAL, PRIVACY) or not subject.isprintable():
        raise ValueError("Invalid email route")
    return f"mailto:{address}?subject={quote(subject, safe='')}"


def commercial_links(service=None):
    topic = SERVICES[service][0] if service else "Business services"
    return tuple(destination(COMMERCIAL, f"{action} - {topic}")
                 for action in ("Quotation request", "Requirements discussion"))


def allowed(route):
    if route == "data-protection":
        return {destination(*CHANNELS[route])}
    if route == "contact":
        return {destination(*pair) for pair in CHANNELS.values()} | set(commercial_links())
    if route.startswith("solutions/"):
        return set(commercial_links(route.split("/")[1]))
    return set()
