"""Generate assets/header.svg: a dark PCB banner with current pulses running along the traces.

Uses SMIL (<animate>/<animateMotion>) instead of CSS keyframes, because GitHub shows README
images through an <img> proxy and SMIL is the most reliable way to animate there.
"""
import random

W, H = 1200, 300
ACC, AMB, BG = "#00aaff", "#f0a830", "#0b0e11"
random.seed(7)


def trace(y0, x0=0):
    # Manhattan-ish trace with 45-degree jogs, like a routed board
    pts, x, y = [(x0, y0)], x0, y0
    while x < W:
        run = random.randint(80, 220)
        x = min(W, x + run)
        pts.append((x, y))
        if x < W and random.random() < .7:
            dy = random.choice([-1, 1]) * random.choice([20, 30, 40])
            if 30 < y + dy < H - 30:
                x += abs(dy); y += dy
                pts.append((min(x, W), y))
    return "M" + " L".join(f"{a},{b}" for a, b in pts), pts


out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       '<defs><pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse">'
       '<path d="M24 0H0V24" fill="none" stroke="#141b22" stroke-width="1"/></pattern>'
       f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{BG}" stop-opacity=".0"/>'
       f'<stop offset=".5" stop-color="{BG}" stop-opacity=".85"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient></defs>',
       f'<rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#g)"/>']

for i, y in enumerate(range(28, H, 26)):
    d, pts = trace(y + random.randint(-4, 4))
    out.append(f'<path id="t{i}" d="{d}" fill="none" stroke="#1d2a35" stroke-width="2"/>')
    for (a, b) in pts[1:-1:2]:
        out.append(f'<circle cx="{a}" cy="{b}" r="3.2" fill="{BG}" stroke="#2a3a48" stroke-width="1.5"/>')
    col = AMB if i % 5 == 2 else ACC
    dur = random.uniform(3.5, 7.5)
    for k in range(2):
        out.append(f'<circle r="2.6" fill="{col}" opacity="0"><animateMotion dur="{dur:.1f}s" begin="{k * dur / 2 + random.random():.1f}s" '
                   f'repeatCount="indefinite"><mpath href="#t{i}"/></animateMotion>'
                   f'<animate attributeName="opacity" values="0;1;1;0" dur="{dur:.1f}s" begin="{k * dur / 2:.1f}s" repeatCount="indefinite"/></circle>')

# centre plate with the name
out.append(f'<rect x="0" y="80" width="{W}" height="140" fill="url(#fade)"/>')
out.append(f'<rect x="340" y="96" width="520" height="108" fill="{BG}" stroke="#2a3a48"/>')
out.append(f'<path d="M340 110V96H354M860 190V204H846" fill="none" stroke="{ACC}" stroke-width="1.5"/>')
out.append('<text x="600" y="150" text-anchor="middle" font-family="Bahnschrift, Arial Narrow, Arial, sans-serif" '
           'font-size="42" font-weight="600" letter-spacing="10" fill="#d8e0e6">MERT KONYAR</text>')
out.append('<text x="600" y="180" text-anchor="middle" font-family="Consolas, Courier New, monospace" font-size="13" '
           'letter-spacing="4" fill="#7f8c96">EMBEDDED · FPGA · RADAR DSP</text>')
out.append(f'<circle cx="360" cy="186" r="3.5" fill="{ACC}"><animate attributeName="opacity" values="1;.15;1" dur="2.4s" repeatCount="indefinite"/></circle>')
out.append('</svg>')
open("assets/header.svg", "w").write("\n".join(out))
