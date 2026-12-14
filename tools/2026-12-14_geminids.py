"""Stix Short renderer: 'Geminid shooting stars come from an asteroid (3200 Phaethon)'.
Playbook look: flat 2D stickman host Stix (orange scarf) inside layered pseudo-3D worlds.
usage: python3 2026-12-14_geminids.py out.mp4 [still times...]"""
import cairocffi as cairo, math, subprocess, sys, random, os

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "out.mp4"
STILL = sys.argv[2:]

INK = (0.06, 0.06, 0.1)
WHITE = (1, 1, 1)
YEL = (1.0, 0.851, 0.122)      # #FFD91F
PINK = (1.0, 0.18, 0.549)      # #FF2E8C
NAVY = (0.067, 0.075, 0.216)   # #111337
ORANGE = (1.0, 0.45, 0.08)
FONT = "Montserrat"

def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def ease_io(x):
    x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def pop(x):
    x = max(0, min(1, x)); c = 2.2
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def rr(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def font(ctx, size):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)

def wrap(ctx, text, size, maxw):
    font(ctx, size); lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if ctx.text_extents(t)[4] > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur); return lines

def caption(ctx, text, t, y=210, size=72, hl=None):
    k = pop(t / 0.35)
    if k <= 0: return
    lines = wrap(ctx, text, size, W - 210); lh = size * 1.18; boxh = lh * len(lines) + 70
    ctx.save()
    ctx.translate(W / 2, y + boxh / 2); ctx.scale(k, k); ctx.translate(-W / 2, -(y + boxh / 2))
    rr(ctx, 66, y + 12, W - 120, boxh, 40); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()  # drop shadow
    rr(ctx, 60, y, W - 120, boxh, 40)
    ctx.set_source_rgb(*NAVY); ctx.fill_preserve(); ctx.set_source_rgb(*YEL); ctx.set_line_width(8); ctx.stroke()
    font(ctx, size)
    for i, line in enumerate(lines):
        x = (W - ctx.text_extents(line)[4]) / 2; by = y + 35 + lh * (i + 1) - size * 0.28
        for wd in line.split():
            ctx.set_source_rgb(*(PINK if hl and hl.lower() in wd.lower() else WHITE))
            ctx.move_to(x, by); ctx.show_text(wd); x += ctx.text_extents(wd + " ")[4]
    ctx.restore()

def label(ctx, text, x, y, size=40, col=WHITE, alpha=1.0):
    font(ctx, size); tw = ctx.text_extents(text)[4]
    ctx.set_source_rgba(0, 0, 0, 0.5 * alpha); ctx.move_to(x - tw / 2 + 3, y + 3); ctx.show_text(text)
    ctx.set_source_rgba(*col, alpha); ctx.move_to(x - tw / 2, y); ctx.show_text(text)

def handle(ctx):
    label(ctx, "@60SecondFacts", W / 2, H - 150, 42, WHITE, 0.75)

# ---------------- Stix ----------------
def limb(ctx, x, y, a1, a2, l1, l2):
    x1, y1 = x + l1 * math.sin(a1), y + l1 * math.cos(a1)
    x2, y2 = x1 + l2 * math.sin(a1 + a2), y1 + l2 * math.cos(a1 + a2)
    ctx.move_to(x, y); ctx.line_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
    return x2, y2

def stix(ctx, x, feet, t, s=1.0, la=(0.3, 0.2), ra=(-0.3, -0.2), ll=(0.15, 0), rl=(-0.15, 0),
         face="smile", lean=0.0, look=0, wind=1.0, glow=True):
    """Stix: flat 2D ink stickman with an orange scarf. A pale sticker outline keeps him readable on dark worlds."""
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    hip = (x, feet - 270 * s)
    neck = (x + math.sin(lean) * 250 * s, hip[1] - 250 * s * math.cos(lean))
    sh = (neck[0], neck[1] + 25 * s)
    hx, hy, r = neck[0] + math.sin(lean) * 75 * s, neck[1] - 75 * s, 72 * s
    hands = None
    for pass_ in (0, 1) if glow else (1,):
        if pass_ == 0:
            ctx.set_source_rgba(0.92, 0.95, 1.0, 0.85); lw = 30 * s
        else:
            ctx.set_source_rgb(*INK); lw = 16 * s
        ctx.set_line_width(lw)
        limb(ctx, *hip, *ll, 140 * s, 135 * s); limb(ctx, *hip, *rl, 140 * s, 135 * s)
        ctx.move_to(*hip); ctx.line_to(*neck); ctx.stroke()
        hands = (limb(ctx, *sh, *la, 120 * s, 110 * s), limb(ctx, *sh, *ra, 120 * s, 110 * s))
        if pass_ == 0:
            ctx.arc(hx, hy, r + 7 * s, 0, 2 * math.pi); ctx.fill()
    # head
    ctx.arc(hx, hy, r, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(14 * s); ctx.stroke()
    # scarf: band + two flapping tails
    ny = neck[1] - 4 * s
    ctx.set_source_rgb(*ORANGE); ctx.set_line_width(22 * s)
    ctx.move_to(neck[0] - 34 * s, ny); ctx.line_to(neck[0] + 34 * s, ny + 6 * s); ctx.stroke()
    for k, ph in ((0, 0), (1, 1.7)):
        fl = math.sin(t * 9 + ph) * 18 * s * wind
        ctx.set_line_width((16 - 3 * k) * s)
        ctx.move_to(neck[0] - 22 * s, ny + 6 * s)
        ctx.curve_to(neck[0] - 55 * s, ny + 25 * s + fl * 0.4, neck[0] - 80 * s, ny + 20 * s + fl,
                     neck[0] - (105 - 12 * k) * s, ny + (40 + 22 * k) * s + fl)
        ctx.stroke()
    # face
    ex = look * 14 * s
    ctx.set_source_rgb(*INK)
    if face == "closed":
        ctx.set_line_width(7 * s)
        for dx in (-24, 24):
            ctx.arc(hx + dx * s + ex, hy - 14 * s, 11 * s, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
    else:
        for dx in (-24, 24):
            ctx.arc(hx + dx * s + ex, hy - 10 * s, (11 if face in ("wow", "hot") else 8) * s, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(9 * s)
    if face in ("smile", "closed"):
        ctx.arc(hx + ex, hy + 8 * s, 28 * s, 0.2 * math.pi, 0.8 * math.pi); ctx.stroke()
    elif face == "grin":
        ctx.arc(hx + ex, hy + 12 * s, 30 * s, 0.05 * math.pi, 0.95 * math.pi); ctx.close_path()
        ctx.fill()
    elif face == "wow":
        ctx.arc(hx + ex, hy + 32 * s, 15 * s, 0, 2 * math.pi); ctx.stroke()
    elif face == "hot":
        ctx.move_to(hx - 26 * s + ex, hy + 32 * s)
        for i in range(1, 7):
            ctx.line_to(hx - 26 * s + ex + i * 9 * s, hy + (32 + (6 if i % 2 else -6)) * s)
        ctx.stroke()
    elif face == "hmm":
        ctx.move_to(hx - 18 * s + ex, hy + 32 * s); ctx.line_to(hx + 22 * s + ex, hy + 24 * s); ctx.stroke()
    ctx.restore()
    return hands, (hx, hy)

def shadow(ctx, x, y, w, a=0.35):
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.22)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, w)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.arc(0, 0, w, 0, 2 * math.pi); ctx.fill(); ctx.restore()

# ---------------- worlds ----------------
random.seed(14)
STARS = [(random.random() * W, random.random() * H, random.random() ** 3 * 3.5 + 0.8,
          random.random() * 6.28, random.choice((0.2, 0.5, 1.0))) for _ in range(420)]

def stars(ctx, t, ox=0, oy=0, maxy=H):
    for x, y, r, ph, depth in STARS:
        xx = (x + ox * depth) % W; yy = (y + oy * depth) % H
        if yy > maxy: continue
        a = 0.45 + 0.45 * math.sin(t * 3 + ph)
        ctx.set_source_rgba(1, 1, 0.95, a * (0.5 + depth / 2)); ctx.arc(xx, yy, r * depth ** 0.3, 0, 2 * math.pi); ctx.fill()

def night_sky(ctx, t, pan=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.02, 0.03, 0.1); g.add_color_stop_rgb(0.55, 0.07, 0.08, 0.25)
    g.add_color_stop_rgb(0.8, 0.22, 0.16, 0.38); g.add_color_stop_rgb(1, 0.3, 0.2, 0.4)
    ctx.set_source(g); ctx.paint()
    # milky band
    ctx.save(); ctx.translate(W * 0.5, 600 + pan * 0.2); ctx.rotate(-0.5); ctx.scale(1, 0.18)
    mg = cairo.RadialGradient(0, 0, 0, 0, 0, 900)
    mg.add_color_stop_rgba(0, 0.6, 0.55, 0.9, 0.22); mg.add_color_stop_rgba(1, 0.6, 0.55, 0.9, 0)
    ctx.set_source(mg); ctx.arc(0, 0, 900, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    stars(ctx, t, oy=pan * 0.3, maxy=1350)

def ridge(ctx, base, amp, seed, col_top, col_bot, ox=0):
    rnd = random.Random(seed); pts = [rnd.random() for _ in range(9)]
    ctx.move_to(-50, H)
    for i in range(0, W + 101, 20):
        u = (i + ox) / 160.0; k = int(u) % 8; f = u - int(u); f = f * f * (3 - 2 * f)
        y = base - amp * (pts[k] * (1 - f) + pts[k + 1] * f)
        ctx.line_to(i - 50, y)
    ctx.line_to(W + 50, H); ctx.close_path()
    g = cairo.LinearGradient(0, base - amp, 0, H); g.add_color_stop_rgb(0, *col_top); g.add_color_stop_rgb(1, *col_bot)
    ctx.set_source(g); ctx.fill()

def hill_world(ctx, t, pan=0.0, zoom=1.0):
    """Night hilltop: sky, two parallax ridges, lit foreground hill with perspective grass."""
    night_sky(ctx, t, pan)
    ctx.save(); ctx.translate(W / 2, 1500); ctx.scale(zoom, zoom); ctx.translate(-W / 2, -1500 + pan)
    ridge(ctx, 1330, 160, 3, (0.17, 0.12, 0.3), (0.08, 0.06, 0.16), ox=t * 6)
    ridge(ctx, 1420, 120, 8, (0.1, 0.16, 0.22), (0.04, 0.07, 0.1), ox=t * 14 + 300)
    # foreground hill: big dome with moonlit rim
    ctx.save(); ctx.translate(W / 2, 1520 + 900); ctx.scale(1.25, 1)
    g = cairo.RadialGradient(-150, -900, 50, 0, -400, 1100)
    g.add_color_stop_rgb(0, 0.22, 0.42, 0.38); g.add_color_stop_rgb(0.5, 0.1, 0.22, 0.2); g.add_color_stop_rgb(1, 0.03, 0.07, 0.07)
    ctx.arc(0, 0, 920, 0, 2 * math.pi); ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgba(0.6, 0.85, 0.9, 0.35); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()
    rnd = random.Random(5)
    for i in range(70):  # perspective grass tufts: smaller near the crest
        gx = rnd.random() * W; gy = 1540 + rnd.random() ** 1.6 * 380
        sc = 0.4 + (gy - 1520) / 380 * 1.2
        sway = math.sin(t * 2 + i) * 4 * sc
        ctx.set_source_rgba(0.05, 0.13, 0.11, 0.9); ctx.set_line_width(4 * sc)
        for d in (-1, 0, 1):
            ctx.move_to(gx + d * 6 * sc, gy); ctx.line_to(gx + d * 12 * sc + sway, gy - 26 * sc); ctx.stroke()
    ctx.restore()

def meteor(ctx, x, y, ang, length, a=1.0, w=6):
    """Streak with a bright head at (x,y) moving along ang; tail behind it."""
    tx, ty = x - math.cos(ang) * length, y - math.sin(ang) * length
    g = cairo.LinearGradient(tx, ty, x, y)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.7, 0.75, 0.85, 1, 0.5 * a); g.add_color_stop_rgba(1, 1, 1, 1, a)
    ctx.set_source(g); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(tx, ty); ctx.line_to(x, y); ctx.stroke()
    hg = cairo.RadialGradient(x, y, 0, x, y, w * 4)
    hg.add_color_stop_rgba(0, 1, 1, 0.9, a); hg.add_color_stop_rgba(1, 0.7, 0.8, 1, 0)
    ctx.set_source(hg); ctx.arc(x, y, w * 4, 0, 2 * math.pi); ctx.fill()

def shower(ctx, t, rx, ry, n=14, seed=2, speed=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        ang = rnd.uniform(0.15, 1.45); per = rnd.uniform(1.1, 2.0); off = rnd.random() * per
        u = ((t * speed + off) % per) / 0.55
        if u > 1: continue
        d0 = rnd.uniform(120, 500); d = d0 + u * 700
        x, y = rx + math.cos(ang) * d, ry + math.sin(ang) * d
        meteor(ctx, x, y, ang, 160 + 220 * u, a=math.sin(u * math.pi), w=rnd.uniform(4, 7))

def space_bg(ctx, t, ox=0, warm=0.0):
    g = cairo.RadialGradient(W * 0.3, H * 0.35, 50, W * 0.5, H * 0.5, 1400)
    g.add_color_stop_rgb(0, 0.12 + warm * 0.3, 0.07 + warm * 0.08, 0.22); g.add_color_stop_rgb(1, 0.01, 0.01, 0.05)
    ctx.set_source(g); ctx.paint()
    for cx, cy, rad, col in ((260, 500, 500, (0.5, 0.2, 0.6)), (820, 1300, 600, (0.1, 0.3, 0.6))):
        ng = cairo.RadialGradient(cx + ox * 0.1, cy, 0, cx + ox * 0.1, cy, rad)
        ng.add_color_stop_rgba(0, *col, 0.18); ng.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(ng); ctx.paint()
    stars(ctx, t, ox=ox)

ROCK = [0.86, 1.0, 0.92, 1.05, 0.8, 0.97, 1.08, 0.9, 1.0, 0.84, 0.95, 1.06]
def asteroid(ctx, x, y, r, rot, heat=0.0, light=(-0.6, -0.5)):
    """Lumpy rocky body with sphere shading, craters and optional heat glow."""
    ctx.save(); ctx.translate(x, y)
    if heat > 0:
        hg = cairo.RadialGradient(0, 0, r * 0.8, 0, 0, r * 1.7)
        hg.add_color_stop_rgba(0, 1, 0.45, 0.1, 0.55 * heat); hg.add_color_stop_rgba(1, 1, 0.3, 0.05, 0)
        ctx.set_source(hg); ctx.arc(0, 0, r * 1.7, 0, 2 * math.pi); ctx.fill()
    ctx.rotate(rot)
    n = len(ROCK); ctx.new_path()
    pts = [(math.cos(i / n * 6.283) * r * ROCK[i], math.sin(i / n * 6.283) * r * ROCK[i] * 0.85) for i in range(n)]
    for i in range(n):
        p0, p1 = pts[i], pts[(i + 1) % n]; mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        if i == 0: ctx.move_to(mx, my)
        p2 = pts[(i + 2) % n]; nx, ny = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ctx.curve_to(p1[0], p1[1], p1[0], p1[1], nx, ny)
    ctx.close_path()
    ctx.rotate(-rot)
    lx, ly = light
    g = cairo.RadialGradient(lx * r * 0.6, ly * r * 0.6, r * 0.1, 0, 0, r * 1.15)
    base = (0.55 + 0.4 * heat, 0.5 + 0.05 * heat, 0.48 - 0.2 * heat)
    g.add_color_stop_rgb(0, *base); g.add_color_stop_rgb(0.6, base[0] * 0.5, base[1] * 0.45, base[2] * 0.45)
    g.add_color_stop_rgb(1, 0.07, 0.06, 0.07)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(7); ctx.stroke()
    rnd = random.Random(9)
    for i in range(7):
        a = rnd.random() * 6.283 + rot; d = rnd.random() * 0.6 * r; cr = rnd.uniform(0.08, 0.17) * r
        cx, cy = math.cos(a) * d, math.sin(a) * d * 0.85
        ctx.arc(cx, cy, cr, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
        ctx.arc(cx + lx * cr * 0.25, cy + ly * cr * 0.25, cr * 0.75, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.95, 0.85, 0.12 + 0.1 * heat); ctx.fill()
    for i in range(18):  # metallic flecks
        a = rnd.random() * 6.283; d = rnd.random() * 0.75 * r
        ctx.arc(math.cos(a) * d, math.sin(a) * d * 0.85, 3, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.9, 0.6, 0.6); ctx.fill()
    ctx.restore()

def sun(ctx, x, y, r, t):
    for k in range(3):
        cg = cairo.RadialGradient(x, y, r * 0.9, x, y, r * (1.6 + 0.5 * k))
        cg.add_color_stop_rgba(0, 1, 0.75, 0.3, 0.45 - k * 0.12); cg.add_color_stop_rgba(1, 1, 0.5, 0.1, 0)
        ctx.set_source(cg); ctx.arc(x, y, r * (1.6 + 0.5 * k), 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.15)
    for i in range(24):
        a = i * math.pi / 12; L = r * (1.25 + 0.12 * math.sin(t * 4 + i * 1.7))
        ctx.move_to(math.cos(a - 0.05) * r, math.sin(a - 0.05) * r); ctx.line_to(math.cos(a) * L, math.sin(a) * L)
        ctx.line_to(math.cos(a + 0.05) * r, math.sin(a + 0.05) * r)
    ctx.set_source_rgba(1, 0.8, 0.35, 0.5); ctx.fill(); ctx.restore()
    g = cairo.RadialGradient(x + r * 0.25, y - r * 0.2, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 1, 1, 0.85); g.add_color_stop_rgb(0.6, 1, 0.82, 0.3); g.add_color_stop_rgb(1, 1, 0.5, 0.1)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    rnd = random.Random(3)
    for i in range(14):  # granulation
        a = rnd.random() * 6.28; d = rnd.random() * r * 0.85
        ctx.arc(x + math.cos(a + t * 0.1) * d, y + math.sin(a + t * 0.1) * d, r * rnd.uniform(0.04, 0.09), 0, 6.283)
        ctx.set_source_rgba(1, 0.55, 0.1, 0.35); ctx.fill()

def planet(ctx, x, y, r, c1, c2, light=(-0.5, -0.5)):
    g = cairo.RadialGradient(x + light[0] * r * 0.6, y + light[1] * r * 0.6, r * 0.05, x, y, r)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()

def earth(ctx, x, y, r, t):
    ag = cairo.RadialGradient(x, y, r * 0.95, x, y, r * 1.18)
    ag.add_color_stop_rgba(0, 0.4, 0.75, 1, 0.7); ag.add_color_stop_rgba(1, 0.3, 0.6, 1, 0)
    ctx.set_source(ag); ctx.arc(x, y, r * 1.18, 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    ctx.set_source_rgb(0.1, 0.35, 0.75); ctx.paint()
    rnd = random.Random(21)
    for i in range(9):  # land blobs drifting = rotation
        lx = x - r + ((rnd.random() * 2 * r + t * 25) % (2.4 * r)) - 0.2 * r; ly = y + rnd.uniform(-0.8, 0.8) * r
        ctx.save(); ctx.translate(lx, ly); ctx.scale(1, 0.6); ctx.arc(0, 0, r * rnd.uniform(0.12, 0.3), 0, 6.283)
        ctx.restore(); ctx.set_source_rgb(0.25, 0.6, 0.3); ctx.fill()
    for i in range(10):
        lx = x - r + ((rnd.random() * 2 * r + t * 40) % (2.4 * r)) - 0.2 * r; ly = y + rnd.uniform(-0.9, 0.9) * r
        ctx.save(); ctx.translate(lx, ly); ctx.scale(2.2, 0.5); ctx.arc(0, 0, r * 0.08, 0, 6.283); ctx.restore()
        ctx.set_source_rgba(1, 1, 1, 0.75); ctx.fill()
    sg = cairo.RadialGradient(x - r * 0.4, y - r * 0.4, r * 0.2, x, y, r * 1.05)  # night-side shading
    sg.add_color_stop_rgba(0, 1, 1, 1, 0.15); sg.add_color_stop_rgba(0.6, 0, 0, 0, 0); sg.add_color_stop_rgba(1, 0, 0, 0.05, 0.75)
    ctx.set_source(sg); ctx.paint(); ctx.restore()
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgb(*INK); ctx.set_line_width(6); ctx.stroke()

def comet(ctx, x, y, s, a=1.0):
    g = cairo.LinearGradient(x, y, x + 700 * s, y - 320 * s)
    g.add_color_stop_rgba(0, 0.6, 0.9, 1, 0.75 * a); g.add_color_stop_rgba(1, 0.6, 0.9, 1, 0)
    ctx.move_to(x, y - 40 * s); ctx.line_to(x + 700 * s, y - 420 * s); ctx.line_to(x + 760 * s, y - 200 * s); ctx.line_to(x, y + 40 * s)
    ctx.close_path(); ctx.set_source(g); ctx.fill()
    cg = cairo.RadialGradient(x - 10 * s, y - 10 * s, 2, x, y, 48 * s)
    cg.add_color_stop_rgba(0, 1, 1, 1, a); cg.add_color_stop_rgba(1, 0.6, 0.85, 1, 0.6 * a)
    ctx.set_source(cg); ctx.arc(x, y, 45 * s, 0, 6.283); ctx.fill()

def cross(ctx, x, y, k):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.rotate(-0.15)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, lw in ((INK, 46), (PINK, 30)):
        ctx.set_source_rgb(*col); ctx.set_line_width(lw)
        ctx.move_to(-70, -70); ctx.line_to(70, 70); ctx.move_to(70, -70); ctx.line_to(-70, 70); ctx.stroke()
    ctx.restore()

def thermometer(ctx, x, y, level, k):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    rr(ctx, -34, -380, 68, 380, 34); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(9); ctx.stroke()
    ctx.arc(0, 30, 62, 0, 6.283); ctx.set_source_rgb(0.95, 0.15, 0.1); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.stroke()
    hgt = 40 + level * 300
    rr(ctx, -16, -hgt, 32, hgt + 10, 16); ctx.set_source_rgb(0.95, 0.15, 0.1); ctx.fill()
    for i in range(1, 7):
        ctx.move_to(34, -i * 52); ctx.line_to(54, -i * 52); ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()

def badge60(ctx, x, y, k):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.arc(0, 8, 130, 0, 6.283); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
    ctx.arc(0, 0, 130, 0, 6.283); ctx.set_source_rgb(*YEL); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(12); ctx.stroke()
    font(ctx, 120); tw = ctx.text_extents("60")[4]; ctx.set_source_rgb(*INK); ctx.move_to(-tw / 2 - 4, 42); ctx.show_text("60")
    ctx.restore()

# ---------------- scenes ----------------
def s_hook(ctx, t):
    zoom = 1.0 + 0.05 * ease_io(t / 2.6)
    hill_world(ctx, t, zoom=zoom)
    u = (t - 0.15) / 0.9
    if 0 <= u <= 1:
        meteor(ctx, 150 + u * 800, 380 + u * 420, math.atan2(420, 800), 380, a=math.sin(u * math.pi) * 0.5 + 0.5, w=9)
    shadow(ctx, 560, 1505, 140)
    wished = t > 1.1
    stix(ctx, 560, 1505, t, la=(0.15, 2.85) if not wished else (0.35, 0.2), ra=(-0.15, -2.85) if not wished else (-2.7 + math.sin(t * 12) * 0.12, -1.9),
         face="closed" if not wished else "hmm", look=0 if not wished else -0.8)
    if wished:
        k = pop((t - 1.2) / 0.3)
        if k > 0:
            ctx.save(); ctx.translate(780, 1000 + math.sin(t * 4) * 8); ctx.scale(k, k); font(ctx, 150)
            ctx.set_source_rgb(*PINK); ctx.move_to(-42, 50); ctx.show_text("?"); ctx.restore()
    caption(ctx, "You're wishing on a flying ROCK", t, hl="ROCK")

def s_shower(ctx, t):
    pan = -60 * ease_io(t / 4.2)
    hill_world(ctx, t, pan=pan)
    shower(ctx, t, 230, 640 + pan * 0.3, n=16, seed=4)
    jump = abs(math.sin(t * 5)) * 60 if 0.6 < t < 3.4 else 0
    shadow(ctx, 600, 1505, 140 - jump * 0.6)
    stix(ctx, 600, 1505 - jump, t, la=(0.4, 0.3), ra=(-2.4, -0.2), face="grin", look=-1,
         ll=(0.25, -0.2) if jump > 10 else (0.15, 0), rl=(-0.25, 0.2) if jump > 10 else (-0.15, 0))
    caption(ctx, "The Geminid meteor shower lights up every December", t, hl="Geminid")

def s_source(ctx, t):
    space_bg(ctx, t, ox=-t * 20)
    cu = (t - 0.2) / 1.5   # comet flies across, gets crossed out
    if cu < 1.6:
        cx = 1200 - ease(min(1, cu)) * 650; cy = 760 - ease(min(1, cu)) * 60
        comet(ctx, cx, cy, 0.9, a=1 if cu < 1.2 else max(0, 1 - (cu - 1.2) / 0.4))
        cross(ctx, cx, cy, pop((t - 1.0) / 0.3) * (1 if cu < 1.2 else max(0, 1 - (cu - 1.2) / 0.4)))
    ak = ease((t - 1.6) / 0.8)
    ax = W / 2 + (1 - ak) * 700
    asteroid(ctx, ax, 1380, 300, t * 0.15)
    if ak > 0.9:
        label(ctx, "3200 PHAETHON", ax, 1712, 52, YEL, min(1, (t - 2.4) / 0.3))
    # Stix floats in, lands on top and points down at the rock
    land = ease((t - 2.3) / 0.6)
    sx = 420 + (1 - land) * -420; sy = 1165 + (1 - land) * math.sin(t * 3) * 40
    stix(ctx, sx + (ax - W / 2) * 0.0, sy, t, s=0.75, la=(0.3, 0.2), ra=(0.9, 0.3) if land > 0.5 else (-2.0, -0.3),
         face="wow" if t < 2.4 else "grin", look=1, ll=(0.2, 0) if land > 0.5 else (0.5, -0.6), rl=(-0.2, 0) if land > 0.5 else (-0.3, 0.6))
    caption(ctx, "They come from an ASTEROID, not a comet", t, hl="ASTEROID")

def s_sun(ctx, t):
    warm = ease(t / 4)
    space_bg(ctx, t, ox=t * 40, warm=warm)
    sun(ctx, -120, 1000, 520, t)
    # Mercury, far behind on the right
    planet(ctx, 950, 620, 42, (0.8, 0.75, 0.7), (0.3, 0.28, 0.27), light=(-0.8, 0))
    label(ctx, "MERCURY", 950, 710, 36, WHITE)
    # asteroid sweeps in toward the Sun, heating up
    u = ease_io(t / 5.6)
    ax, ay = 900 - u * 330, 1420 - u * 120
    heat = ease((t - 1.0) / 2.5)
    asteroid(ctx, ax, ay, 210, t * 0.3, heat=heat, light=(-1, -0.1))
    k3 = pop((t - 0.6) / 0.35)
    if k3 > 0:  # distance arrow: 3x closer
        ctx.save(); ctx.translate(560, 700); ctx.scale(k3, k3)
        label(ctx, "3x CLOSER", 0, 0, 56, YEL); ctx.restore()
    hot = heat > 0.35
    fan = math.sin(t * 22) * 0.5
    stix(ctx, ax + 20, ay - 150, t, s=0.62, face="hot" if hot else "wow", look=-1,
         la=(2.2 + fan, 0.6) if hot else (0.3, 0.2), ra=(-2.2 - fan, -0.6) if hot else (-0.3, -0.2), wind=2)
    if hot:
        for i in range(3):  # sweat drops
            v = ((t * 1.6 + i * 0.33) % 1)
            dx, dy = ax + 20 + (70 + 40 * v) * (1 if i % 2 else -1), ay - 150 - 330 * 0.62 + 160 * v
            ctx.save(); ctx.translate(dx, dy); ctx.scale(1, 1.4); ctx.arc(0, 0, 10, 0, 6.283); ctx.restore()
            ctx.set_source_rgba(0.6, 0.85, 1, 1 - v); ctx.fill()
    thermometer(ctx, 900, 1500, ease((t - 2.2) / 2.2), pop((t - 2.0) / 0.35))
    if t > 3.6:
        label(ctx, "~1,500°F", 900, 1640, 60, (1, 0.45, 0.2), min(1, (t - 3.6) / 0.3))
    caption(ctx, "3x closer to the Sun than Mercury... about 1,500°F!", t, size=66, hl="1,500°F!")

def s_earth(ctx, t):
    space_bg(ctx, t, ox=-t * 30)
    ex, ey, er = 760, 1450 + 40 * (1 - ease(t / 4)), 420
    # dust trail band crossing the frame (rocky crumbs)
    rnd = random.Random(7)
    for i in range(110):
        p = (rnd.random() + t * 0.12) % 1.0
        bx = -100 + p * (W + 200); by = 520 + p * 650 + rnd.gauss(0, 70)
        rad = rnd.uniform(3, 9)
        d = math.hypot(bx - ex, by - ey)
        if d < er * 1.12:  # hits atmosphere -> streak
            meteor(ctx, bx, by, math.atan2(ey - by, ex - bx), 120, a=0.9, w=5); continue
        ctx.arc(bx, by, rad, 0, 6.283); ctx.set_source_rgba(0.75, 0.65, 0.55, 0.9); ctx.fill()
    earth(ctx, ex, ey, er, t)
    # streaks raining into the atmosphere
    rnd = random.Random(11)
    for i in range(10):
        per = rnd.uniform(0.6, 1.1); u = ((t + rnd.random() * per) % per) / per
        a0 = rnd.uniform(-2.6, -1.2); rr0 = er * 1.6 - u * er * 0.5
        x, y = ex + math.cos(a0) * rr0, ey + math.sin(a0) * rr0
        meteor(ctx, x, y, a0 + math.pi, 130, a=math.sin(u * math.pi), w=6)
    # Stix floating on the left, jaw drop and pointing
    bob = math.sin(t * 2.4) * 20
    stix(ctx, 250, 1240 + bob, t, s=0.7, face="wow", look=1, la=(0.4, 0.3), ra=(-1.7, 0.1),
         ll=(0.4, -0.5), rl=(-0.1, 0.5), lean=0.12)
    k = pop((t - 1.8) / 0.35)
    if k > 0:
        ctx.save(); ctx.translate(300, 1640); ctx.scale(k, k)
        rr(ctx, -230, -70, 460, 110, 26); ctx.set_source_rgb(*YEL); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(8); ctx.stroke()
        font(ctx, 54); s = "22 MILES/SEC"; tw = ctx.text_extents(s)[4]; ctx.move_to(-tw / 2, 4); ctx.show_text(s)
        ctx.restore()
    caption(ctx, "Earth plows through its crumbs at 22 miles a SECOND", t, size=66, hl="SECOND")

def s_payoff(ctx, t):
    hill_world(ctx, t, zoom=1.0 + 0.03 * ease_io(t / 4.4))
    u = (t - 0.2) / 0.9
    if 0 <= u <= 1:
        meteor(ctx, 150 + u * 800, 380 + u * 420, math.atan2(420, 800), 380, a=1, w=9)
    # a tiny glowing crumb drifts down into Stix's hand
    cu = ease((t - 1.0) / 1.6)
    hand = (790, 980)
    cx, cy = 900 + (hand[0] - 900) * cu, 650 + (hand[1] - 650) * cu
    if t > 1.0:
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, 45)
        g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.9); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
        ctx.set_source(g); ctx.arc(cx, cy, 45, 0, 6.283); ctx.fill()
        ctx.arc(cx, cy, 9, 0, 6.283); ctx.set_source_rgb(0.45, 0.38, 0.33); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(3); ctx.stroke()
    shadow(ctx, 560, 1505, 140)
    got = t > 2.6
    stix(ctx, 560, 1505, t, la=(1.55, 0.2), ra=(-0.35, -0.2), face="closed" if t < 1.0 else ("grin" if got else "wow"),
         look=1)
    caption(ctx, "You're wishing on a sun-baked CRUMB", t, hl="CRUMB")

def s_cta(ctx, t):
    hill_world(ctx, t + 4)
    shower(ctx, t, 230, 640, n=8, seed=9)
    wave = math.sin(t * 10) * 0.35
    shadow(ctx, 380, 1505, 140)
    stix(ctx, 380, 1505, t, la=(0.3, 0.2), ra=(-2.6 + wave, -0.4), face="grin")
    badge60(ctx, 760, 1100, pop((t - 0.3) / 0.4))
    caption(ctx, "Follow for a new fact every day!", t, hl="fact")

SCENES = [(s_hook, 2.55), (s_shower, 4.25), (s_source, 4.9), (s_sun, 5.95), (s_earth, 5.2), (s_payoff, 4.4), (s_cta, 2.7)]
TOTAL = sum(d for _, d in SCENES)

def frame_at(T):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    acc = 0
    for fn, d in SCENES:
        if T < acc + d or fn is SCENES[-1][0]:
            fn(ctx, T - acc); lt = T - acc
            if acc > 0 and lt < 0.12:
                ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - lt / 0.12)); ctx.paint()
            break
        acc += d
    handle(ctx)
    return surf

if __name__ == "__main__":
    if STILL:
        for s in STILL:
            frame_at(float(s)).write_to_png(f"still_{s}.png")
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "20", "-pix_fmt", "yuv420p", OUT + ".tmp.mp4"], stdin=subprocess.PIPE)
    for n in range(int(round(TOTAL * FPS))):
        s = frame_at(n / FPS); s.flush(); ff.stdin.write(bytes(s.get_data()))
    ff.stdin.close(); ff.wait()
    os.replace(OUT + ".tmp.mp4", OUT)
    print("done", TOTAL)
