"""Tiny motion-graphics engine: stick figure + spotlight + kinetic type + synth SFX.
Renders 720x1280 30fps vertical video via ffmpeg."""
import math, random, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 720, 1280, 30
FLOOR = 1090
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_M = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
WHITE = (245, 245, 245)

_fonts = {}
def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]

def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_io(x):
    x = clamp(x); return x * x * (3 - 2 * x)

def lerp(a, b, t):
    return a + (b - a) * t

def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# ---------------------------------------------------------------- backgrounds
def make_backgrounds(accent, base=(9, 9, 11)):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    acc = np.array(accent, np.float32)
    b = np.array(base, np.float32)
    # vignette
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2)
    vig = np.clip(1.15 - d, 0.25, 1.0)[..., None]
    # radial accent glow background (ring scenes)
    dr = np.sqrt(((xx - W / 2) / (W * 0.65)) ** 2 + ((yy - H * 0.42) / (H * 0.38)) ** 2)
    rg = np.clip(1 - dr, 0, 1)[..., None] ** 1.6
    radial = b * vig + acc * 0.30 * rg
    # spotlight cone
    cone = Image.new('L', (W, H), 0)
    dc = ImageDraw.Draw(cone)
    dc.polygon([(W / 2 - 55, -40), (W / 2 + 55, -40), (W / 2 + 260, FLOOR), (W / 2 - 260, FLOOR)], fill=255)
    cone = cone.filter(ImageFilter.GaussianBlur(28))
    c = np.asarray(cone, np.float32)[..., None] / 255.0
    grad = np.clip(1.0 - yy / (H * 1.25), 0.25, 1.0)[..., None]
    floor = Image.new('L', (W, H), 0)
    ImageDraw.Draw(floor).ellipse([W / 2 - 280, FLOOR - 26, W / 2 + 280, FLOOR + 40], fill=255)
    floor = np.asarray(floor.filter(ImageFilter.GaussianBlur(22)), np.float32)[..., None] / 255.0
    light = np.array((200, 200, 205), np.float32) * 0.88 + acc * 0.12
    spot = b * vig + light * (0.20 * c * grad) + light * 0.12 * floor
    # below floor darker
    spot[FLOOR + 2:] *= 0.55
    radial = np.clip(radial, 0, 255)
    spot = np.clip(spot, 0, 255)
    return {'spot': spot.astype(np.float32), 'radial': radial.astype(np.float32),
            'dark': np.clip(b * vig, 0, 255).astype(np.float32)}

GRAIN = None
def grain_frames():
    global GRAIN
    if GRAIN is None:
        rng = np.random.default_rng(3)
        GRAIN = [rng.normal(0, 2.5, (H, W, 1)).astype(np.float32) for _ in range(6)]
    return GRAIN

# ---------------------------------------------------------------- stick figure
POSES = {
    'stand': dict(torso=0, hx=0, ua_b=6, fa_b=4, ua_f=-6, fa_f=-2, th_b=5, sh_b=5, th_f=-5, sh_f=-5),
    'slump': dict(torso=24, hx=10, ua_b=14, fa_b=10, ua_f=10, fa_f=8, th_b=4, sh_b=4, th_f=-4, sh_f=-4),
    'sit': dict(torso=-4, hx=0, ua_b=18, fa_b=70, ua_f=22, fa_f=75, th_b=92, sh_b=2, th_f=88, sh_f=-2, sit=True),
    'phone': dict(torso=10, hx=6, ua_b=8, fa_b=6, ua_f=25, fa_f=150, th_b=5, sh_b=5, th_f=-5, sh_f=-5),
    'windup': dict(torso=-10, hx=-4, ua_b=20, fa_b=15, ua_f=-130, fa_f=-160, th_b=-12, sh_b=-12, th_f=14, sh_f=8),
    'throw': dict(torso=16, hx=6, ua_b=-25, fa_b=-15, ua_f=105, fa_f=95, th_b=-18, sh_b=-10, th_f=20, sh_f=10),
    'catch': dict(torso=-6, hx=0, ua_b=10, fa_b=10, ua_f=140, fa_f=165, th_b=-8, sh_b=-8, th_f=10, sh_f=6),
    'shrug': dict(torso=0, hx=0, ua_b=-48, fa_b=-110, ua_f=48, fa_f=110, th_b=6, sh_b=6, th_f=-6, sh_f=-6),
    'hips': dict(torso=0, hx=0, ua_b=-38, fa_b=38, ua_f=38, fa_f=-38, th_b=10, sh_b=10, th_f=-10, sh_f=-10),
    'point': dict(torso=4, hx=2, ua_b=8, fa_b=6, ua_f=90, fa_f=88, th_b=6, sh_b=6, th_f=-6, sh_f=-6),
    'hit': dict(torso=-22, hx=-14, ua_b=-60, fa_b=-90, ua_f=-50, fa_f=-80, th_b=-14, sh_b=-14, th_f=12, sh_f=12),
    'kneel': dict(torso=20, hx=10, ua_b=10, fa_b=5, ua_f=15, fa_f=10, th_b=-10, sh_b=-95, th_f=80, sh_f=0),
}

def walk_pose(phase, amp=1.0):
    s = math.sin(phase)
    return dict(torso=6, hx=3, ua_b=-28 * s * amp, fa_b=-18 * s * amp + 10, ua_f=28 * s * amp, fa_f=18 * s * amp + 10,
                th_b=26 * s * amp, sh_b=26 * s * amp - 18 * max(0, -s), th_f=-26 * s * amp, sh_f=-26 * s * amp - 18 * max(0, s))

def mix_pose(a, b, t):
    a = POSES[a] if isinstance(a, str) else a
    b = POSES[b] if isinstance(b, str) else b
    t = ease_io(t)
    out = {k: lerp(a.get(k, 0), b.get(k, 0), t) for k in set(a) | set(b) if k != 'sit'}
    out['sit'] = (b if t > 0.5 else a).get('sit', False)
    return out

class Fig:
    S = 1.0
    def __init__(self, s=1.0):
        self.s = s
        self.head, self.torso, self.ua, self.fa, self.th, self.sh = 23 * s, 100 * s, 58 * s, 52 * s, 60 * s, 58 * s
        self.w = max(3, int(12 * s))

def draw_figure(d, x, pose, facing=1, s=1.0, floor=FLOOR, color=WHITE, seat_y=None, alpha=255, phone=None, accent=None):
    p = POSES[pose] if isinstance(pose, str) else pose
    f = Fig(s)
    def down(a, L, ox, oy):
        r = math.radians(a)
        return ox + math.sin(r) * L * facing, oy + math.cos(r) * L
    # leg extents to find hip height
    def leg_drop(th, sh):
        return math.cos(math.radians(th)) * f.th + math.cos(math.radians(sh)) * f.sh
    if p.get('sit') and seat_y is not None:
        hy = seat_y
    else:
        hy = floor - max(leg_drop(p['th_b'], p['sh_b']), leg_drop(p['th_f'], p['sh_f'])) - f.w / 2
    hx = x
    r = math.radians(p['torso'])
    nx, ny = hx + math.sin(r) * f.torso * facing, hy - math.cos(r) * f.torso
    col = color + (alpha,) if len(color) == 3 else color
    segs = []
    for th, sh in ((p['th_b'], p['sh_b']), (p['th_f'], p['sh_f'])):
        kx, ky = down(th, f.th, hx, hy)
        fx, fy = down(sh, f.sh, kx, ky)
        segs.append([(hx, hy), (kx, ky), (fx, fy)])
    sx, sy = hx + math.sin(r) * f.torso * 0.86 * facing, hy - math.cos(r) * f.torso * 0.86
    hand_f = None
    for ua, fa, front in ((p['ua_b'], p['fa_b'], False), (p['ua_f'], p['fa_f'], True)):
        ex, ey = down(ua, f.ua, sx, sy)
        wx, wy = down(fa, f.fa, ex, ey)
        segs.append([(sx, sy), (ex, ey), (wx, wy)])
        if front: hand_f = (wx, wy)
    segs.append([(hx, hy), (nx, ny)])
    for sg in segs:
        d.line(sg, fill=col, width=f.w, joint='curve')
        for (px, py) in (sg[0], sg[-1]):
            d.ellipse([px - f.w / 2, py - f.w / 2, px + f.w / 2, py + f.w / 2], fill=col)
    hcx = nx + math.sin(r) * (f.head + 6) * facing + p.get('hx', 0) * s * facing
    hcy = ny - math.cos(r) * (f.head + 6)
    d.ellipse([hcx - f.head, hcy - f.head, hcx + f.head, hcy + f.head], fill=col)
    if phone and hand_f:
        px, py = hand_f
        d.rounded_rectangle([px - 9 * s, py - 30 * s, px + 9 * s, py + 2 * s], radius=4, fill=phone + (alpha,))
    return dict(hand=hand_f, head=(hcx, hcy), hip=(hx, hy))

# ---------------------------------------------------------------- props
def couch(d, x, w=170, col=WHITE):
    seat = FLOOR - 70
    d.rounded_rectangle([x - w / 2, seat, x + w / 2, FLOOR - 18], radius=10, outline=col, width=5)
    d.rounded_rectangle([x - w / 2 + 10, seat - 70, x + w / 2 - 10, seat], radius=10, outline=col, width=5)
    d.rounded_rectangle([x - w / 2 - 18, seat - 30, x - w / 2 + 6, FLOOR - 18], radius=8, outline=col, width=5)
    d.rounded_rectangle([x + w / 2 - 6, seat - 30, x + w / 2 + 18, FLOOR - 18], radius=8, outline=col, width=5)
    d.line([(x - w / 2, FLOOR - 18), (x - w / 2, FLOOR)], fill=col, width=5)
    d.line([(x + w / 2, FLOOR - 18), (x + w / 2, FLOOR)], fill=col, width=5)
    return seat - 6

def door(d, x, glow=0.0, col=WHITE, light=None):
    top = FLOOR - 250
    if glow > 0:
        c = tuple(int(lerp(20, v, glow)) for v in (light or (235, 230, 215)))
        d.rectangle([x - 60, top, x + 60, FLOOR], fill=c)
        d.polygon([(x - 60, FLOOR), (x + 60, FLOOR), (x - 120, FLOOR + 60), (x - 260, FLOOR + 60)],
                  fill=tuple(int(v * 0.35 * glow) for v in (light or (235, 230, 215))))
    d.rectangle([x - 60, top, x + 60, FLOOR], outline=col, width=6)
    d.ellipse([x + 38, FLOOR - 130, x + 48, FLOOR - 120], fill=col)

def desk(d, x, col=WHITE, book_glow=0, accent=None):
    top = FLOOR - 105
    d.line([(x - 90, top), (x + 90, top)], fill=col, width=7)
    for xx in (x - 78, x + 78):
        d.line([(xx, top), (xx, FLOOR)], fill=col, width=6)
    # open book
    bc = accent if book_glow else col
    d.polygon([(x - 45, top - 6), (x, top - 14), (x, top - 40), (x - 45, top - 32)], outline=bc, width=4)
    d.polygon([(x + 45, top - 6), (x, top - 14), (x, top - 40), (x + 45, top - 32)], outline=bc, width=4)

def dumbbell(d, x, col=WHITE, y=None):
    y = y or FLOOR - 22
    d.line([(x - 45, y), (x + 45, y)], fill=col, width=8)
    for xx in (x - 45, x + 45):
        d.rounded_rectangle([xx - 12, y - 22, xx + 12, y + 22], radius=5, fill=col)

def checker_line(d, x, w=120, col=WHITE):
    sq = 10
    for i in range(int(w / sq)):
        for j in range(2):
            if (i + j) % 2 == 0:
                d.rectangle([x - w / 2 + i * sq, FLOOR + 4 + j * sq, x - w / 2 + (i + 1) * sq, FLOOR + 4 + (j + 1) * sq], fill=col)

def calendar(d, x, y, label, accent, scale=1.0):
    w, h = 110 * scale, 110 * scale
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=10, fill=(240, 240, 240))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 28 * scale], radius=10, fill=accent)
    d.rectangle([x - w / 2, y - h / 2 + 16 * scale, x + w / 2, y - h / 2 + 28 * scale], fill=accent)
    fnt = font(FONT_B, int(30 * scale))
    d.text((x, y + 12 * scale), label, font=fnt, fill=(20, 20, 20), anchor='mm')

def orb(d, x, y, r, col, trail=None):
    if trail:
        n = len(trail)
        for i, (tx, ty) in enumerate(trail):
            k = (i + 1) / n
            rr = r * (0.3 + 0.7 * k)
            d.ellipse([tx - rr, ty - rr, tx + rr, ty + rr], fill=col + (int(200 * k),))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 255))
    d.ellipse([x - r * 1.6, y - r * 1.6, x + r * 1.6, y + r * 1.6], outline=col + (255,), width=3)

def ring(d, cx, cy, R, prog, rot, col, accent, width=8, dots=6, t=0.0, gap=0.0):
    """prog 0..1 = arc drawn; gap = broken opening (deg)."""
    start = -90 + rot
    end = start + 360 * prog - gap
    if end > start:
        d.arc([cx - R, cy - R, cx + R, cy + R], start, end, fill=col, width=width)
    for i in range(dots):
        a = math.radians(start + (i / dots) * 360 * prog + t * 140)
        px, py = cx + math.cos(a) * R, cy + math.sin(a) * R
        if prog > i / dots:
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=accent)

# ---------------------------------------------------------------- text
_wcache = {}
def word_img(word, size, color, fpath=FONT_B):
    k = (word, size, color, fpath)
    if k not in _wcache:
        fnt = font(fpath, size)
        bb = fnt.getbbox(word)
        w, h = bb[2] - bb[0] + 8, size + int(size * 0.45)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4 - bb[0], int(size * 0.12)), word, font=fnt, fill=color + (255,))
        _wcache[k] = im
    return _wcache[k]

def parse(line):
    """'EVERY *LATER* IS' -> [(word, accent?)]; '~' joins as non-breaking space"""
    out = []
    for w in line.split(' '):
        if not w: continue
        acc = w.startswith('*') or w.endswith('*') and '*' in w
        acc = '*' in w
        out.append((w.replace('*', '').replace('~', ' '), acc))
    return out

class Text:
    """A block of lines; each word has an appear time."""
    def __init__(self, lines, t0, y, size=64, per_word=0.18, per_line=None, align='c', accent=None,
                 fpath=FONT_B, x=None, color=WHITE, lead=1.12, mode='word', t_out=None, dim_after=None):
        self.items = []
        self.size = size
        self.t_out = t_out
        t = t0
        space = int(size * 0.28)
        cy = y
        for li, line in enumerate(lines):
            words = parse(line)
            lsz = size
            while True:
                sp = int(lsz * 0.28)
                imgs = [word_img(w, lsz, accent if a else color, fpath) for w, a in words]
                tw = sum(i.width for i in imgs) + sp * (len(imgs) - 1)
                if tw <= W - 70 or lsz < 20: break
                lsz = int(lsz * (W - 70) / tw) - 1
            space = sp
            if align == 'c':
                cx = (W - tw) / 2 if x is None else x - tw / 2
            else:
                cx = x if x is not None else 56
            for wi, im in enumerate(imgs):
                self.items.append([im, cx, cy, t])
                cx += im.width + space
                if mode == 'word':
                    t += per_word
            if mode == 'line':
                t += per_line if per_line is not None else per_word * 3
            cy += int(size * lead)
        self.end = t
        self.dim_after = dim_after

    def draw(self, img, t, alpha=1.0):
        for im, x, y, ta in self.items:
            if t < ta: continue
            k = clamp((t - ta) / 0.14)
            a = clamp((t - ta) / 0.06) * alpha
            if self.t_out is not None:
                a *= 1 - clamp((t - self.t_out) / 0.2)
            if self.dim_after is not None and t > self.dim_after:
                a *= lerp(1, 0.35, clamp((t - self.dim_after) / 0.3))
            if a <= 0.01: continue
            sc = 1 + 0.45 * (1 - ease_out(k))
            w0 = im
            if sc != 1:
                w0 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
            if a < 1:
                w0 = w0.copy(); w0.putalpha(w0.getchannel('A').point(lambda v: int(v * a)))
            ox = x - (w0.width - im.width) / 2
            oy = y - (w0.height - im.height) / 2
            img.alpha_composite(w0, (int(ox), int(oy)))

def text_bbox(lines, y, size, lead=1.12, align='c'):
    pass

# ---------------------------------------------------------------- audio synth
SR = 44100
def synth(events, dur, seed=1, bpm=96, pulse_from=0.0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    t = np.arange(n) / SR
    # dark drone bed
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)
    bed = (np.sin(2 * np.pi * 55 * t) * 0.10 + np.sin(2 * np.pi * 82.4 * t) * 0.05 + np.sin(2 * np.pi * 110.3 * t) * 0.03) * lfo
    noise = rng.normal(0, 1, n).astype(np.float32)
    k = np.ones(400, np.float32) / 400
    bed += np.convolve(noise, k, mode='same') * 0.6
    out += bed.astype(np.float32)
    # pulse (soft kick + tick)
    beat = 60.0 / bpm
    tb = pulse_from
    while tb < dur - 0.2:
        add_kick(out, tb, 0.35); tb += beat
    for ev in events:
        kind, te = ev[0], ev[1]
        if kind == 'slam': add_kick(out, te, 0.9); add_noise_hit(out, te, rng, 0.25, 0.08)
        elif kind == 'boom': add_boom(out, te, 1.0)
        elif kind == 'pop': add_blip(out, te, 0.22)
        elif kind == 'whoosh': add_whoosh(out, te, rng, 0.35)
        elif kind == 'glitch': add_glitch(out, te, rng, 0.25)
        elif kind == 'riser': add_riser(out, te, ev[2], rng, 0.3)
        elif kind == 'tick': add_blip(out, te, 0.18, f=2600, d=0.02)
    # duck end
    out *= np.clip((dur - t) / 0.6, 0, 1)
    out /= max(1e-6, np.abs(out).max()) / 0.89
    return out

def _place(out, start, sig):
    i = int(start * SR)
    if i >= len(out): return
    j = min(len(out), i + len(sig))
    out[i:j] += sig[:j - i]

def add_kick(out, t0, g):
    d = 0.35; tt = np.arange(int(d * SR)) / SR
    f = 45 + 90 * np.exp(-tt * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    _place(out, t0, (np.sin(ph) * np.exp(-tt * 9) * g).astype(np.float32))

def add_boom(out, t0, g):
    d = 1.4; tt = np.arange(int(d * SR)) / SR
    f = 32 + 120 * np.exp(-tt * 10)
    ph = 2 * np.pi * np.cumsum(f) / SR
    _place(out, t0, (np.tanh(2.2 * np.sin(ph)) * np.exp(-tt * 2.6) * g).astype(np.float32))

def add_noise_hit(out, t0, rng, g, d):
    tt = np.arange(int(d * SR)) / SR
    _place(out, t0, (rng.normal(0, 1, len(tt)) * np.exp(-tt * 40) * g).astype(np.float32))

def add_blip(out, t0, g, f=1500, d=0.04):
    tt = np.arange(int(d * SR)) / SR
    _place(out, t0, (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 90) * g).astype(np.float32))

def add_whoosh(out, t0, rng, g, d=0.45):
    n = int(d * SR); tt = np.arange(n) / SR
    nz = rng.normal(0, 1, n).astype(np.float32)
    lp = np.convolve(nz, np.ones(12) / 12, mode='same') - np.convolve(nz, np.ones(60) / 60, mode='same')
    env = np.sin(np.pi * tt / d) ** 2
    _place(out, t0 - d * 0.5, (lp * env * g * 2.2).astype(np.float32))

def add_glitch(out, t0, rng, g, d=0.14):
    n = int(d * SR)
    hold = rng.integers(40, 200)
    vals = rng.normal(0, 1, n // hold + 2)
    sig = np.repeat(vals, hold)[:n] * g
    sig *= (np.arange(n) % 900 < 600)
    _place(out, t0, sig.astype(np.float32))

def add_riser(out, t0, d, rng, g):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 200 + 900 * (tt / d) ** 2
    ph = 2 * np.pi * np.cumsum(f) / SR
    nz = np.convolve(rng.normal(0, 1, n), np.ones(8) / 8, mode='same')
    env = (tt / d) ** 2
    _place(out, t0, ((np.sin(ph) * 0.4 + nz * 0.6) * env * g).astype(np.float32))

def write_wav(path, sig):
    s = np.clip(sig, -1, 1)
    st = np.stack([s, s], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- video
class Video:
    def __init__(self, name, accent, dur, base=(9, 9, 11), bpm=96, seed=1):
        self.name, self.accent, self.dur = name, hexrgb(accent) if isinstance(accent, str) else accent, dur
        self.bgs = make_backgrounds(self.accent, base)
        self.scenes = []   # (t0, t1, bgkey, fn)
        self.events = []   # audio
        self.fx = []       # (kind, t, dur, amt)
        self.bpm, self.seed = bpm, seed

    def scene(self, t0, t1, bg='spot'):
        def deco(fn):
            self.scenes.append((t0, t1, bg, fn)); return fn
        return deco

    def sfx(self, kind, t, *a):
        self.events.append((kind, t) + a)

    def shake(self, t, d=0.35, amt=14): self.fx.append(('shake', t, d, amt))
    def glitch(self, t, d=0.16, amt=1.0): self.fx.append(('glitch', t, d, amt))
    def flash(self, t, d=0.25, amt=0.6): self.fx.append(('flash', t, d, amt))

    def slam(self, t, big=False):
        self.sfx('boom' if big else 'slam', t); self.shake(t, 0.3, 18 if big else 9); self.glitch(t, 0.12)

    def render_frame(self, fi):
        t = fi / FPS
        sc = None
        for s in self.scenes:
            if s[0] <= t < s[1]: sc = s; break
        if sc is None: sc = self.scenes[-1]
        t0, t1, bgk, fn = sc
        lt = t - t0
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        txt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ctx = dict(t=t, lt=lt, dur=t1 - t0, glow=glow, gd=ImageDraw.Draw(glow), txt=txt, td=ImageDraw.Draw(txt),
                   accent=self.accent, bgk=bgk, extra=None)
        fn(ctx)
        base = self.bgs[ctx['bgk']].copy()
        if ctx.get('bg_tint'):
            base = base * (1 - ctx['bg_tint'][1]) + np.array(ctx['bg_tint'][0], np.float32) * ctx['bg_tint'][1]
        if ctx.get('bg_dim') is not None:
            base *= ctx['bg_dim']
        g = np.asarray(glow, np.float32)
        small = glow.resize((W // 2, H // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7))
        bl = np.asarray(small.resize((W, H), Image.BILINEAR), np.float32)
        a = g[..., 3:4] / 255.0
        frame = base * (1 - a) + g[..., :3] * a
        frame += bl[..., :3] * (bl[..., 3:4] / 255.0) * 0.9
        tx = np.asarray(txt, np.float32)
        ta = tx[..., 3:4] / 255.0
        frame = frame * (1 - ta) + tx[..., :3] * ta
        # fx
        sx = sy = 0
        for kind, ft, fd, amt in self.fx:
            if not (ft <= t < ft + fd): continue
            k = 1 - (t - ft) / fd
            if kind == 'shake':
                rnd = random.Random(fi * 7 + int(ft * 100))
                sx += int(rnd.uniform(-1, 1) * amt * k); sy += int(rnd.uniform(-1, 1) * amt * k)
            elif kind == 'flash':
                frame = frame + (255 - frame) * amt * k
            elif kind == 'glitch':
                rnd = random.Random(fi * 13)
                off = int(10 * amt * k) + 2
                frame[..., 0] = np.roll(frame[..., 0], off, axis=1)
                frame[..., 2] = np.roll(frame[..., 2], -off, axis=1)
                for _ in range(4):
                    y0 = rnd.randint(0, H - 60); hh = rnd.randint(8, 50)
                    frame[y0:y0 + hh] = np.roll(frame[y0:y0 + hh], rnd.randint(-40, 40), axis=1)
        if ctx.get('fade') is not None:
            frame = frame * ctx['fade']
        if sx or sy:
            frame = np.roll(frame, (sy, sx), axis=(0, 1))
        frame += grain_frames()[fi % 6]
        return np.clip(frame, 0, 255).astype(np.uint8)

    def render(self, outdir, preview_times=None):
        os.makedirs(outdir, exist_ok=True)
        nf = int(self.dur * FPS)
        silent = os.path.join(outdir, self.name + '_v.mp4')
        wav = os.path.join(outdir, self.name + '.wav')
        final = os.path.join(outdir, self.name + '.mp4')
        if preview_times:
            ims = [Image.fromarray(self.render_frame(int(pt * FPS))).resize((240, 427)) for pt in preview_times]
            cols = 6; rows = math.ceil(len(ims) / cols)
            sheet = Image.new('RGB', (240 * cols, 427 * rows))
            for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 240, (i // cols) * 427))
            sheet.save(os.path.join(outdir, self.name + '_preview.jpg'), quality=85)
            return
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', silent],
                             stdin=subprocess.PIPE)
        for fi in range(nf):
            p.stdin.write(self.render_frame(fi).tobytes())
        p.stdin.close(); p.wait()
        write_wav(wav, synth(self.events, self.dur, self.seed, self.bpm, pulse_from=getattr(self, 'pulse_from', 3.0)))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart', final], check=True)
        os.remove(silent); os.remove(wav)
        return final
