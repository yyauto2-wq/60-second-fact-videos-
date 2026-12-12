"""Stick-figure Short renderer: 'Honey never spoils'. Pipes raw frames to ffmpeg."""
import cairocffi as cairo, math, subprocess, sys, random

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "out.mp4"
STILL = sys.argv[2:]  # optional: times to dump as PNG instead of video

INK = (0.09, 0.09, 0.16)
PAPER = (0.99, 0.97, 0.92)
YEL = (1.0, 0.85, 0.12)
PINK = (1.0, 0.18, 0.55)
NAVY = (0.07, 0.08, 0.22)
GREEN = (0.35, 0.75, 0.3)
SAND = (0.93, 0.78, 0.45)
FONT = "Montserrat"

def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def pop(x):  # overshoot ease for pop-ins
    x = max(0, min(1, x)); c = 2.2
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def wrap(ctx, text, size, maxw):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if ctx.text_extents(t)[4] > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    return lines

def caption(ctx, text, t, y=230, size=74, hl=None):
    """Pop-in caption card. hl = word to colour pink."""
    k = pop(t / 0.35)
    if k <= 0: return
    lines = wrap(ctx, text, size, W - 200)
    lh = size * 1.18
    boxh = lh * len(lines) + 70
    ctx.save()
    ctx.translate(W / 2, y + boxh / 2); ctx.scale(k, k); ctx.translate(-W / 2, -(y + boxh / 2))
    rr(ctx, 60, y, W - 120, boxh, 40)
    ctx.set_source_rgb(*INK); ctx.fill_preserve()
    ctx.set_source_rgb(*YEL); ctx.set_line_width(8); ctx.stroke()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    for i, line in enumerate(lines):
        words = line.split()
        total = ctx.text_extents(line)[4]
        x = (W - total) / 2
        by = y + 35 + lh * (i + 1) - size * 0.28
        for j, wd in enumerate(words):
            ctx.set_source_rgb(*(YEL if hl and hl.lower() in wd.lower() else (1, 1, 1)))
            ctx.move_to(x, by); ctx.show_text(wd)
            x += ctx.text_extents(wd + " ")[4]
    ctx.restore()

def rr(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def limb(ctx, x, y, a1, a2, l1, l2):
    """Two-segment limb; angles measured from straight down, + = toward +x."""
    x1, y1 = x + l1 * math.sin(a1), y + l1 * math.cos(a1)
    x2, y2 = x1 + l2 * math.sin(a1 + a2), y1 + l2 * math.cos(a1 + a2)
    ctx.move_to(x, y); ctx.line_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
    return x2, y2

def figure(ctx, x, feet, s=1.0, la=(0.3, 0.2), ra=(-0.3, -0.2), ll=(0.15, 0), rl=(-0.15, 0),
           face="smile", lean=0.0, look=0):
    ctx.save()
    ctx.set_source_rgb(*INK); ctx.set_line_width(16 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    hip = (x, feet - 270 * s)
    neck = (x + math.sin(lean) * 250 * s, hip[1] - 250 * s * math.cos(lean))
    limb(ctx, *hip, *ll, 140 * s, 135 * s)
    limb(ctx, *hip, *rl, 140 * s, 135 * s)
    ctx.move_to(*hip); ctx.line_to(*neck); ctx.stroke()
    sh = (neck[0], neck[1] + 25 * s)
    hands = (limb(ctx, *sh, *la, 120 * s, 110 * s), limb(ctx, *sh, *ra, 120 * s, 110 * s))
    hx, hy, r = neck[0] + math.sin(lean) * 75 * s, neck[1] - 75 * s, 72 * s
    ctx.arc(hx, hy, r, 0, 2 * math.pi)
    ctx.set_source_rgb(*PAPER); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.stroke()
    ex = look * 14 * s
    for dx in (-24, 24):
        ctx.arc(hx + dx * s + ex, hy - 10 * s, 8 * s if face != "wow" else 11 * s, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(9 * s)
    if face == "smile":
        ctx.arc(hx + ex, hy + 8 * s, 28 * s, 0.2 * math.pi, 0.8 * math.pi); ctx.stroke()
    elif face == "wow":
        ctx.arc(hx + ex, hy + 30 * s, 15 * s, 0, 2 * math.pi); ctx.stroke()
    elif face == "hmm":
        ctx.move_to(hx - 18 * s + ex, hy + 32 * s); ctx.line_to(hx + 22 * s + ex, hy + 24 * s); ctx.stroke()
    ctx.restore()
    return hands, (hx, hy)

def walk(ph, amp=0.45):
    a = math.sin(ph) * amp
    return dict(ll=(a, max(0, -a) * 0.6), rl=(-a, max(0, a) * 0.6),
                la=(-a * 0.8 + 0.1, 0.25), ra=(a * 0.8 - 0.1, -0.25))

def ground(ctx, y=1560, col=INK):
    ctx.set_source_rgb(*col); ctx.set_line_width(10)
    ctx.move_to(40, y); ctx.line_to(W - 40, y); ctx.stroke()

def jar(ctx, x, y, s=1.0, lid=0.0, label=True):
    """Honey jar, bottom-centre at (x,y). lid: 0 closed .. 1 open."""
    w, h = 170 * s, 200 * s
    ctx.save()
    rr(ctx, x - w / 2, y - h, w, h, 34 * s)
    ctx.set_source_rgb(1.0, 0.7, 0.1); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(10 * s); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(10 * s)
    ctx.move_to(x - w / 2 + 28 * s, y - h + 45 * s); ctx.line_to(x - w / 2 + 28 * s, y - 50 * s); ctx.stroke()
    if label:
        rr(ctx, x - 62 * s, y - h * 0.62, 124 * s, 56 * s, 10 * s)
        ctx.set_source_rgb(*PAPER); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(5 * s); ctx.stroke()
        ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(32 * s)
        tw = ctx.text_extents("HONEY")[4]
        ctx.move_to(x - tw / 2, y - h * 0.62 + 41 * s); ctx.show_text("HONEY")
    ly = y - h - 10 * s - lid * 120 * s
    ctx.translate(x + lid * 70 * s, ly); ctx.rotate(lid * 0.5)
    rr(ctx, -w / 2 - 10 * s, -38 * s, w + 20 * s, 48 * s, 12 * s)
    ctx.set_source_rgb(*PINK); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(10 * s); ctx.stroke()
    ctx.restore()

def sparkle(ctx, x, y, r, col=YEL):
    ctx.save(); ctx.translate(x, y); ctx.set_source_rgb(*col)
    ctx.move_to(0, -r)
    for i in range(1, 8):
        a = i * math.pi / 4; rad = r if i % 2 == 0 else r * 0.3
        ctx.line_to(math.sin(a) * rad, -math.cos(a) * rad)
    ctx.close_path(); ctx.fill(); ctx.restore()

def germ(ctx, x, y, r, mood="mean"):
    ctx.save(); ctx.set_line_width(8)
    for i in range(8):
        a = i * math.pi / 4
        ctx.move_to(x + math.cos(a) * r, y + math.sin(a) * r)
        ctx.line_to(x + math.cos(a) * r * 1.35, y + math.sin(a) * r * 1.35)
    ctx.set_source_rgb(*INK); ctx.stroke()
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgb(*GREEN); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.stroke()
    for dx in (-0.35, 0.35):
        ctx.arc(x + dx * r, y - 0.15 * r, r * 0.13, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(6)
    if mood == "mean":
        ctx.move_to(x - 0.3 * r, y + 0.35 * r); ctx.line_to(x + 0.3 * r, y + 0.3 * r); ctx.stroke()
    else:
        ctx.arc(x, y + 0.45 * r, 0.2 * r, 0, 2 * math.pi); ctx.stroke()
    ctx.restore()

def pyramid(ctx, cx, base, w, h, door=True):
    ctx.move_to(cx - w / 2, base); ctx.line_to(cx, base - h); ctx.line_to(cx + w / 2, base); ctx.close_path()
    ctx.set_source_rgb(*SAND); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(10); ctx.stroke()
    ctx.set_line_width(5)
    for k in range(1, 6):
        yy = base - h * k / 6; half = w / 2 * (1 - k / 6)
        ctx.move_to(cx - half, yy); ctx.line_to(cx + half, yy); ctx.stroke()
    if door:
        rr(ctx, cx - 55, base - 170, 110, 170, 50); ctx.set_source_rgb(*INK); ctx.fill()

def torch(ctx, x, y, t):
    ctx.set_source_rgb(0.45, 0.28, 0.12); ctx.set_line_width(14)
    ctx.move_to(x, y + 10); ctx.line_to(x, y + 120); ctx.stroke()
    f = 1 + 0.15 * math.sin(t * 25) + 0.08 * math.sin(t * 41)
    for rad, col in ((60 * f, (1, 0.5, 0.1)), (36 * f, YEL)):
        ctx.save(); ctx.translate(x, y - 20); ctx.scale(0.7, 1.2)
        ctx.arc(0, 0, rad, 0, 2 * math.pi); ctx.set_source_rgb(*col); ctx.fill(); ctx.restore()

def handle(ctx):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(42)
    tw = ctx.text_extents("@60SecondFacts")[4]
    ctx.set_source_rgba(*INK, 0.55); ctx.move_to((W - tw) / 2, H - 170); ctx.show_text("@60SecondFacts")

# ---------------- scenes ----------------
def s_hook(ctx, t):
    ctx.set_source_rgb(*PAPER); ctx.paint(); ground(ctx)
    scratch = math.sin(t * 14) * 0.15
    figure(ctx, W / 2, 1560, la=(0.25, 0.2), ra=(-2.7 + scratch, -1.9), face="hmm", look=math.sin(t * 2))
    for i, (qx, qy, d) in enumerate(((W / 2 + 170, 820, 0.4), (W / 2 + 260, 700, 0.8), (W / 2 - 200, 760, 1.2))):
        k = pop((t - d) / 0.3)
        if k > 0:
            ctx.save(); ctx.translate(qx, qy + math.sin(t * 4 + i) * 10); ctx.scale(k, k)
            ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(130)
            ctx.set_source_rgb(*PINK); ctx.move_to(-38, 45); ctx.show_text("?"); ctx.restore()
    caption(ctx, "This food can last for THOUSANDS of years", t, hl="THOUSANDS")

def s_pyramid(ctx, t):
    ctx.set_source_rgb(1.0, 0.9, 0.72); ctx.paint()
    ctx.arc(860, 760, 90, 0, 2 * math.pi); ctx.set_source_rgb(*YEL); ctx.fill()
    pyramid(ctx, 760, 1560, 760, 620)
    ground(ctx)
    x = -150 + ease(t / 4.2) * 680
    p = walk(t * 9 if t < 4.2 else 0, 0.45 if t < 4.2 else 0)
    p["ra"] = (-1.9, -0.6)
    hands, _ = figure(ctx, x, 1560, face="smile", **p)
    torch(ctx, hands[1][0], hands[1][1] - 40, t)
    caption(ctx, "Archaeologists exploring ancient Egyptian tombs...", t, hl="Egyptian")

def s_found(ctx, t):
    ctx.set_source_rgb(0.18, 0.14, 0.2); ctx.paint()
    g = cairo.RadialGradient(W / 2, 1150, 50, W / 2, 1150, 800)
    g.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.55); g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
    ctx.set_source(g); ctx.paint()
    ctx.set_source_rgb(0.32, 0.26, 0.3); ctx.rectangle(0, 1560, W, H - 1560); ctx.fill()
    ground(ctx, col=(0.05, 0.04, 0.08))
    lid = ease((t - 1.6) / 0.8)
    jar(ctx, 680, 1560, 1.3, lid=lid)
    if lid > 0.5:
        for i in range(6):
            a = i * 1.05 + t * 1.5; rad = 240 + 30 * math.sin(t * 5 + i)
            sparkle(ctx, 680 + math.cos(a) * rad, 1300 + math.sin(a) * rad * 0.6, 26 + 10 * math.sin(t * 7 + i))
    figure(ctx, 330, 1560, face="wow" if lid > 0.3 else "smile",
           la=(0.4, 0.3), ra=(-1.3, -0.5) if lid < 0.3 else (-2.6, 0.2), look=1)
    caption(ctx, "...found honey over 3,000 years old. It had NOT spoiled!", t, hl="3,000")

def s_why(ctx, t):
    ctx.set_source_rgb(*PAPER); ctx.paint(); ground(ctx)
    jar(ctx, W / 2, 1560, 2.1)
    random.seed(4)
    for i in range(5):
        side = -1 if i % 2 else 1
        st = 0.3 + i * 0.35
        u = (t - st) / 1.3
        if u < 0: continue
        ty = 980 + i * 95
        if u < 1:   # approach
            x = W / 2 + side * (620 - 330 * ease(u)); mood = "mean"
        else:       # bounce away scared
            v = u - 1; x = W / 2 + side * (290 + 700 * v); ty -= 260 * v - 300 * v * v; mood = "scared"
        germ(ctx, x, ty, 52, mood)
    caption(ctx, "Honey is very low in water and acidic, so germs can't grow in it", t, size=66, hl="germs")

def s_cta(ctx, t):
    ctx.set_source_rgb(*PAPER); ctx.paint(); ground(ctx)
    wave = math.sin(t * 10) * 0.35
    figure(ctx, 380, 1560, la=(0.3, 0.2), ra=(-2.6 + wave, -0.4), face="smile")
    jar(ctx, 720, 1560, 1.1, label=True)
    k = pop((t - 0.4) / 0.4)
    if k > 0:
        ctx.save(); ctx.translate(730, 1080); ctx.scale(k, k)
        ctx.arc(0, 0, 130, 0, 2 * math.pi); ctx.set_source_rgb(*YEL); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(12); ctx.stroke()
        ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(120)
        tw = ctx.text_extents("60")[4]; ctx.move_to(-tw / 2 - 4, 42); ctx.show_text("60"); ctx.restore()
    caption(ctx, "Follow for a new fact every day!", t, hl="fact")

SCENES = [(s_hook, 3.9), (s_pyramid, 5.4), (s_found, 4.6), (s_why, 5.7), (s_cta, 3.0)]
TOTAL = sum(d for _, d in SCENES)

def frame_at(T):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    acc = 0
    for fn, d in SCENES:
        if T < acc + d or fn is SCENES[-1][0]:
            fn(ctx, T - acc)
            # quick flash-cut transition
            lt = T - acc
            if acc > 0 and lt < 0.12:
                ctx.set_source_rgba(1, 1, 1, 1 - lt / 0.12); ctx.paint()
            break
        acc += d
    handle(ctx)
    return surf

if STILL:
    for s in STILL:
        frame_at(float(s)).write_to_png(f"still_{s}.png")
    sys.exit()

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                       "-crf", "20", "-pix_fmt", "yuv420p", OUT + ".tmp.mp4"], stdin=subprocess.PIPE)
for n in range(int(TOTAL * FPS)):
    s = frame_at(n / FPS); s.flush()
    ff.stdin.write(bytes(s.get_data()))
ff.stdin.close(); ff.wait()
import os; os.replace(OUT + ".tmp.mp4", OUT)
print("done", TOTAL)
