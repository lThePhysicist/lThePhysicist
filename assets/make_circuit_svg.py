"""Generate an animated PCB-style header SVG for the GitHub profile README.
Pure SVG + CSS animations (GitHub renders them inside <img>)."""
import random, sys
random.seed(7)

W, H = 1000, 330
MASK, MASK2 = "#0d2318", "#123222"
COPPER, COPPER_D = "#b87333", "#6e4520"
PULSE = "#ffcf6b"
SILK = "#e9e4d4"
ASM_C = "#3f6b4f"

asm = """ldi r16, 0xFF
out DDRB, r16
sbi PORTB, PB0
cbi PORTB, PB0
in r17, PINB
andi r17, 0x1E
breq sleep_mode
rcall send_nec
ldi ZL, lo8(table)
lpm r0, Z+
sei
sleep
reti
MOV R0, #0x20
LDR R1, =0x40004000
STR R0, [R1, #0x0C]
LSLS R2, R3, #4
ADDS R2, R2, R0
CMP R2, #255
BNE loop
PUSH {R4-R7, LR}
BL fir_q15
POP {R4-R7, PC}
mov.w #WDTPW+WDTHOLD, &WDTCTL
bis.b #BIT0, &P1DIR
xor.b #BIT0, &P1OUT
mov.w &ADC10MEM, R12
sub.w #512, R12
call #mac_sq
nop
bis.w #GIE, SR
SMLAD R0, R1, R2, R0
QADD16 R3, R3, R4
VMUL.F32 S0, S1, S2
DSB
WFI""".splitlines()

out = []
o = out.append
o(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Mert Konyar - Embedded, FPGA and Radar DSP">')
o("""<style>
.asm{font:11px 'Courier New',monospace;fill:%s}
.col{animation:scroll 26s linear infinite}
.col2{animation:scroll 34s linear infinite}
@keyframes scroll{from{transform:translateY(0)}to{transform:translateY(-50%%)}}
.tr{fill:none;stroke:%s;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
.pu{fill:none;stroke:%s;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:26 1400;filter:url(#glow)}
@keyframes flow{from{stroke-dashoffset:1426}to{stroke-dashoffset:0}}
.pad{fill:%s;stroke:%s;stroke-width:1.5}
.via{fill:%s}
.silk{font-family:'Courier New',monospace;fill:%s}
.led{animation:blink 1.6s steps(1) infinite}
@keyframes blink{50%%{opacity:.15}}
.cur{animation:blink 1s steps(1) infinite}
</style>""" % (ASM_C, COPPER, PULSE, COPPER, COPPER_D, MASK, SILK))
o(f'<defs><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
  f'<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.9" fill="{MASK2}"/></pattern>'
  f'<clipPath id="board"><rect x="0" y="0" width="{W}" height="{H}" rx="14"/></clipPath></defs>')
o(f'<g clip-path="url(#board)"><rect width="{W}" height="{H}" fill="{MASK}"/><rect width="{W}" height="{H}" fill="url(#dots)"/>')

# scrolling assembly columns (duplicated text so the loop is seamless)
for i, x in enumerate(range(18, W, 165)):
    lines = asm[:]
    random.shuffle(lines)
    lines = lines * 2
    cls = "col" if i % 2 == 0 else "col2"
    o(f'<g class="{cls}" opacity="0.42"><text x="{x}" y="0" font-family="Courier New,monospace" font-size="11" fill="{ASM_C}">')
    for k, ln in enumerate(lines):
        o(f'<tspan x="{x}" dy="16">{ln}</tspan>')
    o('</text></g>')
# dim band behind the name for legibility
o(f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{MASK}" stop-opacity="0.9"/><stop offset="0.55" stop-color="{MASK}" stop-opacity="0.75"/><stop offset="0.75" stop-color="{MASK}" stop-opacity="0.2"/></linearGradient>')
o(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#fade)"/>')

# chip (QFP) on the right
cx, cy, cs = 790, 165, 104
pins = 8
pitch = cs / (pins + 1)
pin_pts = []
for side in range(4):
    for k in range(pins):
        t = -cs / 2 + pitch * (k + 1)
        if side == 0: px, py, dx, dy = cx + t, cy - cs / 2, 0, -1
        if side == 1: px, py, dx, dy = cx + cs / 2, cy + t, 1, 0
        if side == 2: px, py, dx, dy = cx - t, cy + cs / 2, 0, 1
        if side == 3: px, py, dx, dy = cx - cs / 2, cy - t, -1, 0
        pin_pts.append((px + dx * 14, py + dy * 14, dx, dy))
        o(f'<rect x="{px - (3 if dx == 0 else 0) - (14 if dx < 0 else 0)}" y="{py - (3 if dy == 0 else 0) - (14 if dy < 0 else 0)}" '
          f'width="{6 if dx == 0 else 14}" height="{6 if dy == 0 else 14}" fill="#cfcfcf"/>')

# traces: from a pin, go out, then bend 45° and run to a via/edge
paths = []
for i, (px, py, dx, dy) in enumerate(pin_pts):
    if i % 2: continue
    L1 = random.choice([18, 30, 44])
    x1, y1 = px + dx * L1, py + dy * L1
    if dx == 0:
        s = random.choice([-1, 1]); d = random.choice([20, 36, 52])
        x2, y2 = x1 + s * d, y1 + dy * d
        x3, y3 = x2, (8 if dy < 0 else H - 8) if random.random() < .5 else y2 + dy * random.choice([20, 40])
        x3 = x2
    else:
        s = random.choice([-1, 1]); d = random.choice([20, 36, 52])
        x2, y2 = x1 + dx * d, y1 + s * d
        x3 = x2 + dx * random.choice([40, 70, 120]); y3 = y2
    x3 = min(max(x3, 560), W - 10); y3 = min(max(y3, 10), H - 10)
    paths.append(((px, py), (x1, y1), (x2, y2), (x3, y3)))

# long bus traces from the chip to the left side, under the text
for k, yy in enumerate([54, 276]):
    px, py, _, _ = pin_pts[3 * pins + (1 if k == 0 else 6)]
    paths.append(((px, py), (px - 40, py), (px - 40 - abs(py - yy), yy), (40, yy)))

for p in paths:
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in p)
    o(f'<path d="{d}" fill="none" stroke="{COPPER}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
for n, p in enumerate(paths):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in p)
    dur = random.uniform(2.2, 4.8); delay = random.uniform(0, 4)
    rev = n % 3 == 0
    o(f'<path d="{d}" fill="none" stroke="{PULSE}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="26 1400" stroke-dashoffset="1426" filter="url(#glow)" style="animation:flow {dur:.2f}s linear {delay:.2f}s infinite{" reverse" if rev else ""}"/>')
    x, y = p[-1]
    o(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{COPPER}" stroke="{COPPER_D}" stroke-width="1.5"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{MASK}"/>')

# chip body + silkscreen
o(f'<rect x="{cx - cs / 2}" y="{cy - cs / 2}" width="{cs}" height="{cs}" rx="5" fill="#1a1a1a" stroke="#2c2c2c" stroke-width="2"/>')
o(f'<circle cx="{cx - cs / 2 + 13}" cy="{cy - cs / 2 + 13}" r="4" fill="#2e2e2e"/>')
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="{cx}" y="{cy - 4}" text-anchor="middle" font-size="15" font-weight="bold" fill="#bdbdbd" style="fill:#bdbdbd">MK-2026</text>')
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="{cx}" y="{cy + 15}" text-anchor="middle" font-size="10" style="fill:#8a8a8a">ARM·AVR·FPGA</text>')
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="{cx - cs / 2 - 4}" y="{cy - cs / 2 - 24}" font-size="12">U1</text>')

# small SMD parts + an LED
def smd(x, y, label, rot=False):
    w, h = (10, 22) if rot else (22, 10)
    o(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#7a6a55"/>')
    if rot:
        o(f'<rect x="{x}" y="{y}" width="{w}" height="5" fill="#d8d8d8"/><rect x="{x}" y="{y + h - 5}" width="{w}" height="5" fill="#d8d8d8"/>')
    else:
        o(f'<rect x="{x}" y="{y}" width="5" height="{h}" fill="#d8d8d8"/><rect x="{x + w - 5}" y="{y}" width="5" height="{h}" fill="#d8d8d8"/>')
    o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="{x}" y="{y - 4}" font-size="10">{label}</text>')
smd(600, 108, "C1"); smd(610, 228, "R7"); smd(930, 92, "C9", True); smd(944, 226, "R2", True)
o(f'<rect x="652" y="292" width="16" height="10" fill="#d8d8d8"/><rect class="led" x="655" y="293" width="10" height="8" fill="{PULSE}" filter="url(#glow)"/>')
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="676" y="301" font-size="10">D1 PWR</text>')

# name + tagline (silkscreen style)
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="44" y="118" font-size="44" font-weight="bold" letter-spacing="3">MERT KONYAR</text>')
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="46" y="152" font-size="16" style="fill:{PULSE}">Electronics &amp; Communication Engineering · Kocaeli Univ.</text>')
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="46" y="186" font-size="14" opacity="0.85">Embedded C · Zephyr/nRF · FPGA (SystemVerilog)</text>')
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="46" y="208" font-size="14" opacity="0.85">FMCW Radar DSP · BLE · PCB design</text>')
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="46" y="238" font-size="13" opacity="0.6">&gt; make flash TARGET=github<tspan class="cur">_</tspan></text>')
# board outline + mounting holes
o(f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="12" fill="none" stroke="{SILK}" stroke-opacity="0.35" stroke-width="1.5"/>')
for hx, hy in [(22, 22), (W - 22, 22), (22, H - 22), (W - 22, H - 22)]:
    o(f'<circle cx="{hx}" cy="{hy}" r="8" fill="#0a0a0a" stroke="{COPPER}" stroke-width="3"/>')
o(f'<text font-family="Courier New,monospace" fill="{SILK}" x="{W - 30}" y="{H - 14}" text-anchor="end" font-size="10" opacity="0.6">REV 2026 · github.com/lThePhysicist</text>')
o('</g></svg>')
open(sys.argv[1], "w").write("\n".join(out))
