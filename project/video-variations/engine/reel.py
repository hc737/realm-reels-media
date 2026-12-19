"""Data-driven reel builder on top of engine/common."""
import math, random
from common import *

# ---------------- visual atoms: each returns fn(c, lt, A)
def fig(pose='stand', x=360, facing=1, **kw):
    def f(c, lt, A):
        p = pose(lt) if callable(pose) else pose
        draw_figure(c['gd'], x(lt) if callable(x) else x, p, facing=facing,
                    phone=A if (p == 'phone') else None, **kw)
    return f

def mix(a, b, t0, d=0.35):
    return lambda lt: mix_pose(a, b, (lt - t0) / d)

def walk(x0, speed=60, step=7):
    return fig(lambda lt: walk_pose(lt * step), lambda lt: x0 + lt * speed)

def sit(x=330, dim=False):
    def f(c, lt, A):
        col = (120, 120, 120, 255) if dim else WHITE + (255,)
        seat = couch(c['gd'], x, col=col)
        draw_figure(c['gd'], x - 25, 'sit', seat_y=seat)
    return f

def sofa(x, dim=True):
    return lambda c, lt, A: couch(c['gd'], x, col=(110, 110, 110, 255) if dim else WHITE + (255,))

def p_desk(x, dim=False):
    return lambda c, lt, A: desk(c['gd'], x, (110, 110, 110, 255) if dim else WHITE + (255,))

def p_door(x, glow=0.0, dim=False):
    def f(c, lt, A):
        g = glow(lt) if callable(glow) else glow
        door(c['gd'], x, glow=g, col=(110, 110, 110, 255) if dim else WHITE + (255,))
    return f

def p_dumbbell(x, dim=False):
    return lambda c, lt, A: dumbbell(c['gd'], x, (110, 110, 110, 255) if dim else WHITE + (255,))

def p_check(x, dim=False):
    return lambda c, lt, A: checker_line(c['gd'], x, col=(110, 110, 110, 255) if dim else WHITE + (255,))

def ghost(x, alpha=0.7, pose='hips', facing=-1):
    def f(c, lt, A):
        gc = tuple(int(0.55 * a + 0.45 * 255) for a in A)
        fl = 0.75 + 0.25 * math.sin(c['t'] * 31)
        a = alpha(lt) if callable(alpha) else alpha
        draw_figure(c['gd'], x, pose, facing=facing, color=gc, alpha=int(255 * a * fl))
    return f

def phone_glow(x=330):
    def f(c, lt, A):
        info = draw_figure(c['gd'], x, 'phone', phone=A)
        hx, hy = info['hand']; R = 26 + 5 * math.sin(lt * 12)
        c['gd'].ellipse([hx - R, hy - R, hx + R, hy + R], fill=A + (70,))
    return f

def floaters(x, y, ch, n=5):
    def f(c, lt, A):
        for i in range(n):
            k = (lt * 0.8 + i / n) % 1
            c['td'].text((x + 60 * math.sin(i * 2.4 + lt), y - k * 220), ch, font=font(FONT_B, 42),
                         fill=A + (int(255 * (1 - k)),), anchor='mm')
    return f

def orbit(cx=360, cy=900, r0=290, shrink=150, dur=3.0):
    def f(c, lt, A):
        def pos(t):
            k = clamp(t / dur); ang = t * (2.2 + 4 * k)
            return cx + math.cos(ang) * (r0 - shrink * k), cy + math.sin(ang) * (70 - 30 * k)
        path_orb(c, pos, lt, A, r=11, n=12)
    return f

def pulse_ring(x=360, y=930, R=140):
    def f(c, lt, A):
        r = R + 10 * math.sin(lt * 4)
        c['gd'].ellipse([x - r, y - r, x + r, y + r], outline=A + (90,), width=3)
    return f

def clock(x=540, y=640, R=70, speed=6.0):
    def f(c, lt, A):
        gd = c['gd']
        gd.ellipse([x - R, y - R, x + R, y + R], outline=WHITE + (255,), width=6)
        for i in range(12):
            a = i * math.pi / 6
            gd.line([(x + math.cos(a) * R * 0.8, y + math.sin(a) * R * 0.8), (x + math.cos(a) * R * 0.92, y + math.sin(a) * R * 0.92)], fill=WHITE + (255,), width=3)
        a = lt * speed - math.pi / 2
        gd.line([(x, y), (x + math.cos(a) * R * 0.75, y + math.sin(a) * R * 0.75)], fill=A + (255,), width=5)
        a2 = lt * speed / 12 - math.pi / 2
        gd.line([(x, y), (x + math.cos(a2) * R * 0.5, y + math.sin(a2) * R * 0.5)], fill=WHITE + (255,), width=6)
    return f

def bars(x0, vals, t0=0.3, step=0.35, maxh=330, w=70, gap=26, labels=None):
    """growing bars; vals 0..1"""
    def f(c, lt, A):
        for i, v in enumerate(vals):
            k = ease_out((lt - t0 - i * step) / 0.4)
            if k <= 0: continue
            x = x0 + i * (w + gap); h = maxh * v * k
            col = A if i == len(vals) - 1 else (200, 200, 200)
            c['gd'].rectangle([x, FLOOR - h, x + w, FLOOR], fill=col + (255,))
            if labels:
                c['td'].text((x + w / 2, FLOOR - h - 24), labels[i], font=font(FONT_B, 28), fill=col + (255,), anchor='mm')
    return f

def tag(text_fn, dx=40, dy=-150, x=360):
    def f(c, lt, A):
        info = draw_figure(c['gd'], x, 'stand')
        hx, hy = info['head']
        x0, y0 = hx + dx, hy + dy
        c['gd'].rounded_rectangle([x0, y0, x0 + 170, y0 + 56], radius=10, outline=A + (255,), width=4)
        c['td'].text((x0 + 85, y0 + 28), text_fn(lt), font=font(FONT_B, 30), fill=A + (255,), anchor='mm')
        c['gd'].line([(x0, y0 + 28), (hx + 10, hy - 20)], fill=(200, 200, 200, 255), width=2)
    return f

# ---------------- spec helpers
def L(t, text, size=64):
    return (t, text, size)

def _texts(v, lines, y0=170, slam=True, t_abs=0.0):
    out = []
    y = y0
    for t, text, size in lines:
        if text.startswith('@'):
            y = int(text[1:]); continue
        out.append(T([text], t, y, size, accent=v.accent))
        if slam:
            big = size >= 100 and '*' in text
            v.slam(t_abs + t, big)
            if big and size >= 150: v.glitch(t_abs + t, 0.3, 1.3)
        y += int(size * 1.15)
    return out

class Reel:
    def __init__(self, name, accent, base=(9, 9, 11), bpm=98, seed=1):
        self.name, self.accent, self.base, self.bpm, self.seed = name, accent, base, bpm, seed
        self.items = []   # (kind, dur, data)
    def text(self, dur, lines, vis=(), bg='spot', fx=()):
        self.items.append(('text', dur, dict(lines=lines, vis=vis, bg=bg, fx=fx))); return self
    def swap(self, dur, wa, wb, ts, before, after, size=92):
        self.items.append(('swap', dur, dict(wa=wa, wb=wb, ts=ts, before=before, after=after, size=size))); return self
    def ring(self, dur, lines, labels, fig_x=140, prog=None, gap_at=None, pose='point', sub=None):
        self.items.append(('ring', dur, dict(lines=lines, labels=labels, fig_x=fig_x, prog=prog, gap_at=gap_at, pose=pose, sub=sub))); return self
    def grid(self, dur, lines, rows, cols, dead, t_dead, source=None, y0=640):
        self.items.append(('grid', dur, dict(lines=lines, rows=rows, cols=cols, dead=dead, t_dead=t_dead, source=source, y0=y0))); return self
    def cta(self, dur, lines, vis=()):
        self.items.append(('cta', dur, dict(lines=lines, vis=vis))); return self

    def vo_script(self):
        out = []; t = 0.0
        for kind, dur, d in self.items:
            if kind == 'swap':
                out.append((t, f"{d['wa'].title()}… {d['wb'].lower()}"))
            else:
                ls = d['lines']
                txt = ' '.join(x[1].replace('*', '').replace('~', ' ') for x in ls if not x[1].startswith('@'))
                if kind == 'ring' and d.get('sub'): txt += ' ' + d['sub']
                out.append((t, txt.capitalize() if txt.isupper() else txt))
            t += dur
        return out

    def build(self):
        total = sum(i[1] for i in self.items)
        v = Video(self.name, self.accent, total, base=self.base, bpm=self.bpm, seed=self.seed)
        v.pulse_from = self.items[0][1]
        A = v.accent
        t0 = 0.0
        for idx, (kind, dur, d) in enumerate(self.items):
            t1 = t0 + dur
            if idx > 0: v.sfx('whoosh', t0)
            if kind == 'text':
                tx = _texts(v, d['lines'], t_abs=t0)
                for f in d['fx']: f(v, t0)
                if idx == 0: v.sfx('riser', max(0.5, dur - 1.3), 1.2)
                def mk(tx=tx, d=d):
                    def fn(c):
                        lt = c['lt']; floor_line(c)
                        for vis in d['vis']: vis(c, lt, A)
                        for t_ in tx: t_.draw(c['txt'], lt)
                    return fn
                v.scenes.append((t0, t1, d['bg'], mk()))
            elif kind == 'swap':
                wrap = lambda fs: (lambda c: [floor_line(c)] + [f(c, c['lt'], A) for f in fs])
                swap_scene(v, t0, t1, d['wa'], d['wb'], t0 + d['ts'], wrap(d['before']), wrap(d['after']), size=d['size'])
            elif kind == 'ring':
                tx = _texts(v, d['lines'], t_abs=t0)
                labs = d['labels']  # list of (t, label)
                for t, _ in labs[1:]: v.sfx('tick', t0 + t); v.shake(t0 + t, 0.15, 5)
                sub = T([d['sub']], labs[-1][0], 1150, 34) if d['sub'] else None
                def mk(tx=tx, d=d, labs=labs, sub=sub):
                    def fn(c):
                        lt = c['lt']; floor_line(c)
                        li = 0
                        for i, (t, _) in enumerate(labs):
                            if lt >= t: li = i
                        prog = d['prog'](lt) if d['prog'] else clamp(0.15 + 0.85 * (li + 1) / len(labs))
                        gap = 0
                        if d['gap_at'] is not None and lt > d['gap_at']:
                            gap = 160 * ease_out((lt - d['gap_at']) / 0.6)
                        ring_counter(c, 480, 790, 160, prog, None, labs[li][1], A, rot=lt * 35, gap=gap)
                        pose = d['pose'](lt) if callable(d['pose']) else d['pose']
                        draw_figure(c['gd'], d['fig_x'], pose)
                        for t_ in tx: t_.draw(c['txt'], lt)
                        if sub: sub.draw(c['txt'], lt)
                    return fn
                v.scenes.append((t0, t1, 'radial', mk()))
            elif kind == 'grid':
                tx = _texts(v, d['lines'], t_abs=t0)
                v.glitch(t0 + d['t_dead'], 0.3, 1.2)
                n = d['rows'] * d['cols']
                rnd = random.Random(idx); ids = list(range(n)); rnd.shuffle(ids)
                dead = set(ids[:d['dead']])
                def mk(tx=tx, d=d, dead=dead, n=n):
                    def fn(c):
                        lt = c['lt']
                        k = clamp((lt - d['t_dead']) / 0.35)
                        alive = [1 - k if i in dead else 1.0 for i in range(n)]
                        dx = min(105, 560 / max(1, d['cols'] - 1)) if d['cols'] > 1 else 0
                        x0 = W / 2 - dx * (d['cols'] - 1) / 2
                        mini_grid(c, d['rows'], d['cols'], d['y0'], x0, dx, 125, alive, A, s=0.36 if d['rows'] > 1 else 0.6)
                        for t_ in tx: t_.draw(c['txt'], lt)
                        if d['source']:
                            c['td'].text((W / 2, 1210), d['source'], font=font(FONT_M, 17), fill=(130, 130, 130, 255), anchor='mm')
                    return fn
                v.scenes.append((t0, t1, 'radial', mk()))
            elif kind == 'cta':
                vis = d['vis']
                cta(v, t0, t1, d['lines'], (lambda c, vis=vis: [f(c, c['lt'], A) for f in vis]) if vis else None)
            t0 = t1
        return v
