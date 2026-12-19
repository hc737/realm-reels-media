import sys, math
from common import *

def build(accent='#FF5A1F', name='01_boomerang_ember', hook='A'):
    v = Video(name, accent, 29.0, base=(10, 8, 8), bpm=92, seed=11)
    A = v.accent
    v.pulse_from = 3.0

    # ---- 0.0-3.0 HOOK
    if hook == 'A':
        h = [T(["YOU'RE BEING"], 0.0, 190, 76), T(['*HUNTED*'], 0.45, 272, 138, accent=A),
             T(['BY SOMETHING'], 1.25, 430, 64), T(['*YOU* THREW.'], 1.7, 505, 64, accent=A)]
        hits = [(0.0, False), (0.45, True), (1.25, False), (1.7, False)]
    else:
        h = [T(['THIS IS ALREADY'], 0.0, 200, 70), T(['*FLYING*'], 0.4, 280, 138, accent=A),
             T(['BACK AT YOU.'], 1.2, 440, 70)]
        hits = [(0.0, False), (0.4, True), (1.2, False)]
    for ht, big in hits: v.slam(ht, big)
    v.sfx('riser', 1.8, 1.2)

    def hook_orb(t):
        k = clamp(t / 3.0)
        ang = t * (2.2 + 4.0 * k)
        rx, ry = 290 - 150 * k, 70 - 30 * k
        return 360 + math.cos(ang) * rx, 900 + math.sin(ang) * ry

    @v.scene(0.0, 3.0)
    def _(c):
        lt = c['lt']
        floor_line(c)
        look = 'stand' if lt < 1.25 else mix_pose('stand', 'slump', (lt - 1.25) / 1.0)
        draw_figure(c['gd'], 360, look, facing=1 if math.sin(lt * 2.0) > 0 else -1)
        path_orb(c, hook_orb, lt, A, r=11, n=12)
        for tx in h: tx.draw(c['txt'], lt)

    # ---- 3.0-6.2 throw
    t2 = [T(['EVERY'], 0.0, 200, 72), T(["*'TOMORROW'*"], 0.3, 290, 88, accent=A), T(['IS A BOOMERANG.'], 1.1, 420, 64)]
    v.slam(3.0); v.slam(3.3, True); v.slam(4.1); v.sfx('whoosh', 4.75)

    @v.scene(3.0, 6.2)
    def _(c):
        lt = c['lt']
        floor_line(c)
        if lt < 1.5: p = mix_pose('stand', 'windup', lt / 1.4)
        else: p = mix_pose('windup', 'throw', (lt - 1.5) / 0.25)
        info = draw_figure(c['gd'], 300, p)
        if lt < 1.75:
            hx, hy = info['hand']; orb(c['gd'], hx, hy, 9, A)
        else:
            f = lambda tt: (430 + (tt - 1.75) * 520, 780 - (tt - 1.75) * 380 - 120 * math.sin(clamp((tt - 1.75)) * 3))
            path_orb(c, f, lt, A, r=10, n=12)
        for tx in t2: tx.draw(c['txt'], lt)

    # ---- swaps
    def b_train(c):
        floor_line(c); dumbbell(c['gd'], 470, WHITE + (255,)); draw_figure(c['gd'], 300, 'stand')
    def a_train(c):
        floor_line(c); dumbbell(c['gd'], 600, (120, 120, 120, 255))
        seat = couch(c['gd'], 330, col=WHITE + (255,)); draw_figure(c['gd'], 300, 'sit', seat_y=seat)
    swap_scene(v, 6.2, 8.8, 'TRAIN.', 'SNOOZE.', 7.3, b_train, a_train)

    def b_save(c):
        floor_line(c); draw_figure(c['gd'], 360, 'stand')
    def a_save(c):
        floor_line(c); lt = c['lt']
        info = draw_figure(c['gd'], 330, 'phone', phone=A)
        hx, hy = info['hand']
        for i in range(6):
            k = ((lt * 0.9 + i / 6) % 1)
            c['td'].text((hx + 30 + 40 * math.sin(i * 2.1 + lt * 3), hy - 30 - k * 260), '$', font=font(FONT_B, 40),
                         fill=A + (int(255 * (1 - k)),), anchor='mm')
    swap_scene(v, 8.8, 11.4, 'SAVE.', 'SPEND.', 9.85, b_save, a_save)

    def b_speak(c):
        floor_line(c); draw_figure(c['gd'], 330, 'point')
    def a_speak(c):
        floor_line(c); draw_figure(c['gd'], 330, mix_pose('point', 'slump', (c['lt'] - 1.0) / 0.3))
    swap_scene(v, 11.4, 14.0, 'SPEAK UP.', 'STAY QUIET.', 12.45, b_speak, a_speak, size=84)

    # ---- 14.0-18.0 ring of years
    r1 = [T(['IT LEAVES YOUR HAND'], 0.0, 170, 54), T(['*TODAY.*'], 0.35, 232, 100, accent=A, t_out=1.9)]
    r2 = [T(['IT CIRCLES FOR'], 2.0, 170, 54), T(['*YEARS.*'], 2.3, 232, 100, accent=A)]
    v.slam(14.0); v.slam(14.35, True); v.slam(16.0); v.slam(16.3, True)
    yrs = [2026, 2027, 2028, 2029, 2030, 2031]
    for i in range(1, len(yrs)): v.sfx('tick', 16.0 + i * 0.32)

    @v.scene(14.0, 18.0, bg='radial')
    def _(c):
        lt = c['lt']
        floor_line(c)
        prog = clamp(0.25 + lt / 2.0) if lt < 2.0 else 1.0
        yi = 0 if lt < 2.0 else min(len(yrs) - 1, int((lt - 2.0) / 0.32))
        cx, cy, R = 480, 800, 150
        ring_counter(c, cx, cy, R, prog, None, str(yrs[yi]), A, rot=lt * 30)
        f = lambda tt: (cx + math.cos(tt * 5) * R, cy + math.sin(tt * 5) * R)
        path_orb(c, f, lt, A, r=9, n=10)
        draw_figure(c['gd'], 140, 'point')
        for tx in r1: tx.draw(c['txt'], lt) if lt < 2.0 else None
        for tx in r2: tx.draw(c['txt'], lt)

    # ---- 18.0-20.6 comes back heavier
    c1 = [T(['THEN IT ALL'], 0.0, 190, 64), T(['COMES BACK'], 0.35, 270, 84), T(['*HEAVIER.*'], 1.05, 380, 120, accent=A)]
    v.slam(18.0); v.slam(18.35); v.sfx('riser', 18.2, 0.85); v.slam(19.05, True); v.flash(19.05, 0.3, 0.7)

    @v.scene(18.0, 20.6)
    def _(c):
        lt = c['lt']
        floor_line(c)
        hit = lt >= 1.05
        p = 'stand' if lt < 0.8 else ('hit' if lt < 1.4 else mix_pose('hit', 'kneel', (lt - 1.4) / 0.4))
        info = draw_figure(c['gd'], 360, p)
        if not hit:
            tx, ty = 360, 900
            for i in range(6):
                a0 = i * 1.05 + 0.4
                def f(tt, a0=a0):
                    k = ease_io(clamp(tt / 1.05))
                    R = 700 * (1 - k)
                    return tx + math.cos(a0 + k * 2) * R, ty + math.sin(a0 + k * 2) * R * 0.8
                path_orb(c, f, lt, A, r=9, n=10)
        else:
            k = clamp((lt - 1.05) / 0.6)
            R = 30 + 300 * ease_out(k)
            c['gd'].ellipse([360 - R, 900 - R, 360 + R, 900 + R], outline=A + (int(255 * (1 - k)),), width=8)
        for t_ in c1: t_.draw(c['txt'], lt)

    # ---- 20.6-22.8 lands as regret
    g1 = T(['AND IT LANDS AS...'], 0.0, 200, 50)
    v.sfx('whoosh', 20.6); v.slam(21.1, True); v.glitch(21.1, 0.4, 1.5)
    big = word_img('I SHOULD', 128, A, FONT_B); big2 = word_img('HAVE.', 170, A, FONT_B)

    @v.scene(20.6, 22.8, bg='dark')
    def _(c):
        lt = c['lt']
        floor_line(c, 120)
        if lt > 0.5:
            k = ease_out((lt - 0.5) / 0.3)
            for im, y in ((big, 520), (big2, 650)):
                im2 = im.copy(); im2.putalpha(im2.getchannel('A').point(lambda q: int(q * 0.85 * k)))
                c['glow'].alpha_composite(im2, (int((W - im.width) / 2), y))
        draw_figure(c['gd'], 360, 'kneel', color=(200, 200, 200))
        g1.draw(c['txt'], lt)

    # ---- 22.8-26.6 catch it now
    k1 = [T(['CATCH IT'], 0.0, 180, 80), T(['*NOW.*'], 0.4, 270, 150, accent=A)]
    k2 = [T(['OR IT CATCHES'], 1.8, 480, 64), T(['*YOU.*'], 2.2, 555, 110, accent=A)]
    v.slam(22.8); v.slam(23.2, True); v.slam(24.6); v.slam(25.0, True); v.flash(23.75, 0.2, 0.35)

    @v.scene(22.8, 26.6)
    def _(c):
        lt = c['lt']
        floor_line(c)
        p = mix_pose('kneel', 'catch', lt / 0.6)
        info = draw_figure(c['gd'], 330, p)
        hx, hy = info['hand']
        if lt < 0.95:
            f = lambda tt: (lerp(W + 60, hx, ease_out(tt / 0.95)), lerp(650, hy, ease_out(tt / 0.95)))
            path_orb(c, f, lt, A, r=12, n=12)
        else:
            pr = 14 + 3 * math.sin(lt * 10)
            orb(c['gd'], hx, hy, pr, A)
            R = 20 + ((lt * 60) % 80)
            c['gd'].ellipse([hx - R, hy - R, hx + R, hy + R], outline=A + (int(200 * (1 - (R - 20) / 80)),), width=3)
        for tx in k1 + k2: tx.draw(c['txt'], lt)

    # ---- CTA
    def walk(c):
        lt = c['lt']
        draw_figure(c['gd'], 300 + lt * 120, walk_pose(lt * 7))
    cta(v, 26.6, 29.0, ["FOLLOW IF YOU'RE", '*DONE WAITING.*'], walk)
    return v

if __name__ == '__main__':
    v = build(*sys.argv[2:4]) if len(sys.argv) > 2 else build()
    if sys.argv[1] == 'preview':
        v.render('/home/user/out', preview_times=[0.1, 0.6, 1.9, 3.5, 5.2, 6.6, 7.6, 10.2, 12.9, 15.0, 17.2, 18.6, 19.3, 21.5, 23.8, 25.5, 27.5, 28.6])
    else:
        print(v.render('/home/user/out'))
