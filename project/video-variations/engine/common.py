import math
from engine import *

def T(lines, t0, y, size=72, **kw):
    kw.setdefault('mode', 'line'); kw.setdefault('per_line', 0.35)
    return Text(lines, t0, y, size, **kw)

def swap_scene(v, t0, t1, wa, wb, ts, before, after, y=230, size=92):
    """Word A shown, struck through at ts, word B slams in accent below."""
    acc = v.accent
    ta = Text([wa], 0.0, y, size, mode='line')
    tb = Text(['*' + wb + '*'], ts - t0, y + int(size * 1.05), size, mode='line', accent=acc)
    imw = sum(i[0].width for i in ta.items) + int(size * 0.28) * (len(ta.items) - 1)
    v.slam(t0 + 0.02); v.sfx('whoosh', t0)
    v.slam(ts, big=True); v.sfx('glitch', ts)

    @v.scene(t0, t1)
    def _(c):
        lt = c['lt']; sw = ts - t0
        if lt < sw: before(c)
        else: after(c)
        ta.draw(c['txt'], lt, alpha=1.0 if lt < sw else 0.55)
        if lt >= sw:
            k = ease_out((lt - sw) / 0.14)
            x0 = (W - imw) / 2 - 10
            yy = y + size * 0.62
            c['td'].line([(x0, yy), (x0 + (imw + 20) * k, yy)], fill=acc + (255,), width=max(6, size // 11))
            tb.draw(c['txt'], lt)
            # burst ring
            rk = clamp((lt - sw) / 0.5)
            if rk < 1:
                R = 40 + 160 * ease_out(rk)
                cy = y + size * 1.05 + size * 0.6
                c['gd'].ellipse([W / 2 - R, cy - R, W / 2 + R, cy + R], outline=acc + (int(255 * (1 - rk)),), width=4)

def ring_counter(c, cx, cy, R, prog, years, label, acc, rot=0, gap=0):
    ring(c['gd'], cx, cy, R, prog, rot, WHITE + (255,), acc + (255,), width=9, dots=8, t=c['t'], gap=gap)
    # ring stand
    c['gd'].line([(cx + R * 0.55, cy + R * 0.83), (cx + R * 0.55, FLOOR)], fill=(200, 200, 200, 255), width=4)
    c['gd'].line([(cx - R * 0.25, cy + R * 0.97), (cx - R * 0.25, FLOOR)], fill=(200, 200, 200, 255), width=4)
    if label:
        c['td'].text((cx, cy), label, font=font(FONT_B, int(R * 0.42)), fill=WHITE + (255,), anchor='mm')

def floor_line(c, alpha=200):
    c['gd'].line([(0, FLOOR + 1), (W, FLOOR + 1)], fill=(220, 220, 220, alpha), width=3)

def path_orb(c, fn, t, acc, r=10, n=10, dt=0.025):
    trail = [fn(t - dt * (n - i)) for i in range(n)]
    x, y = fn(t)
    orb(c['gd'], x, y, r, acc, trail)
    return x, y

def mini_grid(c, rows, cols, y0, x0, dx, dy, alive, acc, s=0.32, fade_col=(70, 70, 70)):
    i = 0
    for r in range(rows):
        for q in range(cols):
            a = alive[i] if i < len(alive) else 1.0
            col = tuple(int(lerp(fade_col[j], 245, a)) for j in range(3))
            draw_figure(c['gd'], x0 + q * dx, 'stand' if a > 0.5 else 'slump', s=s, floor=y0 + r * dy, color=col)
            i += 1

def cta(v, t0, t1, lines, pose_fn=None):
    tx = Text(lines, 0.15, 470, 64, mode='line', per_line=0.3, accent=v.accent)
    v.sfx('whoosh', t0); v.sfx('slam', t0 + 0.15)

    @v.scene(t0, t1)
    def _(c):
        lt = c['lt']
        floor_line(c)
        if pose_fn: pose_fn(c)
        tx.draw(c['txt'], lt)
        c['fade'] = 1 - 0.85 * clamp((lt - (t1 - t0 - 0.6)) / 0.6)
