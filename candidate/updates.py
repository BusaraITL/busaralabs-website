"""Only signed, plain-text updates for designated editorial sections."""
from pathlib import Path
from html import escape
import json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

# Pin the offline editorial verification key by reviewed change before activation.
PUBLIC_KEY = None
HEADINGS = {"about":"Company update", "careers":"Working at Busara Labs",
            "infrastructure":"Infrastructure update", "solutions":"Solutions update",
            "products":"Product update", "research":"Research update"}


def read_updates(path=Path(__file__).with_name("updates.json")):
    if not path.exists():
        return {}
    envelope = json.loads(path.read_text())
    if not PUBLIC_KEY or set(envelope) != {"signature","sections"}:
        raise ValueError("Unconfigured editorial key or unexpected envelope")
    sections = envelope["sections"]
    data = json.dumps(sections, sort_keys=True, separators=(",", ":")).encode()
    Ed25519PublicKey.from_public_bytes(PUBLIC_KEY).verify(
        bytes.fromhex(envelope["signature"]), b"busara/editorial/v1\0"+data)
    if not isinstance(sections, dict) or set(sections) - HEADINGS.keys():
        raise ValueError("Invalid editorial section")
    for value in sections.values():
        if not isinstance(value,str) or not value.strip() or len(value)>1600:
            raise ValueError("Invalid editorial copy")
    return sections


def section(route, sections):
    if route not in sections:
        return ""
    return (f'<section class="section wrap editorial"><h2>{HEADINGS[route]}</h2>'
            f'<p>{escape(sections[route])}</p></section>')
