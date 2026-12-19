import sys, math
from common import *

WCX, WR = 360, 210
WCY = FLOOR - WR

def wheel(c, A, spin, gap=0.0, alpha=255):
    gd = c['gd']
    st = 20 + spin
    gd.arc([WCX - WR, WCY - WR, WCX + WR, WCY + WR], st, st + 360 - gap, fill=(245, 245, 245, alpha), width=9)
    for i in range(10):
        a = math.radians(i * 36 + spin)
        if gap and ((i * 36 + 20) % 360) > 360 - gap: continue
        x, y = WCX + math.cos(a) * WR, WCY + math.sin(a) * WR
        gd.ellipse([x - 6, y - 6, x + 6, y + 6], fill=A + (alpha,))

def build(accent='#FFB21A', name='04_stuck_in_a_loop_gold'):
    v = Video(name, accent, 26.4, base=(10, 9, 7), bpm=104, seed=44)
    A = v.accent
    v.pulse_from = 3.2

    # ---- HOOK 0-3.2
    h = [T(['*MOST* OF~YOU'], 0.0, 180, 96, accent=A), T(['WILL SCROLL'], 0.45, 300, 74), T(['PAST THIS.'], 0.85, 385, 74),
         T(["THAT'S~THE *PROBLEM.*"], 1.8, 520, 62, accent=A)]
    v.slam(0.0, True); v.slam(0.45); v.slam(0.85); v.slam(1.8, True); v.glitch(1.8, 0.3, 1.3)

    @v.scene(0.0, 3.2)
    def _(c):
        lt = c['lt']; floor_line(c)
        info = draw_figure(c['gd'], 330, 'phone', phone=A)
        hx, hy = info['hand']
        # scrolling feed lines on a big phone glow
        R = 26 + 5 * math.sin(lt * 12)
        c['gd'].ellipse([hx - R, hy - R, hx + R, hy + R], fill=A + (70,))
        for t_ in h: t_.draw(c['txt'], lt)

    # ---- 3.2-6.0 you know what to do
    k = [T(['YOU KNOW'], 0.0, 200, 80), T(['WHAT TO DO.'], 0.35, 295, 80), T(['YOU~JUST *DON\'T.*'], 1.3, 430, 80, accent=A)]
    v.slam(3.2); v.slam(3.55); v.slam(4.5, True)

    @v.scene(3.2, 6.0)
    def _(c):
        lt = c['lt']; floor_line(c)
        seat = couch(c['gd'], 360, col=WHITE + (255,))
        draw_figure(c['gd'], 335, 'sit', seat_y=seat)
        for t_ in k: t_.draw(c['txt'], lt)

    # ---- 6.0-11.6 loop: hamster wheel + day counter that resets
    beats = [(0.0, 'MONDAY:', 'START.'), (1.4, 'WEDNESDAY:', 'QUIT.'), (2.8, 'MONDAY:', 'START.'), (4.2, 'WEDNESDAY:', 'QUIT.')]
    tl = [(T([a], t0, 170, 56, t_out=t0 + 1.35), T(['*' + b + '*'], t0 + 0.15, 240, 110, accent=A, t_out=t0 + 1.35)) for t0, a, b in beats]
    for t0, a, b in beats:
        v.slam(6.0 + t0); v.slam(6.15 + t0, True)
        if b == 'QUIT.': v.glitch(6.15 + t0, 0.3, 1.4); v.sfx('glitch', 6.15 + t0)

    @v.scene(6.0, 11.6, bg='radial')
    def _(c):
        lt = c['lt']; floor_line(c)
        wheel(c, A, -lt * 120)
        draw_figure(c['gd'], WCX, walk_pose(lt * 9), floor=FLOOR - 8)
        cyc = lt % 2.8
        day = 1 if cyc >= 1.4 else 1 + int(cyc / 0.45)
        lab = f'DAY {day}'
        c['td'].text((WCX, WCY - WR - 50), lab, font=font(FONT_B, 54), fill=A + (255,), anchor='mm')
        for a, b in tl: a.draw(c['txt'], lt); b.draw(c['txt'], lt)

    # ---- 11.6-14.4 not stuck, looping
    s = [T(["YOU'RE~NOT *STUCK.*"], 0.0, 190, 76, accent=A), T(["YOU'RE"], 1.0, 300, 76), T(['*LOOPING.*'], 1.3, 385, 128, accent=A)]
    v.slam(11.6); v.slam(12.6); v.slam(12.9, True)

    @v.scene(11.6, 14.4, bg='radial')
    def _(c):
        lt = c['lt']; floor_line(c)
        spd = 120 + lt * 160
        wheel(c, A, -(lt * spd))
        draw_figure(c['gd'], WCX, walk_pose(lt * (9 + lt * 5)), floor=FLOOR - 8)
        for t_ in s: t_.draw(c['txt'], lt)

    # ---- swap READY? -> NOT YET.
    def b(c):
        floor_line(c); draw_figure(c['gd'], 330, 'stand'); checker_line(c['gd'], 500, col=WHITE + (255,))
    def a(c):
        floor_line(c); checker_line(c['gd'], 560, col=(110, 110, 110, 255))
        seat = couch(c['gd'], 300, col=WHITE + (255,)); draw_figure(c['gd'], 275, 'sit', seat_y=seat)
    swap_scene(v, 14.4, 17.0, 'READY?', 'NOT YET.', 15.4, b, a, size=96)

    # ---- 17.0-21.0 loop breaks
    r = [T(['THE LOOP BREAKS'], 0.0, 170, 62), T(['THE DAY YOU START'], 0.55, 245, 62),
         T(["*BEFORE~YOU'RE*"], 1.4, 330, 92, accent=A), T(['*READY.*'], 1.65, 430, 128, accent=A)]
    v.slam(17.0); v.slam(17.55); v.slam(18.4); v.slam(18.65, True); v.flash(18.65, 0.25, 0.5); v.sfx('whoosh', 19.0)

    @v.scene(17.0, 21.0, bg='radial')
    def _(c):
        lt = c['lt']; floor_line(c)
        gap = 0 if lt < 1.65 else 70 * ease_out((lt - 1.65) / 0.3)
        wheel(c, A, -lt * 60 if lt < 1.65 else -1.65 * 60, gap=gap)
        if lt < 1.9:
            draw_figure(c['gd'], WCX, walk_pose(lt * 9) if lt < 1.65 else 'stand', floor=FLOOR - 8)
        else:
            x = WCX + (lt - 1.9) * 170
            draw_figure(c['gd'], x, walk_pose(lt * 8))
        for t_ in r: t_.draw(c['txt'], lt)

    # ---- 21.0-23.6 DAY 2
    d2 = T(['*DAY~2.*'], 0.0, 380, 200, accent=A)
    v.slam(21.0, True); v.glitch(21.0, 0.3, 1.2); v.flash(21.0, 0.2, 0.4)

    @v.scene(21.0, 23.6)
    def _(c):
        lt = c['lt']; floor_line(c)
        draw_figure(c['gd'], 240 + lt * 60, walk_pose(lt * 8))
        d2.draw(c['txt'], lt)

    def walk(c):
        draw_figure(c['gd'], 300 + c['lt'] * 100, walk_pose(c['lt'] * 8))
    cta(v, 23.6, 26.4, ["COMMENT *'DAY~2'*", "IF YOU'RE IN."], walk)
    return v

if __name__ == '__main__':
    v = build()
    if sys.argv[1] == 'preview':
        v.render('/home/user/out', preview_times=[0.1, 0.6, 2.2, 3.8, 5.0, 6.4, 7.0, 7.8, 9.0, 12.0, 13.6, 15.0, 16.0, 18.0, 19.0, 20.5, 22.0, 25.5])
    else:
        print(v.render('/home/user/out'))
