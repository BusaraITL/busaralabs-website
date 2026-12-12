"""Static first frame of The Busara Core, regenerated from the repository mark."""

from pathlib import Path
from hashlib import sha256
from math import sin, cos, pi
from xml.etree import ElementTree as ET

mark = Path(__file__).resolve().parents[1] / "assets/images/logo/busara-labs-mark.svg"


def rings(variant):
    groups = []
    for depth in range(3):
        lines = []
        for k in range(depth * 7, depth * 7 + 7):
            points = []
            for i in range(120):
                t = i * pi / 60
                b = 154 + k * 9.4
                p = k * 0.48
                a = 2 + k * 1.03
                r = b + a * (
                    sin(3 * t + p)
                    + 0.55 * sin(5 * t - 1.7 * p)
                    + 0.3 * sin(9 * t + 0.6 * p)
                )
                if variant == "C":
                    # Quiet octagonal sections, grouped like architectural elevations.
                    theta = (t + pi / 8) % (pi / 4) - pi / 8
                    r = (b + 3 * (k // 4)) * cos(pi / 8) / cos(theta)
                x, y = 370 + r * 1.23 * cos(t), 290 + r * 0.92 * sin(t)
                points.append(f"{x:.1f},{y:.1f}")
            key = k % 7 == 0
            color = "#c9a84c" if key else "#729ab5"
            lines.append(
                f'<path d="M{" ".join(points)}Z" stroke="{color}" stroke-width="{1.2 if key else .85}" opacity="{(.82 if key else .59)-depth*.1:.2f}"/>'
            )
            if key:
                for idx in [9 + depth * 37, 76 - depth * 19]:
                    x, y = points[idx].split(",")
                    lines.append(f'<circle cx="{x}" cy="{y}" r="3.6" fill="#ddbf76"/>')
        if variant == "C":
            for i in range(8):
                t = (i + 0.5) * pi / 4
                lines.append(
                    f'<path d="M{370+150*cos(t)*1.23:.1f},{290+150*sin(t)*.92:.1f} L{370+365*cos(t)*1.23:.1f},{290+365*sin(t)*.92:.1f}" stroke="#7da4be" opacity=".16"/>'
                )
        groups.append(f'<g class="field" fill="none">{"".join(lines)}</g>')
    return "".join(groups)


def art(variant):
    if variant not in ("A", "B", "C"):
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
    yaw, pitch = (0, 0) if variant == "A" else (-0.28, 0.14)
    mat = f"matrix({cos(yaw):.7f} {sin(yaw)*sin(pitch):.7f} 0 {cos(pitch):.7f} 0 0)"
    dx, dy = -28 * sin(yaw) / cos(yaw), 28 * sin(pitch) / cos(pitch) / cos(yaw)
    vertices = [tuple(map(int, q.split(","))) for q in pts.split()]
    sides = ""
    if variant != "A":
        for i, fill in [(1, "url(#edge)"), (2, "#071829")]:
            (x, y), (u, v) = vertices[i : i + 2]
            sides += f'<polygon class="side" points="{x},{y} {u},{v} {u+dx:.5f},{v+dy:.5f} {x+dx:.5f},{y+dy:.5f}" fill="{fill}" stroke="#ac8946" stroke-width=".55"/>'
    return f"""<div class="core" data-variant="{variant}">
<svg aria-hidden="true" focusable="false" viewBox="0 0 740 580" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="edge" x2="1" y2=".6"><stop stop-color="#37617c"/><stop offset="1" stop-color="#0b253f"/></linearGradient>
<linearGradient id="light" x2=".8" y2="1"><stop stop-color="#426680" stop-opacity=".52"/><stop offset=".7" stop-color="#001a33" stop-opacity="0"/></linearGradient>
<linearGradient id="trim" x2=".6" y2="1"><stop stop-color="#ffe5a3"/><stop offset=".45" stop-color="#ac873b"/><stop offset="1" stop-color="#e6c477"/></linearGradient>
<radialGradient id="falloff"><stop offset=".58" stop-color="white"/><stop offset="1" stop-color="black"/></radialGradient>
<mask id="veil"><ellipse cx="370" cy="290" rx="401" ry="314" fill="url(#falloff)"/></mask>
</defs>
<g mask="url(#veil)">{rings(variant)}</g>
<g transform="translate(370 290) scale(1.89)"><g id="solid" transform="{mat}"><g transform="translate(-100 -100)">
{sides}<polygon id="face" points="{pts}" fill="{polygon.get('fill')}" stroke="url(#trim)" stroke-width="1.2"/>
<polygon points="{pts}" fill="url(#light)" opacity="{0 if variant=='A' else 1}"/>
<text x="{letter.get('x')}" y="{letter.get('y')}" font-family="Display, Georgia, serif" font-size="{letter.get('font-size')}" fill="{letter.get('fill')}" text-anchor="middle" dominant-baseline="central">B</text>
</g></g></g></svg>
<button id="motion" type="button" hidden aria-label="Artwork motion" aria-pressed="false">Motion off</button></div>"""
