import sys, math, random
sys.path.insert(0, '/tmp/story')
from story import *
from scripts import R
GREEN = (60, 220, 120); GREY = (120, 120, 120)

# ---------------------------------------------------------- props
def lying(gd, x, y, col=WHITE):
    """figure lying in bed under blanket: head + blanket lump"""
    gd.ellipse([x - 23, y - 46, x + 23, y], fill=col + (255,))
def bed(gd, x=360, y=FLOOR - 60, w=360, col=WHITE, blanket=1.0, A=None):
    gd.rounded_rectangle([x - w / 2, y, x + w / 2, y + 30], radius=8, outline=col + (255,), width=5)
    gd.line([(x - w / 2 + 10, y + 30), (x - w / 2 + 10, FLOOR)], fill=col + (255,), width=5)
    gd.line([(x + w / 2 - 10, y + 30), (x + w / 2 - 10, FLOOR)], fill=col + (255,), width=5)
    gd.rounded_rectangle([x - w / 2 - 6, y - 90, x - w / 2 + 10, FLOOR], radius=6, outline=col + (255,), width=5)
    gd.rounded_rectangle([x - w / 2 + 18, y - 34, x - w / 2 + 90, y - 4], radius=12, outline=col + (255,), width=4)

def crown(gd, x, y, A, s=1.0):
    pts = [(x - 30 * s, y), (x - 30 * s, y - 30 * s), (x - 15 * s, y - 14 * s), (x, y - 36 * s), (x + 15 * s, y - 14 * s), (x + 30 * s, y - 30 * s), (x + 30 * s, y)]
    gd.polygon(pts, fill=A + (255,))

def window(gd, x, y, sunk, A):
    gd.rectangle([x - 70, y - 90, x + 70, y + 90], outline=WHITE + (255,), width=5)
    gd.line([(x, y - 90), (x, y + 90)], fill=WHITE + (255,), width=3); gd.line([(x - 70, y), (x + 70, y)], fill=WHITE + (255,), width=3)
    sy = y + 80 - 120 * sunk
    gd.ellipse([x - 26, sy - 26, x + 26, sy + 26], outline=A + (255,), width=5)

def ship(gd, x, t, A, s=1.0, col=WHITE):
    rock = math.sin(t * 1.6) * 4
    y = FLOOR - 10 + rock
    gd.polygon([(x - 230 * s, y - 70 * s), (x + 230 * s, y - 70 * s), (x + 170 * s, y), (x - 170 * s, y)], outline=col + (255,), width=5)
    gd.line([(x + 120 * s, y - 70 * s), (x + 120 * s, y - 330 * s)], fill=col + (255,), width=5)
    gd.polygon([(x + 126 * s, y - 320 * s), (x + 126 * s, y - 120 * s), (x + 220 * s, y - 130 * s)], outline=col + (255,), width=4)
    return y - 70 * s

def waves(gd, t, A, y=FLOOR + 30):
    for k in range(3):
        pts = [(xx, y + k * 34 + 8 * math.sin(xx / 45 + t * 2 + k)) for xx in range(-20, W + 20, 12)]
        gd.line(pts, fill=(90, 110, 140, 200 - 50 * k), width=4)

def mini_ship(gd, x, y, A):
    gd.polygon([(x - 40, y - 14), (x + 40, y - 14), (x + 28, y), (x - 28, y)], fill=WHITE + (255,))
    gd.line([(x, y - 14), (x, y - 70)], fill=WHITE + (255,), width=3)
    gd.polygon([(x + 3, y - 66), (x + 3, y - 22), (x + 34, y - 24)], fill=A + (255,))

def price_tag(c, x, y, txt, A, swing, struck=0.0):
    gd, td = c['gd'], c['td']
    ang = math.sin(swing) * 0.15
    gd.line([(x, y - 70), (x + math.sin(ang) * 40, y)], fill=(200, 200, 200, 255), width=3)
    x2 = x + math.sin(ang) * 40
    gd.rounded_rectangle([x2 - 62, y, x2 + 62, y + 70], radius=10, outline=A + (255,), width=5)
    td.text((x2, y + 36), txt, font=font(FONT_B, 46), fill=A + (255,), anchor='mm')
    if struck > 0:
        gd.line([(x2 - 70, y + 36), (x2 - 70 + 140 * struck, y + 36)], fill=WHITE + (255,), width=7)

def laurel(gd, hx, hy, A):
    gd.arc([hx - 34, hy - 34, hx + 34, hy + 34], 150, 390, fill=A + (255,), width=6)

def rope(gd, info):
    hx, hy = info['hip']
    for k in range(3):
        yy = hy - 30 - k * 22
        gd.line([(hx - 22, yy), (hx + 22, yy - 6)], fill=(190, 160, 110, 255), width=5)

def label_sign(c, x, y, txt, col=WHITE, size=26):
    w = font(FONT_B, size).getlength(txt) + 26
    c['gd'].rounded_rectangle([x - w / 2, y - 22, x + w / 2, y + 22], radius=6, outline=col + (255,), width=3)
    c['td'].text((x, y), txt, font=font(FONT_B, size), fill=col + (255,), anchor='mm')

def bucket(gd, x, A, level, leaks, patches, t, labels=None, td=None):
    top, bot = FLOOR - 300, FLOOR - 4
    wt, wb = 150, 110
    # water
    lvl = bot - (bot - top - 20) * level
    if level > 0.01:
        wl = wb + (wt - wb) * (bot - lvl) / (bot - top)
        gd.polygon([(x - wl, lvl), (x + wl, lvl), (x + wb, bot), (x - wb, bot)], fill=A + (150,))
    gd.line([(x - wt, top), (x - wb, bot), (x + wb, bot), (x + wt, top)], fill=WHITE + (255,), width=7, joint='curve')
    gd.ellipse([x - wt, top - 16, x + wt, top + 16], outline=WHITE + (255,), width=5)
    # holes: (side, frac height)
    holes = [(1, 0.12), (-1, 0.2), (1, 0.3)]
    for i, (sd, fh) in enumerate(holes):
        if i >= leaks: break
        hy = bot - (bot - top) * fh
        hw = wb + (wt - wb) * fh
        hx = x + sd * hw
        if i < patches:
            gd.rectangle([hx - 16, hy - 16, hx + 16, hy + 16], fill=(230, 230, 230, 255)); continue
        if lvl < hy + 4:
            for k in range(14):
                ph = (t * 1.6 + k / 14) % 1
                px = hx + sd * (ph * 150); py = hy + (ph ** 2) * 260
                if py < FLOOR: gd.ellipse([px - 6, py - 6, px + 6, py + 6], fill=A + (int(230 * (1 - ph * 0.6)),))
        if labels and i < len(labels) and labels[i] and td is not None:
            lx = 590; ly = 640 + i * 52
            w = font(FONT_B, 26).getlength(labels[i]) + 22
            lx = min(lx, W - 20 - w / 2)
            gd.line([(hx, hy), (lx - w / 2, ly)], fill=A + (160,), width=2)
            gd.rounded_rectangle([lx - w / 2, ly - 20, lx + w / 2, ly + 20], radius=6, fill=(15, 15, 15, 230), outline=A + (255,), width=3)
            td.text((lx, ly), labels[i], font=font(FONT_B, 26), fill=WHITE + (255,), anchor='mm')
    return top

def pour(gd, x, y, t, A, n=16):
    for k in range(n):
        ph = (t * 2.2 + k / n) % 1
        gd.ellipse([x - 7 + math.sin(k) * 4, y + ph * 220 - 7, x + 7 + math.sin(k) * 4, y + ph * 220 + 7], fill=A + (220,))

# ---------------------------------------------------------- 29
def s29(st, c, t, tag, blt, A):
    gd = c['gd']
    if tag in ('c0', 'c28', 'c1460', 'c73000', 'c8y', 'hand'):
        seat = couch(gd, 360)
        info = draw_figure(gd, 335, 'phone', seat_y=seat, phone=A) if False else None
        draw_figure(gd, 335, mix_pose('sit', 'phone', 1.0), seat_y=seat, phone=A)
        hx, hy = 365, seat - 120
        R_ = 30 + 6 * math.sin(t * 9); gd.ellipse([hx - R_, hy - R_, hx + R_, hy + R_], fill=A + (60,))
        if tag == 'hand':
            floaters(470, 820, '15m', n=4)(c, blt, A)
    elif tag == 'calm':
        seat = couch(gd, 360)
        draw_figure(gd, 335, mix_pose('phone', 'sit', blt / 0.6), seat_y=seat, phone=A)
    elif tag in ('cut', 'back'):
        seat = couch(gd, 300, col=(120, 120, 120, 255))
        draw_figure(gd, 430, mix_pose('sit', 'stand', blt / 0.5) if tag == 'cut' else 'hips')
        gd.rounded_rectangle([520, FLOOR - 12, 568, FLOOR - 2], radius=3, fill=(150, 150, 150, 255))
    else:
        desk(gd, 460); draw_figure(gd, 300, 'point' if tag == 'end' else 'stand')
        gd.rounded_rectangle([590, FLOOR - 12, 638, FLOOR - 2], radius=3, fill=(150, 150, 150, 255))

def k29(st, c, t, tag, blt, A):
    b = st.bt
    if t < b('c28'): big_counter(c, fmt(t * 0.6 * 4) + 'h', 'ON YOUR PHONE', A)  # ticking from frame 1
    elif t < b('c1460'): big_counter(c, fmt(roll(t, b('c28'), 0, 28)), 'HOURS / WEEK', A)
    elif t < b('c73000'): big_counter(c, fmt(roll(t, b('c1460'), 28, 1460)), 'HOURS / YEAR', A)
    elif t < b('c8y'): big_counter(c, fmt(roll(t, b('c73000'), 1460, 73000, 1.2)), 'HOURS / 50 YEARS', A)
    elif t < b('cut'): big_counter(c, '8 YEARS', 'OF YOUR LIFE', A, col=A)
    elif t < b('back'): big_counter(c, f"{roll(t, b('cut'), 8, 6, 1.0):.0f} YEARS", 'CUT ONE HOUR A DAY', A, col=WHITE)
    else:
        big_counter(c, '+2 YEARS', 'BACK', A, col=GREEN)

def ev29(st):
    for tag in ('c28', 'c1460', 'c73000', 'c8y', 'cut', 'back'):
        t0 = st.bt(tag)
        for k in range(8): st.v.sfx('tick', t0 + k * 0.1)
    st.v.slam(st.bt('c8y'), True); st.v.slam(st.bt('back'))

# ---------------------------------------------------------- 30
def s30(st, c, t, tag, blt, A):
    gd = c['gd']; b = st.bt
    if tag in ('p20', 'p50', 'days'):
        deck = ship(gd, 360, t, A); waves(gd, t, A)
        info = draw_figure(gd, 300, 'stand', floor=deck)
        rope(gd, info); laurel(gd, *info['head'], A)
        if tag != 'days':
            txt = '20' if t < b('p50') else '50'
            if tag == 'p50' and blt < 0.25: txt = '20'
            price_tag(c, 390, info['head'][1] - 60, txt, A, t * 2.5)
        draw_figure(gd, 470, 'hips', floor=deck, color=(140, 140, 140), facing=-1)
        draw_figure(gd, 560, 'point' if tag == 'days' else 'shrug', floor=deck, color=(140, 140, 140), facing=-1)
    elif tag == 'free':
        waves(gd, t, A); ship(gd, 520, t, A, s=0.7, col=(130, 130, 130))
        draw_figure(gd, 200 + blt * 40, walk_pose(blt * 7)); 
    elif tag == 'fleet':
        waves(gd, t, A); ship(gd, 560 - 0 * blt, t, A, s=0.55, col=(130, 130, 130))
        for i in range(4):
            x = -100 + min(1, blt / 2.0) * (260 + i * 70) + i * 40
            mini_ship(gd, x, FLOOR + 10 + (i % 2) * 34, A)
    else:
        info = draw_figure(gd, 300, 'point' if tag == 'end' else 'stand'); laurel(gd, *info['head'], A)
        price_tag(c, 480, 780, '20', A, t * 2, struck=clamp((t - b('end')) / 0.3) if tag == 'end' else 0)

def k30(st, c, t, tag, blt, A):
    if tag == 'days':
        d = 1 + int(37 * clamp(blt / max(0.1, (st.bt('free') - st.bt('days') - 0.6))))
        big_counter(c, f'DAY {d}', 'HELD BY PIRATES', A, size=100)

def ev30(st):
    st.v.slam(st.bt('p50') + 0.25, True)
    t0 = st.bt('days'); d = st.bt('free') - t0
    for k in range(12): st.v.sfx('tick', t0 + k * d / 13)
    st.v.slam(st.bt('fleet')); st.v.slam(st.bt('end'), True)

# ---------------------------------------------------------- 31
def s31(st, c, t, tag, blt, A):
    gd = c['gd']; b = st.bt
    if tag == 'bed' or tag == 'end':
        off = ease_out(blt / 0.5) if tag == 'end' else 0
        bed(gd, 330); window(gd, 590, 760, clamp(t / 30), A)
        # side table + crown
        gd.rectangle([560, FLOOR - 90, 650, FLOOR - 84], fill=WHITE + (255,)); gd.line([(605, FLOOR - 84), (605, FLOOR)], fill=WHITE + (255,), width=5)
        crown(gd, 605, FLOOR - 92, A, 0.8)
        if tag == 'end':
            draw_figure(gd, 300, mix_pose('sit', 'stand', off) if off < 1 else 'hips', seat_y=FLOOR - 70)
            bx = 330 + 300 * off; by = FLOOR - 95 - 120 * math.sin(math.pi * min(1, off))
            gd.rounded_rectangle([bx - 120, by, bx + 100, by + 34], radius=16, fill=(200, 200, 210, int(255 * (1 - off * 0.7))))
        else:
            lying(gd, 200, FLOOR - 64)
            breath = 3 * math.sin(t * 2)
            gd.rounded_rectangle([210, FLOOR - 100 - breath, 500, FLOOR - 58], radius=26, fill=(200, 200, 210, 255))
    elif tag == 'power':
        for i, x in enumerate((110, 230, 490, 610)):
            gd.rectangle([x - 18, 660, x + 18, FLOOR], outline=WHITE + (255,), width=4); gd.rectangle([x - 30, 645, x + 30, 660], fill=WHITE + (255,))
        info = draw_figure(gd, 360, 'hips', s=1.1); crown(gd, info['head'][0], info['head'][1] - 22, A, 0.8)
        mini_grid(c, 1, 9, FLOOR + 150, 110, 62, 0, [1] * 9, A, s=0.28)
    elif tag in ('journal', 'q1', 'q2'):
        desk(gd, 470); info = draw_figure(gd, 300, mix_pose('stand', 'point', 0.6))
        crown(gd, info['head'][0], info['head'][1] - 22, A, 0.7)
        # journal page writing
        x0, y0 = 420, 690
        gd.rounded_rectangle([x0, y0, x0 + 200, y0 + 200], radius=8, fill=(235, 228, 210, 255))
        n = 6; k = clamp(blt / 2.0) if tag == 'journal' else 1
        for i in range(n):
            ww = 160 * clamp(k * n - i)
            if ww > 0: gd.line([(x0 + 20, y0 + 30 + i * 28), (x0 + 20 + ww, y0 + 30 + i * 28)], fill=(60, 50, 40, 255), width=4)
        if tag != 'journal':
            gd.line([(x0 + 20, y0 + 30 + (2 if tag == 'q1' else 4) * 28), (x0 + 180, y0 + 30 + (2 if tag == 'q1' else 4) * 28)], fill=A + (255,), width=8)
    elif tag == 'years':
        x0, y0 = 260, 700
        gd.rounded_rectangle([x0, y0, x0 + 200, y0 + 200], radius=8, fill=(235, 228, 210, 255))
        for i in range(6): gd.line([(x0 + 20, y0 + 30 + i * 28), (x0 + 180, y0 + 30 + i * 28)], fill=(60, 50, 40, 255), width=4)
        mini_grid(c, 2, 8, 1000, 140, 62, 80, [1] * 16, A, s=0.26)

def k31(st, c, t, tag, blt, A):
    if tag == 'years':
        y = roll(t, st.bt('years'), 170, 2026, 1.6)
        big_counter(c, f'{int(y)} AD', 'STILL BEING READ', A, size=110)
    elif t < 2.8:
        big_counter(c, '170 AD', 'ROME', A, size=110, alpha=int(255 * (1 - clamp((t - 2.3) / 0.5))))

def ev31(st):
    t0 = st.bt('years')
    for k in range(14): st.v.sfx('tick', t0 + k * 0.11)
    st.v.slam(st.bt('end'), True); st.v.slam(st.bt('power'))

# ---------------------------------------------------------- 32
def s32(st, c, t, tag, blt, A):
    gd = c['gd']
    def boardroom(x, glow=0.0):
        door(gd, x, glow=glow); label_sign(c, x, FLOOR - 285, 'BOARD ROOM', size=22)
    def box(x, y):
        gd.rectangle([x - 28, y - 20, x + 28, y + 20], outline=(200, 170, 120, 255), width=4)
    if tag in ('fired', 'out'):
        boardroom(560, 0.6)
        x = 520 - 260 * ease_out(blt / 1.0) if tag == 'fired' else 260
        info = draw_figure(gd, x, 'slump' if tag == 'out' else mix_pose('stand', 'slump', blt / 0.8), facing=-1)
        box(info['hand'][0] if info['hand'] else x, (info['hand'][1] if info['hand'] else FLOOR - 160) + 10)
        if tag == 'fired': draw_figure(gd, 610, 'point', color=(140, 140, 140), facing=-1, s=0.9)
    elif tag == 'garage':
        gd.polygon([(360, 650), (560, 760), (160, 760)], outline=WHITE + (255,), width=5)
        gd.rectangle([180, 760, 540, FLOOR], outline=WHITE + (255,), width=5)
        for i in range(5): gd.line([(220, 800 + i * 50), (500, 800 + i * 50)], fill=(150, 150, 150, 255), width=3)
        draw_figure(gd, 610, 'point', facing=-1, s=0.85)
    elif tag == 'alone':
        draw_figure(gd, 360, 'slump' if blt < 1.2 else mix_pose('slump', 'stand', (blt - 1.2) / 0.5))
    elif tag in ('next', 'pixar'):
        door(gd, 230, glow=0.7 if tag == 'next' else 0.3); label_sign(c, 230, FLOOR - 285, 'NeXT')
        if tag == 'pixar': door(gd, 520, glow=ease_out(blt / 0.6) * 0.8); label_sign(c, 520, FLOOR - 285, 'PIXAR')
        draw_figure(gd, 380, walk_pose(blt * 6) if blt < 1.0 else 'point', facing=1 if tag == 'pixar' else -1)
    elif tag == 'dying':
        boardroom(500, 0.15); label_sign(c, 500, 640, 'APPLE', col=(130, 130, 130))
        draw_figure(gd, 330, 'stand', color=(150, 150, 150))
    elif tag == 'back':
        boardroom(520, 0.9)
        x = 160 + 300 * ease_out(blt / 1.6); draw_figure(gd, x, walk_pose(blt * 7) if blt < 1.6 else 'hips')
    else:
        info = draw_figure(gd, 360, 'point' if tag == 'end' else 'stand')
        pulse_ring()(c, t, A)

def k32(st, c, t, tag, blt, A):
    b = st.bt
    if t < b('dying'): y = 1985
    else: y = int(roll(t, b('dying'), 1985, 1997, 1.2))
    if tag in ('lesson', 'end'): return
    big_counter(c, str(y), 'EXILE' if y < 1997 else 'THE RETURN', A, size=110, col=WHITE if y < 1997 else A)

def ev32(st):
    t0 = st.bt('dying')
    for k in range(12): st.v.sfx('tick', t0 + k * 0.1)
    st.v.slam(0.6); st.v.slam(st.bt('back'), True)

# ---------------------------------------------------------- 33
def s33(st, c, t, tag, blt, A):
    gd = c['gd']; b = st.bt
    if tag == 'xs':
        n = int(clamp(t / max(0.5, b('gym') - 0.6)) * 52)
        cols, rows = 8, 4; sz = 64; gap = 10
        x0 = (W - (cols * sz + (cols - 1) * gap)) / 2; y0 = 690
        for i in range(32):
            x = x0 + (i % cols) * (sz + gap); y = y0 + (i // cols) * (sz + gap)
            gd.rounded_rectangle([x, y, x + sz, y + sz], radius=6, fill=(225, 225, 225, 255))
            gd.rectangle([x, y, x + sz, y + 14], fill=A + (255,))
            c['td'].text((x + sz / 2, y + 40), 'MON', font=font(FONT_B, 17), fill=(30, 30, 30, 255), anchor='mm')
            if i < n * 32 / 52:
                gd.line([(x + 8, y + 20), (x + sz - 8, y + sz - 6)], fill=(230, 40, 40, 255), width=7)
                gd.line([(x + sz - 8, y + 20), (x + 8, y + sz - 6)], fill=(230, 40, 40, 255), width=7)
    elif tag == 'gym':
        dumbbell(gd, 480); draw_figure(gd, 330, 'hips'); calendar(gd, 560, 700, 'MON', A)
    elif tag == 'sofa':
        seat = couch(gd, 360); draw_figure(gd, 335, 'sit', seat_y=seat); calendar(gd, 580, 700, 'MON', A)
        dumbbell(gd, 560, (110, 110, 110, 255))
    elif tag == 'calm':
        draw_figure(gd, 360, 'point')
    elif tag == 'hide':
        draw_figure(gd, 470, 'slump', facing=-1)
        k = ease_out(blt / 0.4)
        gd.rounded_rectangle([200, FLOOR - 260 * k, 420, FLOOR], radius=10, fill=A + (255,))
        if k > 0.6: c['td'].text((310, FLOOR - 130), 'MONDAY', font=font(FONT_B, 40), fill=(15, 15, 15, 255), anchor='mm')
    elif tag == 'thu':
        clock(560, 700, speed=3)(c, t, A)
        label_sign(c, 560, 810, 'THU 9PM', col=A)
        ph = (math.sin(t * 5) + 1) / 2
        draw_figure(gd, 330, mix_pose('stand', 'kneel', ph))
    else:
        draw_figure(gd, 360, 'point'); pulse_ring()(c, t, A)

def k33(st, c, t, tag, blt, A):
    if tag == 'xs':
        n = int(clamp(t / max(0.5, st.bt('gym') - 0.6)) * 52)
        big_counter(c, f'{n}', 'FRESH STARTS FAILED', A, size=120)
    elif tag in ('gym', 'sofa'):
        big_counter(c, 'ATTEMPT #53', 'STARTING MONDAY', A, size=96, col=WHITE)

def ev33(st):
    d = st.bt('gym') - 0.6
    for k in range(20): st.v.sfx('tick', k * d / 20)
    st.v.slam(st.bt('hide'), True); st.v.slam(st.bt('thu'))

# ---------------------------------------------------------- 34
def s34(st, c, t, tag, blt, A):
    gd, b = c['gd'], st.bt
    labels = [None, None, None]
    if t >= b('h1'): labels[0] = 'PHONE 3H'
    if t >= b('h2'): labels[1] = 'THE DOUBTERS'
    if t >= b('h3'): labels[2] = '2AM NIGHTS'
    leaks = 3
    patches = 0; level = 0.36 + 0.02 * math.sin(t * 2)
    if tag in ('patch', 'end'):
        patches = min(3, 1 + int((t - b('patch')) / 1.3)); level = 0.36 + 0.6 * clamp((t - b('patch')) / 4.5)
    top = bucket(gd, 400, A, level, leaks, patches, t, labels, c['td'])
    # figure pouring
    info = draw_figure(gd, 160, 'point', s=1.0)
    hx, hy = info['hand']
    if tag not in ('end',):
        gd.polygon([(hx, hy - 20), (hx + 60, hy - 30), (hx + 70, hy + 10), (hx + 10, hy + 20)], outline=WHITE + (255,), width=4)
        pour(gd, 340, max(hy, top - 220), t, A)

def k34(st, c, t, tag, blt, A):
    lvl = 36 if tag not in ('patch', 'end') else int(36 + 60 * clamp((t - st.bt('patch')) / 4.5))
    big_counter(c, f'{lvl}%', 'BUCKET FULL', A, size=110, col=WHITE if lvl < 50 else A)

def ev34(st):
    for tg in ('h1', 'h2', 'h3'): st.v.slam(st.bt(tg))
    for k in range(3): st.v.sfx('pop', st.bt('patch') + k * 1.3); st.v.shake(st.bt('patch') + k * 1.3, 0.2, 8)

SPEC = {'29': (s29, k29, ev29), '30': (s30, k30, ev30), '31': (s31, k31, ev31), '32': (s32, k32, ev32), '33': (s33, k33, ev33), '34': (s34, k34, ev34)}

def make(key):
    s, k, e = SPEC[key]
    st = Story(key, R[key], f'/tmp/story/vo/{key}.json', s, k)
    e(st); return st

if __name__ == '__main__':
    mode = sys.argv[1]
    for key in sys.argv[2:]:
        st = make(key)
        if mode == 'preview':
            ts = [0.05] + [b[1] + 0.9 for b in st.beats] + [st.dur - 0.8]
            print(st.render('/tmp/story/out', None, preview=ts[:18]))
        else:
            print(st.render('/tmp/story/out', f'/tmp/story/vo/{key}.wav'), flush=True)
