import sys, math
from common import *

def build(accent='#B6FF2E', name='03_most_expensive_word_lime'):
    v = Video(name, accent, 27.0, base=(8, 10, 8), bpm=100, seed=33)
    A = v.accent
    v.pulse_from = 4.6

    # ---- HOOK 0-2.8
    h = [T(['THE MOST'], 0.0, 200, 74), T(['*EXPENSIVE*'], 0.35, 280, 120, accent=A),
         T(['WORD YOU SAY'], 1.0, 430, 64), T(['EVERY DAY...'], 1.4, 505, 64)]
    v.slam(0.0); v.slam(0.35, True); v.slam(1.0); v.slam(1.4); v.sfx('riser', 1.7, 1.1)

    @v.scene(0.0, 2.8)
    def _(c):
        lt = c['lt']; floor_line(c)
        info = draw_figure(c['gd'], 360, 'stand')
        hx, hy = info['head']
        # flickering price tag
        txt = '$' + ''.join('0123456789'[int(lt * 37 + i * 3) % 10] for i in range(4))
        x0, y0 = hx + 40, hy - 150
        c['gd'].rounded_rectangle([x0, y0, x0 + 150, y0 + 56], radius=10, outline=A + (255,), width=4)
        c['gd'].ellipse([x0 + 10, y0 + 22, x0 + 22, y0 + 34], fill=A + (255,))
        c['td'].text((x0 + 88, y0 + 28), txt, font=font(FONT_B, 32), fill=A + (255,), anchor='mm')
        c['gd'].line([(x0, y0 + 28), (hx + 10, hy - 20)], fill=(200, 200, 200, 255), width=2)
        for t_ in h: t_.draw(c['txt'], lt)

    # ---- 2.8-4.6 LATER.
    L = T(['*LATER.*'], 0.0, 420, 190, accent=A)
    v.slam(2.8, True); v.glitch(2.8, 0.45, 1.6); v.sfx('glitch', 2.8); v.flash(2.8, 0.2, 0.5)

    @v.scene(2.8, 4.6, bg='radial')
    def _(c):
        lt = c['lt']; floor_line(c)
        draw_figure(c['gd'], 360, mix_pose('stand', 'slump', lt / 0.5))
        L.draw(c['txt'], lt)

    # ---- 4.6-8.6 costs list
    hd = T(["ONE 'LATER' COSTS:"], 0.0, 170, 60)
    items = ['1 WORKOUT.', '1 CHAPTER.', '1 IDEA.', '1 HARD CALL.']
    lst = [Text(['*-* ' + it], 0.6 + i * 0.6, 270 + i * 80, 56, mode='line', align='l', x=70, accent=A) for i, it in enumerate(items)]
    v.slam(4.6)
    for i in range(4): v.sfx('pop', 5.2 + i * 0.6); v.shake(5.2 + i * 0.6, 0.15, 5)

    @v.scene(4.6, 8.6)
    def _(c):
        lt = c['lt']; floor_line(c)
        seat = couch(c['gd'], 470, col=WHITE + (255,))
        draw_figure(c['gd'], 445, 'sit', seat_y=seat)
        hd.draw(c['txt'], lt)
        for t_ in lst: t_.draw(c['txt'], lt)

    # ---- 8.6-10.8 sounds cheap
    s = [T(['SOUNDS CHEAP.'], 0.0, 230, 84), T(['*RIGHT?*'], 0.7, 340, 120, accent=A)]
    v.slam(8.6); v.slam(9.3, True)

    @v.scene(8.6, 10.8)
    def _(c):
        lt = c['lt']; floor_line(c)
        draw_figure(c['gd'], 360, mix_pose('stand', 'shrug', lt / 0.4))
        for t_ in s: t_.draw(c['txt'], lt)

    # ---- 10.8-15.6 multiply ring
    m = [T(['NOW'], 0.0, 160, 64), T(['*MULTIPLY~IT.*'], 0.3, 235, 104, accent=A)]
    labels = ['x1', 'x7', 'x30', 'x365', 'x1,825']
    v.slam(10.8); v.slam(11.1, True)
    for i in range(1, 5): v.sfx('tick', 11.8 + i * 0.6); v.shake(11.8 + i * 0.6, 0.15, 4 + i * 2)
    sub = T(['THAT\'S 5 YEARS OF "LATER".'], 3.3, 1150, 34)
    v.slam(14.1)

    @v.scene(10.8, 15.6, bg='radial')
    def _(c):
        lt = c['lt']; floor_line(c)
        li = 0 if lt < 1.0 else min(4, int((lt - 1.0) / 0.6) + 1) if lt >= 1.6 else 0
        prog = [0.08, 0.25, 0.5, 0.8, 1.0][li]
        ring_counter(c, 470, 790, 165, prog, None, labels[li], A, rot=lt * 40)
        draw_figure(c['gd'], 150, 'point')
        for t_ in m: t_.draw(c['txt'], lt)
        sub.draw(c['txt'], lt)

    # ---- 15.6-19.0 not a delay
    n = [T(["THAT'S NOT A DELAY."], 0.0, 180, 62), T(["THAT'S THE"], 1.0, 280, 70),
         T(['*LIFE~YOU~WANTED.*'], 1.35, 365, 92, accent=A)]
    v.slam(15.6); v.slam(16.6); v.slam(16.95, True); v.glitch(16.95, 0.3, 1.2)

    @v.scene(15.6, 19.0, bg='radial')
    def _(c):
        lt = c['lt']; floor_line(c)
        gap = 0 if lt < 1.35 else 160 * ease_out((lt - 1.35) / 0.6)
        ring_counter(c, 470, 790, 165, 1.0, None, None, A, rot=lt * 10, gap=gap)
        draw_figure(c['gd'], 170, 'stand' if lt < 1.35 else mix_pose('stand', 'kneel', (lt - 1.35) / 0.4))
        for t_ in n: t_.draw(c['txt'], lt)

    # ---- 19.0-21.4 swap later -> now
    def b(c):
        floor_line(c); seat = couch(c['gd'], 330, col=WHITE + (255,)); draw_figure(c['gd'], 305, 'sit', seat_y=seat)
    def a(c):
        floor_line(c); door(c['gd'], 540, glow=1.0); draw_figure(c['gd'], 330, 'stand')
    swap_scene(v, 19.0, 21.4, 'LATER.', 'NOW.', 20.0, b, a, size=110)

    # ---- 21.4-24.6 pay now
    p = [T(['PAY *NOW.*'], 0.0, 200, 110, accent=A), T(["IT'S *CHEAPER.*"], 0.8, 340, 96, accent=A)]
    v.slam(21.4, True); v.slam(22.2, True); v.flash(22.2, 0.25, 0.4)

    @v.scene(21.4, 24.6)
    def _(c):
        lt = c['lt']; floor_line(c)
        door(c['gd'], 540, glow=1.0)
        x = min(500, 300 + lt * 90)
        a_ = 255 if x < 495 else int(255 * (1 - clamp((lt - 2.2) / 0.5)))
        draw_figure(c['gd'], x, walk_pose(lt * 7), alpha=max(0, a_))
        for t_ in p: t_.draw(c['txt'], lt)

    def stand(c):
        door(c['gd'], 540, glow=0.6)
    cta(v, 24.6, 27.0, ['SAVE THIS FOR', "*YOUR~NEXT~'LATER'.*"], stand)
    return v

if __name__ == '__main__':
    v = build()
    if sys.argv[1] == 'preview':
        v.render('/home/user/out', preview_times=[0.1, 0.5, 2.2, 3.4, 5.0, 7.5, 9.8, 11.5, 13.5, 15.2, 17.0, 18.5, 19.5, 20.6, 22.0, 23.8, 25.2, 26.5])
    else:
        print(v.render('/home/user/out'))
