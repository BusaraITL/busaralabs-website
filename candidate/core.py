"""Static first frame of The Busara Core, regenerated from the repository mark."""

from pathlib import Path
from hashlib import sha256
from math import sin, cos, pi
from xml.etree import ElementTree as ET

mark = Path(__file__).resolve().parents[1] / "assets/images/logo/busara-labs-mark.svg"


concepts = [
    ("Problem", "Identify the underlying problem."),
    ("Understanding", "Investigate before making assumptions."),
    ("Institution", "Establish rules, responsibilities and safeguards."),
    ("Technology", "Build technology around the established understanding."),
]


def field(variant):
    groups, anchors = [], []
    for j in range(4):
        lines = []
        for k in range(5):
            n = j * 5 + k
            points = []
            for i in range(120):
                t = i * pi / 60
                b = 151 + n * 8.45
                p = n * 0.37
                a = (6 + n * 0.9) * (1.18 if variant == "B2" else 1)
                r = b + a * (
                    sin(3 * t + p)
                    + 0.55 * sin(5 * t - 1.7 * p)
                    + 0.3 * sin(9 * t + p * 0.6)
                )
                x, y = 370 + r * 1.18 * cos(t), 290 + r * 0.89 * sin(t)
                points.append(f"{x:.1f},{y:.1f}")
            if k == 1:
                anchors.append(points[[55, 99, 15, 76][j]])
            key = k == 1
            weight = (
                (1.65 if variant == "B1" else 2.15)
                if key
                else (0.95 if k % 2 else 0.75)
            )
            color = "#dfba68" if key else ("#92a3a7" if k % 2 else "#c3ac79")
            opacity = (0.91 if key else 0.49) - j * 0.062
            lines.append(
                f'<path d="M{" ".join(points)}Z" stroke="{color}" stroke-width="{weight}" opacity="{opacity:.2f}"/>'
            )
        groups.append(
            f'<g class="field" id="layer-{j}" data-anchor="{anchors[j]}" fill="none">{"".join(lines)}</g>'
        )
    return "".join(groups), anchors


def node_css(variant):
    css = []
    for i, point in enumerate(field(variant)[1]):
        x, y = map(float, point.split(","))
        css.append(f".node.n{i}{{left:{x/7.4:.4f}%;top:{y/5.8:.4f}%}}")
    return "\n".join(css)


def art(variant):
    if variant not in ("B1", "B2"):
        raise ValueError("Unknown concept")
    data = mark.read_bytes()
    if (
        sha256(data).hexdigest()
        != "8ccdea6917f4d542aaedb12c4457e58b216ec4a1b7ff45d56a54f30563d51b02"
    ):
        raise ValueError("Review logo change")
    polygon, letter = ET.fromstring(data)
    pts = polygon.get("points")
    # Project the actual four vertices along a shallow depth axis.
    yaw, pitch, depth = (-0.27, 0.145, 37) if variant == "B1" else (-0.395, 0.205, 53)
    groups, _ = field(variant)
    nodes = "".join(
        f'<button type="button" class="node n{i}" aria-label="{title}" aria-expanded="false" aria-controls="info{i}" aria-describedby="desc{i}" hidden><span aria-hidden="true"></span><b class="local-title" aria-hidden="true">{title}</b></button>'
        for i, (title, desc) in enumerate(concepts)
    )
    notes = "".join(
        f'<div data-info id="info{i}"><strong>{title}</strong> <span id="desc{i}">{desc}</span></div>'
        for i, (title, desc) in enumerate(concepts)
    )
    mat = f"matrix({cos(yaw):.7f} {sin(yaw)*sin(pitch):.7f} 0 {cos(pitch):.7f} 0 0)"
    dx, dy = -depth * sin(yaw) / cos(yaw), depth * sin(pitch) / cos(pitch) / cos(yaw)
    vertices = [tuple(map(int, q.split(","))) for q in pts.split()]
    sides = ""
    if depth:
        for i, fill in [(1, "url(#edge)"), (2, "#071829")]:
            (x, y), (u, v) = vertices[i : i + 2]
            sides += f'<polygon class="side" points="{x},{y} {u},{v} {u+dx:.5f},{v+dy:.5f} {x+dx:.5f},{y+dy:.5f}" fill="{fill}" stroke="#ac8946" stroke-width=".78"/>'
    return f"""<div class="core" role="group" aria-label="The four layers of the Busara Doctrine" data-variant="{variant}" data-pose="{yaw},{pitch},{depth}">
<div class="scene">
<svg aria-hidden="true" focusable="false" viewBox="0 0 740 580" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="edge" x2="1" y2=".6"><stop stop-color="#416881"/><stop offset="1" stop-color="#051626"/></linearGradient>
<linearGradient id="light" x2=".8" y2="1"><stop stop-color="#527d9a" stop-opacity=".52"/><stop offset=".7" stop-color="#001a33" stop-opacity="0"/></linearGradient>
<linearGradient id="trim" x2=".6" y2="1"><stop stop-color="#ffe5a3"/><stop offset=".45" stop-color="#ac873b"/><stop offset="1" stop-color="#e6c477"/></linearGradient>
<radialGradient id="falloff"><stop offset=".58" stop-color="white"/><stop offset="1" stop-color="black"/></radialGradient>
<mask id="veil"><ellipse cx="370" cy="290" rx="371" ry="291" fill="url(#falloff)"/></mask>
</defs>
<g mask="url(#veil)">{groups}</g>
<g transform="translate(370 290) scale(1.78)"><g id="solid" transform="{mat}"><g transform="translate(-100 -100)">
{sides}<polygon id="face" points="{pts}" fill="{polygon.get('fill')}" stroke="url(#trim)" stroke-width="1.2"/>
<polygon points="{pts}" fill="url(#light)" opacity=".82"/>
<text x="{letter.get('x')}" y="{letter.get('y')}" font-family="Display, Georgia, serif" font-size="{letter.get('font-size')}" fill="{letter.get('fill')}" text-anchor="middle" dominant-baseline="central">B</text>
</g></g></g></svg>{nodes}</div>
<div class="legend"><div class="reveal" aria-live="polite" aria-atomic="true"><div id="hint" hidden>Explore the four layers of our Doctrine</div>{notes}</div>
<div class="tools"><a href="/doctrine">Read the Doctrine <span aria-hidden="true">→</span></a>
<button id="motion" type="button" hidden aria-label="Artwork motion" aria-pressed="false">Motion off</button></div></div></div>"""
