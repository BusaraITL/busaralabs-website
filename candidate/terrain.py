"""Draw the hero from two families of projected contour lines."""

from math import sin, cos, exp
from pathlib import Path


def point(u, v):
    x = 56 + 590 * u + 148 * v
    y = (
        294
        + 197 * v
        - 98 * u
        - 170
        * exp(-(((u - 0.51 - 0.16 * sin(4 * v)) / 0.245) ** 2))
        * (0.72 + 0.28 * cos(v * 7))
        + 72 * sin(7 * u + 4 * v)
    )
    return f"{x:.1f},{y:.1f}"


svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 580"><defs><pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".9" fill="#71899b"/></pattern><radialGradient id="fade"><stop offset="45%" stop-color="white"/><stop offset="100%" stop-color="black"/></radialGradient><mask id="m"><ellipse cx="400" cy="290" rx="395" ry="290" fill="url(#fade)"/></mask></defs><path fill="url(#g)" mask="url(#m)" d="M0 0H740V580H0Z"/><g fill="none" stroke-width=".85">'
]
for axis, n in enumerate([78, 54]):
    for i in range(n + 1):
        pts = " ".join(
            point(j / 90, i / n) if not axis else point(i / n, j / 90)
            for j in range(91)
        )
        color = "#ffda82" if not axis else "#c59a46"
        svg.append(
            f'<polyline stroke="{color}" opacity="{.83 if not axis else .47}" points="{pts}"/>'
        )
svg.append("</g></svg>")
Path(__file__).with_name("terrain.svg").write_text("".join(svg))
