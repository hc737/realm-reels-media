import sys, math, random
from common import *

def build(accent='#22D3EE', name='02_future_self_cyan'):
    v = Video(name, accent, 27.5, base=(7, 9, 12), bpm=96, seed=22)
    A = v.accent
    v.pulse_from = 3.2
    ghost = tuple(int(0.55 * a + 0.45 * 255) for a in A)

    def future(c, x, alpha, pose='hips', facing=-1):
        fl = 0.75 + 0.25 * math.sin(c['t'] * 31)
        draw_figure(c['gd'], x, pose, facing=facing, color=ghost, alpha=int(255 * alpha * fl))

    # ---- HOOK 0-3.2
    h = [T(['YOUR'], 0.0, 170, 78), T(['*FUTURE~SELF*'], 0.0, 255, 100, accent=A),
         T(['IS WATCHING THIS.'], 0.6, 380, 62), T(["AND THEY'RE"], 1.45, 470, 62), T(['*FURIOUS.*'], 1.85, 540, 124, accent=A)]
    v.slam(0.0); v.slam(0.6); v.slam(1.45); v.slam(1.85, True); v.glitch(0.9, 0.25, 1.4); v.sfx('glitch', 0.9)

    @v.scene(0.0, 3.2)
    def _(c):
        lt = c['lt']; floor_line(c)
        draw_figure(c['gd'], 220, 'phone', phone=A)
        if lt > 0.9: future(c, 520, clamp((lt - 0.9) / 0.3))
        for t_ in h: t_.draw(c['txt'], lt)

    # ---- 3.2-6.4 remembers every not today
    r = [T(['THEY REMEMBER EVERY'], 0.0, 190, 56), T(["*'NOT TODAY.'*"], 0.4, 260, 100, accent=A)]
    v.slam(3.2); v.slam(3.6, True)
    days = ['TODAY', 'MON', 'TUE', 'WED', 'THU', 'FRI']
    for i in range(1, 6): v.sfx('tick', 3.2 + 1.0 + i * 0.36)

    @v.scene(3.2, 6.4)
    def _(c):
        lt = c['lt']; floor_line(c)
        seat = couch(c['gd'], 230, col=WHITE + (255,))
        draw_figure(c['gd'], 205, 'sit', seat_y=seat)
        di = 0 if lt < 1.0 else min(5, 1 + int((lt - 1.0) / 0.36))
        calendar(c['gd'], 380, 700, days[di], A)
        future(c, 560, lerp(1.0, 0.45, clamp((lt - 1.0) / 2.0)))
        for t_ in r: t_.draw(c['txt'], lt)

    # ---- swaps
    def b1(c):
        floor_line(c); desk(c['gd'], 450, WHITE + (255,)); draw_figure(c['gd'], 300, 'stand')
    def a1(c):
        floor_line(c); desk(c['gd'], 520, (110, 110, 110, 255)); draw_figure(c['gd'], 300, 'phone', phone=A)
    swap_scene(v, 6.4, 9.0, 'BUILD.', 'BROWSE.', 7.45, b1, a1)

    def b2(c):
        floor_line(c); door(c['gd'], 470, glow=0.9); draw_figure(c['gd'], 300, 'point')
    def a2(c):
        floor_line(c); door(c['gd'], 560, glow=0.0, col=(120, 120, 120, 255))
        seat = couch(c['gd'], 300, col=WHITE + (255,)); draw_figure(c['gd'], 275, 'sit', seat_y=seat)
    swap_scene(v, 9.0, 11.6, 'APPLY.', 'WAIT.', 10.05, b2, a2)

    def b3(c):
        floor_line(c); draw_figure(c['gd'], 330, 'point')
    def a3(c):
        floor_line(c); lt = c['lt']
        info = draw_figure(c['gd'], 330, 'slump')
        hx, hy = info['head']
        for i in range(5):
            k = (lt * 0.8 + i / 5) % 1
            c['td'].text((hx + 60 * math.sin(i * 2.4 + lt), hy - 50 - k * 200), '?', font=font(FONT_B, 44),
                         fill=A + (int(255 * (1 - k)),), anchor='mm')
    swap_scene(v, 11.6, 14.2, 'ASK.', 'OVERTHINK.', 12.65, b3, a3, size=84)

    # ---- 14.2-18.6 grid stat
    g = [T(['*1~IN~2* PEOPLE'], 0.0, 160, 84, accent=A), T(['WHO PLAN TO ACT...'], 0.8, 260, 54),
         T(['*NEVER~DO.*'], 2.1, 335, 110, accent=A)]
    v.slam(14.2, True); v.slam(15.0); v.slam(16.3, True); v.glitch(16.3, 0.3, 1.2)
    rnd = random.Random(5); idx = list(range(20)); rnd.shuffle(idx); dead = set(idx[:10])

    @v.scene(14.2, 18.6, bg='radial')
    def _(c):
        lt = c['lt']
        k = clamp((lt - 2.1) / 0.35)
        alive = [1 - k if i in dead else 1.0 for i in range(20)]
        mini_grid(c, 4, 5, 640, 150, 105, 125, alive, A, s=0.36)
        for t_ in g: t_.draw(c['txt'], lt)
        c['td'].text((W / 2, 1210), 'SHEERAN (2002): ~47% OF PEOPLE WITH INTENTIONS DON\'T ACT', font=font(FONT_M, 17),
                     fill=(130, 130, 130, 255), anchor='mm')

    # ---- 18.6-21.6 built from today
    b = [T(['YOUR FUTURE SELF'], 0.0, 190, 62), T(['IS BUILT FROM'], 0.45, 268, 62),
         T(['WHAT YOU DO'], 1.1, 360, 62), T(['*TODAY.*'], 1.5, 430, 128, accent=A)]
    v.slam(18.6); v.slam(19.05); v.slam(19.7); v.slam(20.1, True)

    @v.scene(18.6, 21.6)
    def _(c):
        lt = c['lt']; floor_line(c)
        draw_figure(c['gd'], 200 + lt * 35, walk_pose(lt * 7))
        future(c, 540, lerp(0.45, 0.8, clamp(lt / 3)))
        for t_ in b: t_.draw(c['txt'], lt)

    # ---- 21.6-25.0 give them a reason
    q = [T(['GIVE THEM A REASON'], 0.0, 190, 58), T(['TO SAY'], 0.5, 265, 58), T(['*THANK~YOU.*'], 1.2, 340, 120, accent=A)]
    v.slam(21.6); v.slam(22.1); v.slam(22.8, True); v.flash(22.8, 0.35, 0.5)

    @v.scene(21.6, 25.0)
    def _(c):
        lt = c['lt']; floor_line(c)
        x = lerp(305, 470, ease_io(lt / 1.2))
        draw_figure(c['gd'], x, walk_pose(lt * 7) if lt < 1.2 else 'stand')
        if lt < 1.2:
            future(c, 540, 0.8, pose='hips')
        else:
            k = clamp((lt - 1.2) / 0.5)
            draw_figure(c['gd'], lerp(540, x + 40, k), 'stand', facing=-1, color=ghost, alpha=int(255 * (1 - k)))
            R = 40 + 260 * ease_out(k)
            c['gd'].ellipse([x - R, 920 - R, x + R, 920 + R], outline=A + (int(255 * (1 - k)),), width=6)
            if k >= 1:
                c['bg_tint'] = (A, 0.05)
        for t_ in q: t_.draw(c['txt'], lt)

    def stand(c):
        draw_figure(c['gd'], 360, 'stand')
        hx = 360
        R = 140 + 10 * math.sin(c['lt'] * 4)
        c['gd'].ellipse([hx - R, 930 - R, hx + R, 930 + R], outline=A + (90,), width=3)
    cta(v, 25.0, 27.5, ['SEND THIS TO', '*YOUR~FUTURE~SELF.*'], stand)
    return v

if __name__ == '__main__':
    v = build()
    if sys.argv[1] == 'preview':
        v.render('/home/user/out', preview_times=[0.1, 0.7, 2.4, 4.0, 5.9, 7.0, 8.0, 10.5, 13.2, 15.2, 17.2, 19.0, 20.6, 22.2, 23.5, 24.7, 25.8, 27.0])
    else:
        print(v.render('/home/user/out'))
