"""Batch 3: reels 15-28 (posting 27 Dec 2026 - 9 Jan 2027). Same data-driven engine as reels10.py."""
import sys, math
from reel import *

OUT = '/home/user/out15'

# ---------- extra visual atoms for this batch
def note_list(items, x=420, y=520, strike_at=None, w=230):
    """a paper list of goals; optionally each line gets struck / greyed at strike_at"""
    def f(c, lt, A):
        gd, td = c['gd'], c['td']
        h = 70 + 58 * len(items)
        gd.rounded_rectangle([x, y, x + w, y + h], radius=12, outline=WHITE + (255,), width=4)
        for i, it in enumerate(items):
            yy = y + 50 + i * 58
            col = (235, 235, 235, 255)
            if strike_at is not None and lt > strike_at + i * 0.25:
                col = (110, 110, 110, 255)
            td.text((x + 24, yy), it, font=font(FONT_B, 30), fill=col, anchor='lm')
            if strike_at is not None and lt > strike_at + i * 0.25:
                k = ease_out((lt - strike_at - i * 0.25) / 0.2)
                gd.line([(x + 18, yy), (x + 18 + (w - 36) * k, yy)], fill=A + (255,), width=5)
    return f

def alarm(x=540, y=680, label='6:01', ring_at=0.0):
    def f(c, lt, A):
        gd, td = c['gd'], c['td']
        sh = 6 * math.sin(lt * 70) if lt > ring_at and (lt - ring_at) % 1.0 < 0.5 else 0
        gd.rounded_rectangle([x - 95 + sh, y - 55, x + 95 + sh, y + 55], radius=18, outline=WHITE + (255,), width=6)
        td.text((x + sh, y), label, font=font(FONT_B, 66), fill=A + (255,), anchor='mm')
        gd.line([(x - 70, y + 55), (x - 85, y + 80)], fill=WHITE + (255,), width=6)
        gd.line([(x + 70, y + 55), (x + 85, y + 80)], fill=WHITE + (255,), width=6)
    return f

def sun(x=360, y=FLOOR, R=150, rise=(0.0, 1.5)):
    def f(c, lt, A):
        k = ease_out((lt - rise[0]) / (rise[1] - rise[0]))
        cy = FLOOR + R - (R + 40) * k
        sv = (FLOOR - cy) / R
        if sv <= -1: return
        a0 = 90.0 if sv >= 1 else math.degrees(math.asin(sv))
        box = [x - R, cy - R, x + R, cy + R]
        if sv >= 1: c['gd'].ellipse(box, outline=A + (255,), width=6)
        else: c['gd'].arc(box, 180 - a0, 360 + a0, fill=A + (255,), width=6)
    return f

def crowd(spot_x=360, n=7, look_at=None):
    """row of small grey figures; spotlit figure in middle"""
    def f(c, lt, A):
        xs = [70 + i * 96 for i in range(n)]
        for i, x in enumerate(xs):
            if i == n // 2: continue
            draw_figure(c['gd'], x, 'phone', s=0.62, color=(140, 140, 140), facing=1 if i < n // 2 else -1, phone=(90, 90, 90))
        draw_figure(c['gd'], xs[n // 2], 'stand', s=0.8, color=A)
    return f

def mirror(x=500, alpha_fn=None):
    """the figure facing a mirror with a ghost reflection"""
    def f(c, lt, A):
        gd = c['gd']
        gd.rounded_rectangle([x - 80, 640, x + 80, FLOOR - 10], radius=60, outline=WHITE + (255,), width=5)
        draw_figure(gd, x - 220, 'stand', facing=1)
        a = alpha_fn(lt) if alpha_fn else 0.6
        gc = tuple(int(0.6 * q + 0.4 * 255) for q in A)
        draw_figure(gd, x, 'stand', facing=-1, s=0.75, floor=FLOOR - 40, color=gc, alpha=int(255 * a))
    return f

def streak(n=7, miss=(), t0=0.2, step=0.22, y=820):
    """row of day boxes, ticked or missed"""
    def f(c, lt, A):
        gd, td = c['gd'], c['td']
        size = 72; gap = 14
        x0 = (W - (n * size + (n - 1) * gap)) / 2
        for i in range(n):
            k = clamp((lt - t0 - i * step) / 0.15)
            x = x0 + i * (size + gap)
            gd.rounded_rectangle([x, y, x + size, y + size], radius=10, outline=(200, 200, 200, 255), width=3)
            if k <= 0: continue
            if i in miss:
                gd.line([(x + 16, y + 16), (x + size - 16, y + size - 16)], fill=(130, 130, 130, int(255 * k)), width=7)
                gd.line([(x + size - 16, y + 16), (x + 16, y + size - 16)], fill=(130, 130, 130, int(255 * k)), width=7)
            else:
                gd.rounded_rectangle([x + 8, y + 8, x + size - 8, y + size - 8], radius=6, fill=A + (int(255 * k),))
    return f

def build_all():
    R = []
    # 15 Sun 27 Dec - next tuesday - tangerine
    r = Reel('15_next_tuesday_tangerine', '#FF8C1A', seed=15)
    r.text(3.0, [L(0, "YOU DON'T NEED", 72), L(0.35, '*JANUARY~1ST.*', 112), L(1.3, 'YOU NEED', 72), L(1.65, '*NEXT~TUESDAY.*', 112)], [cal_cycle_fn()])
    r.text(3.2, [L(0, 'JAN 1 IS JUST', 68), L(0.35, 'A MONDAY', 68), L(0.75, 'WITH', 68), L(1.05, '*FIREWORKS.*', 116)], [fig('shrug', 360), floaters(360, 700, '*', n=6)])
    r.swap(2.6, 'START NOW.', 'START JAN 1.', 1.0, [walk(260, 40)], [sit(330)], size=84)
    r.ring(4.0, [L(0, 'DAYS YOU GAVE', 60), L(0.3, '*AWAY~WAITING:*', 96)], [(0, '1'), (0.8, '2'), (1.4, '4'), (2.0, '5')], pose='slump', sub='5 FREE DAYS. GONE.')
    r.swap(2.6, 'NEW YEAR.', 'NEW YOU.', 1.0, [fig('stand', 360)], [walk(260, 50)])
    r.text(3.2, [L(0, 'THE BEST DAY', 68), L(0.35, 'TO START', 68), L(0.8, 'WAS NEVER JAN 1.', 64), L(1.6, '*IT~WAS~TODAY.*', 112)], [p_check(520), walk(240, 60)])
    r.cta(2.6, ["COMMENT *'TODAY'*", 'IF YOU START NOW.'], [walk(300, 100)])
    R.append(r)

    # 16 Mon 28 Dec - same goals - champagne
    r = Reel('16_same_goals_champagne', '#E8C98A', base=(10, 9, 8), seed=16)
    r.text(3.2, [L(0, 'STILL CHASING', 72), L(0.35, '*THE~SAME~GOALS*', 100), L(1.2, 'YOU SET', 64), L(1.5, 'LAST JANUARY?', 72)], [note_list(['GYM', 'READ', 'SAVE'], x=430, y=660), fig('slump', 260)])
    r.text(3.0, [L(0, 'SAME LIST.', 84), L(0.6, 'SAME SPEECH.', 84), L(1.3, '*SAME~YOU.*', 124)], [note_list(['GYM', 'READ', 'SAVE'], x=430, y=660), fig('stand', 260)])
    r.ring(4.0, [L(0, 'GOALS WRITTEN', 60), L(0.3, '*VS~GOALS~HIT:*', 96)], [(0, '3 / 0'), (0.8, '3 / 0'), (1.6, '3 / 0')], pose='shrug', sub='ANOTHER YEAR. SAME LIST.')
    r.swap(2.6, 'DO IT.', 'REWRITE IT.', 1.0, [p_desk(470), fig('stand', 300)], [note_list(['GYM', 'READ', 'SAVE'], x=430, y=660), fig('slump', 260)], size=86)
    r.text(3.4, [L(0, 'THE LIST', 72), L(0.35, 'WAS NEVER', 72), L(0.75, 'THE PROBLEM.', 72), L(1.6, '*YOU~NEVER~STARTED.*', 92)], [note_list(['GYM', 'READ', 'SAVE'], x=430, y=660, strike_at=1.6), fig('point', 260)])
    r.text(2.8, [L(0, 'ONE GOAL.', 84), L(0.5, '*ONE~STEP.*', 120), L(1.2, 'TODAY.', 84)], [p_check(520), walk(260, 70)])
    r.cta(2.6, ['SAVE THIS.', '*READ~IT~NEXT~DEC.*'], [walk(300, 100)])
    R.append(r)

    # 17 Tue 29 Dec - no resolution - teal
    r = Reel('17_no_resolution_teal', '#00D1B2', base=(7, 10, 10), seed=17)
    r.text(3.2, [L(0, "*DON'T*", 150), L(0.5, 'MAKE A NEW', 76), L(0.85, "YEAR'S RESOLUTION", 64), L(1.4, 'THIS YEAR.', 76)], [fig('hips', 360)])
    r.text(3.2, [L(0, 'A RESOLUTION', 68), L(0.35, 'IS A WISH.', 76), L(1.2, 'A SYSTEM', 68), L(1.55, '*IS~A~PLAN.*', 120)], [fig(mix('shrug', 'point', 1.2), 360)])
    r.swap(2.6, 'GET FIT.', '3 WALKS A WEEK.', 1.0, [fig('shrug', 360)], [walk(240, 60)], size=80)
    r.swap(2.6, 'READ MORE.', '10 PAGES A NIGHT.', 1.0, [fig('shrug', 360)], [p_desk(470), fig('stand', 300)], size=76)
    r.text(3.6, [L(0, 'GOALS DECIDE', 68), L(0.35, 'WHERE YOU GO.', 68), L(1.4, 'SYSTEMS DECIDE', 68), L(1.75, '*IF~YOU~GET~THERE.*', 92)], [streak(7, t0=1.6, step=0.15, y=860)])
    r.text(2.8, [L(0, 'SMALLER.', 84), L(0.45, 'DAILIER.', 84), L(0.9, '*BORING.*', 130), L(1.7, 'THAT WINS.', 72)], [walk(220, 60)])
    r.cta(2.6, ['COMMENT YOUR GOAL.', "*I'LL~MAKE~IT~A~SYSTEM.*"], [fig('point', 360), pulse_ring()])
    R.append(r)

    # 18 Wed 30 Dec - day one - fuchsia
    r = Reel('18_day_one_fuchsia', '#D946EF', seed=18)
    r.text(3.0, [L(0, 'STOP SAYING', 76), L(0.35, "*'ONE~DAY.'*", 130), L(1.2, 'START SAYING', 72), L(1.55, "*'DAY~ONE.'*", 130)], [fig(mix('sit', 'stand', 1.2), 360)])
    r.swap(2.6, 'ONE DAY.', 'DAY ONE.', 1.0, [sit(330)], [walk(260, 50)], size=100)
    r.text(3.4, [L(0, "'ONE DAY' LIVES", 68), L(0.35, 'IN YOUR HEAD.', 68), L(1.3, "'DAY ONE' LIVES", 68), L(1.65, '*IN~YOUR~CALENDAR.*', 92)], [calendar_fixed('DAY 1')])
    r.ring(4.0, [L(0, 'YEARS OF', 64), L(0.3, "*'ONE~DAY':*", 110)], [(0, '2023'), (0.8, '2024'), (1.4, '2025'), (2.0, '2026')], pose='slump', sub='STILL NOT TODAY.')
    r.swap(2.6, 'SOMEDAY.', 'MONDAY.', 1.0, [sit(330)], [p_check(500), fig('stand', 300)])
    r.text(3.0, [L(0, 'ONE OF THESE', 72), L(0.35, 'IS A DREAM.', 72), L(1.2, 'THE OTHER IS', 72), L(1.55, '*A~DATE.*', 140)], [walk(220, 60)])
    r.cta(2.6, ["COMMENT *'DAY ONE'*", 'AND MEAN IT.'], [walk(300, 100)])
    R.append(r)

    # 19 Thu 31 Dec - too old - sage
    r = Reel('19_too_old_to_start_sage', '#9BC59D', seed=19)
    r.text(3.2, [L(0, '*TOO~OLD*', 140), L(0.5, 'TO START?', 90), L(1.3, "YOU'LL BE", 72), L(1.6, '*5~YEARS~OLDER*', 104), L(2.2, 'ANYWAY.', 72)], [fig('shrug', 360)])
    r.ring(4.2, [L(0, 'IN 5 YEARS', 64), L(0.3, "YOU'RE THIS AGE", 64), L(0.6, '*EITHER~WAY:*', 96)], [(0, '2027'), (0.8, '2028'), (1.4, '2029'), (2.0, '2030'), (2.6, '2031')], pose='point', sub='TIME PASSES. START OR NOT.')
    r.swap(2.6, 'TOO LATE.', 'JUST IN TIME.', 1.0, [fig('slump', 360)], [walk(240, 60)], size=86)
    r.text(3.6, [L(0, 'RAY KROC BUILT', 64), L(0.35, 'MCDONALD\'S AT', 64), L(0.7, '*52.*', 150), L(1.7, 'SANDERS FRANCHISED', 60), L(2.05, 'KFC AT *62.*', 80)], [bars(200, [0.52, 0.62], t0=0.7, step=1.0, labels=['52', '62'], w=110, gap=60)])
    r.text(3.0, [L(0, 'THE CLOCK', 76), L(0.35, 'KEEPS MOVING.', 76), L(1.2, '*MOVE~WITH~IT.*', 112)], [clock(540, 640, speed=8), walk(200, 60)])
    r.cta(2.6, ['SEND THIS TO SOMEONE', "*WHO~THINKS~IT'S~LATE.*"], [walk(300, 100)])
    R.append(r)

    # 20 Fri 1 Jan - easy choices - ruby
    r = Reel('20_easy_choices_ruby', '#E0115F', seed=20)
    r.text(3.2, [L(0, '*EASY~CHOICES.*', 116), L(0.6, '*HARD~LIFE.*', 116), L(1.6, 'HARD CHOICES.', 76), L(2.0, 'EASY LIFE.', 76)], [fig(mix('sit', 'stand', 1.6), 360)])
    r.swap(2.6, 'TRAIN.', 'SLEEP IN.', 1.0, [p_dumbbell(470), fig('stand', 300)], [sit(330)])
    r.swap(2.6, 'SAVE.', 'SPEND.', 1.0, [fig('stand', 360)], [fig('phone', 330), floaters(430, 820, '$')])
    r.swap(2.6, 'SAY NO.', 'SAY YES.', 1.0, [fig('hips', 360)], [fig('shrug', 360)])
    r.text(3.6, [L(0, 'EVERY EASY CHOICE', 60), L(0.4, 'IS A LOAN.', 72), L(1.3, 'YOUR FUTURE', 72), L(1.65, '*PAYS~INTEREST.*', 108)], [fig(mix('stand', 'kneel', 1.6), 360)])
    r.text(2.8, [L(0, 'PICK YOUR', 80), L(0.4, '*HARD.*', 160), L(1.3, 'TODAY.', 80)], [p_dumbbell(470), fig('stand', 300)])
    r.cta(2.6, ['NEW YEAR.', '*PICK~THE~HARD~ONE.*'], [walk(300, 100)])
    R.append(r)

    # 21 Sat 2 Jan - never miss twice - amber
    r = Reel('21_never_miss_twice_amber', '#FFB000', seed=21)
    r.text(3.2, [L(0, '*NEVER*', 150), L(0.45, '*MISS~TWICE.*', 116), L(1.3, 'ONE BAD DAY', 72), L(1.65, 'IS FINE.', 72)], [streak(7, miss=(4,), t0=0.2, step=0.2, y=840)])
    r.text(3.0, [L(0, 'TWO BAD DAYS', 76), L(0.4, 'IS THE START OF', 64), L(1.0, '*A~NEW~HABIT.*', 112)], [streak(7, miss=(3, 4, 5, 6), t0=0.2, step=0.2, y=840)])
    r.ring(4.0, [L(0, 'MISSING ONE DAY', 60), L(0.3, '*BARELY~MATTERED.*', 92)], [(0, 'DAY 1'), (0.9, 'DAY 30'), (1.6, 'DAY 66')], pose='stand', sub='(LALLY ET AL., 2010)')
    r.swap(2.6, 'BACK TOMORROW.', 'FRESH START MONDAY.', 1.0, [walk(260, 40)], [sit(330)], size=70)
    r.text(3.2, [L(0, "IT'S NOT THE", 72), L(0.35, 'SLIP', 90), L(0.8, 'THAT KILLS YOU.', 72), L(1.6, "*IT'S~THE~SPIRAL.*", 104)], [fig(mix('stand', 'slump', 1.6), 360)])
    r.text(2.8, [L(0, 'FELL OFF?', 84), L(0.6, '*GET~BACK~ON.*', 116), L(1.4, 'TODAY.', 84)], [walk(220, 60)])
    r.cta(2.6, ["COMMENT *'BACK'*", "IF TODAY'S YOUR RESTART."], [walk(300, 100)])
    R.append(r)

    # 22 Sun 3 Jan - snooze - sky
    r = Reel('22_snooze_sky', '#38BDF8', base=(7, 9, 12), seed=22)
    r.text(3.2, [L(0, 'YOU LOSE', 76), L(0.35, '*THE~WHOLE~DAY*', 104), L(1.1, 'AT', 72), L(1.35, '*6:01.*', 150)], [alarm(540, 820, '6:00', ring_at=0.0), fig('sit', 260)])
    r.swap(2.6, 'GET UP.', 'SNOOZE.', 1.0, [alarm(540, 650, '6:00'), fig('stand', 260)], [alarm(540, 650, '6:09'), fig('slump', 260)])
    r.text(3.4, [L(0, 'THE FIRST THING', 68), L(0.35, 'YOU DO EACH DAY', 68), L(1.0, 'IS', 68), L(1.3, '*BREAK~A~PROMISE*', 100), L(2.0, 'TO YOURSELF.', 68)], [alarm(540, 650, '6:18', ring_at=0.0), fig('slump', 260)])
    r.ring(4.0, [L(0, 'SNOOZES', 64), L(0.3, '*THIS~YEAR:*', 110)], [(0, '1'), (0.8, '90'), (1.4, '250'), (2.0, '365')], pose='slump', sub='365 BROKEN PROMISES.')
    r.text(3.2, [L(0, 'WIN THE', 80), L(0.4, '*FIRST~5~MINUTES.*', 104), L(1.3, 'THE DAY', 72), L(1.65, 'FOLLOWS.', 72)], [sun(360, rise=(0.2, 1.6)), walk(200, 70)])
    r.cta(2.6, ['ALARM ACROSS THE ROOM.', '*TONIGHT.*'], [walk(300, 100)])
    R.append(r)

    # 23 Mon 4 Jan - overstimulated - chartreuse
    r = Reel('23_overstimulated_chartreuse', '#C8FF2E', seed=23)
    r.text(3.0, [L(0, "YOU'RE NOT", 80), L(0.35, '*LAZY.*', 150), L(1.2, "YOU'RE", 76), L(1.5, '*OVERSTIMULATED.*', 96)], [phone_glow(330), floaters(430, 760, '!', n=6)])
    r.text(3.4, [L(0, 'NO WONDER', 72), L(0.35, 'A BOOK FEELS', 72), L(0.8, '*BORING.*', 130), L(1.7, "YOUR BRAIN'S ON", 64), L(2.05, 'FAST-FORWARD.', 72)], [p_desk(540, True), phone_glow(300)])
    r.swap(2.6, 'FOCUS.', 'SWIPE.', 1.0, [p_desk(470), fig('stand', 300)], [phone_glow(330)])
    r.swap(2.6, 'SILENCE.', 'NOISE.', 1.0, [fig('stand', 360)], [phone_glow(330), floaters(430, 760, '!', n=4)])
    r.text(3.6, [L(0, 'TRY THIS:', 76), L(0.5, '*NO~PHONE*', 124), L(1.1, 'FOR THE FIRST', 68), L(1.45, 'HOUR OF THE DAY.', 68)], [fig(mix('phone', 'stand', 0.5), 330)])
    r.text(2.8, [L(0, 'BORED IS', 80), L(0.4, '*WHERE~FOCUS*', 116), L(1.1, 'COMES BACK.', 80)], [p_desk(470), fig('stand', 300)])
    r.cta(2.6, ['SAVE THIS.', '*TRY~IT~TOMORROW.*'], [fig('stand', 360), pulse_ring()])
    R.append(r)

    # 24 Tue 5 Jan - room louder - indigo
    r = Reel('24_room_louder_indigo', '#6366F1', seed=24)
    r.text(3.2, [L(0, "YOU DON'T LACK", 72), L(0.35, '*WILLPOWER.*', 120), L(1.2, 'YOUR ROOM IS', 72), L(1.55, '*LOUDER*', 140), L(2.2, 'THAN YOUR GOALS.', 64)], [sofa(540, dim=False), phone_glow(260)])
    r.swap(2.6, 'BOOK ON PILLOW.', 'PHONE ON PILLOW.', 1.0, [p_desk(470), fig('stand', 300)], [phone_glow(330)], size=72)
    r.swap(2.6, 'SHOES BY DOOR.', 'SHOES IN CLOSET.', 1.0, [p_door(520, 0.8), fig('point', 300)], [p_door(580, dim=True), sit(300)], size=72)
    r.text(3.4, [L(0, 'WHATEVER YOU', 72), L(0.35, '*SEE~FIRST*', 124), L(1.1, 'IS WHAT', 72), L(1.45, 'YOU DO FIRST.', 72)], [p_desk(470), fig('stand', 300)])
    r.text(3.4, [L(0, "DON'T FIGHT", 76), L(0.35, 'YOUR ROOM.', 76), L(1.2, '*REDESIGN~IT.*', 116)], [p_dumbbell(500), p_door(620, 0.8), walk(180, 50)])
    r.text(2.6, [L(0, 'MAKE THE GOOD', 72), L(0.4, '*OBVIOUS.*', 130), L(1.2, 'HIDE THE BAD.', 72)], [p_desk(470), fig('stand', 300)])
    r.cta(2.6, ['CHANGE ONE THING', '*IN~YOUR~ROOM~TONIGHT.*'], [walk(300, 100)])
    R.append(r)

    # 25 Wed 6 Jan - busy costume - copper
    r = Reel('25_busy_costume_copper', '#D9773B', base=(10, 9, 8), seed=25)
    r.text(3.2, [L(0, "YOU'RE NOT", 80), L(0.35, '*PRODUCTIVE.*', 116), L(1.2, "YOU'RE BUSY.", 80), L(1.9, 'BUSY IS A', 68), L(2.2, '*COSTUME.*', 110)], [walk(140, 130, step=12)])
    r.swap(2.6, 'DEEP WORK.', '40 EMAILS.', 1.0, [p_desk(470), fig('stand', 300)], [p_desk(540, True), phone_glow(300)])
    r.swap(2.6, 'ONE THING.', 'TEN TABS.', 1.0, [p_desk(470), fig('stand', 300)], [fig('shrug', 360), floaters(360, 760, '?')])
    r.text(4.0, [L(0, 'HOURS BUSY:', 64), L(0.3, '*10.*', 130), L(1.4, 'HOURS ON WHAT', 64), L(1.75, 'MATTERS:', 64), L(2.2, '*0.*', 150)],
           [bars(230, [1.0, 0.04], t0=0.3, step=1.6, labels=['BUSY', 'REAL'], w=110, gap=60)])
    r.text(3.2, [L(0, 'MOTION', 80), L(0.35, 'FEELS LIKE', 72), L(0.8, '*PROGRESS.*', 124), L(1.6, "IT ISN'T.", 80)], [walk(140, 0, step=12)])
    r.text(2.8, [L(0, 'DO THE', 80), L(0.35, '*ONE~THING*', 124), L(1.0, 'FIRST.', 80)], [p_check(500), fig('stand', 300)])
    r.cta(2.6, ["COMMENT YOUR", '*ONE~THING.*'], [walk(300, 100)])
    R.append(r)

    # 26 Thu 7 Jan - nobody watching - seafoam
    r = Reel('26_nobody_is_watching_seafoam', '#5EEAD4', base=(7, 10, 10), seed=26)
    r.text(3.2, [L(0, '*NOBODY*', 150), L(0.45, 'IS WATCHING YOU', 72), L(0.9, 'AS CLOSELY', 72), L(1.25, 'AS YOU THINK.', 72)], [crowd()])
    r.text(3.0, [L(0, "THEY'RE TOO BUSY", 64), L(0.4, 'WORRYING', 72), L(0.8, '*ABOUT~THEMSELVES.*', 96)], [crowd()])
    r.ring(4.4, [L(0, 'GUESSED WHO', 64), L(0.3, '*NOTICED~THEIR~SHIRT:*', 84)], [(0, '50%'), (1.4, '23%')], pose='stand',
           prog=lambda lt: 0.5 if lt < 1.4 else 0.5 - 0.27 * ease_out((lt - 1.4) / 0.5), sub='GUESSED 50%. REALITY 23%. (GILOVICH, 2000)')
    r.swap(2.6, 'POST IT.', 'WHAT WILL THEY THINK?', 1.0, [phone_glow(330)], [fig('slump', 360)], size=66)
    r.text(3.2, [L(0, "THAT'S NOT SAD.", 72), L(0.8, "THAT'S", 72), L(1.15, '*FREEDOM.*', 140)], [fig(mix('slump', 'stand', 0.8), 360), pulse_ring()])
    r.text(2.8, [L(0, 'DO THE', 80), L(0.35, '*EMBARRASSING*', 108), L(1.0, 'THING.', 80)], [walk(220, 70)])
    r.cta(2.6, ['SEND THIS TO SOMEONE', '*WHO~NEEDS~IT.*'], [walk(300, 100)])
    R.append(r)

    # 27 Fri 8 Jan - jealousy - envy green
    r = Reel('27_jealousy_is_a_map_green', '#39D353', seed=27)
    r.text(3.2, [L(0, 'STOP BEING', 76), L(0.35, '*JEALOUS.*', 140), L(1.2, "IT'S SHOWING YOU", 64), L(1.6, '*WHAT~YOU~WANT.*', 104)], [fig('stand', 260), ghost(500, 0.6, pose='point')])
    r.text(3.2, [L(0, "YOU'RE NOT", 76), L(0.35, 'JEALOUS OF', 76), L(0.75, 'EVERYONE.', 76), L(1.5, '*ONLY~SOME.*', 124)], [crowd()])
    r.text(3.4, [L(0, 'THAT FEELING', 72), L(0.35, 'IS A', 72), L(0.7, '*MAP.*', 160), L(1.5, 'NOT A', 72), L(1.85, 'VERDICT.', 80)], [orbit(), fig('stand', 360)])
    r.swap(2.6, 'STUDY THEM.', 'HATE THEM.', 1.0, [fig('point', 330)], [fig('hips', 330, facing=-1)])
    r.swap(2.6, 'COPY THE WORK.', 'COPY THE ENVY.', 1.0, [p_desk(470), fig('stand', 300)], [phone_glow(330)], size=80)
    r.text(3.0, [L(0, 'WRITE DOWN', 72), L(0.35, 'WHO YOU ENVY.', 72), L(1.1, "*THAT'S~YOUR~LIST.*", 100)], [note_list(['WHO', 'WHAT', 'HOW'], x=430, y=680), fig('point', 260)])
    r.cta(2.6, ['WHO ARE YOU', '*JEALOUS~OF?*  COMMENT.'], [fig('stand', 360), pulse_ring()])
    R.append(r)

    # 28 Sat 9 Jan - worst they can say is no - scarlet
    r = Reel('28_worst_they_say_is_no_scarlet', '#FF3B30', seed=28)
    r.text(3.2, [L(0, 'THE WORST', 76), L(0.35, 'THEY CAN SAY', 76), L(0.8, 'IS', 76), L(1.05, '*NO.*', 170), L(1.9, 'YOU ALREADY', 68), L(2.25, 'HAVE NO.', 76)], [p_door(520), fig('stand', 260)])
    r.swap(2.6, 'ASK.', 'ASSUME.', 1.0, [p_door(520, 0.8), fig('point', 300)], [p_door(580, dim=True), sit(300)])
    r.grid(4.2, [L(0, '10 ASKS.', 84), L(0.45, '9 NOs.', 84), L(1.3, '*1~YES~CHANGES~IT~ALL.*', 84)], 2, 5, 9, 1.0, y0=900)
    r.text(3.4, [L(0, 'THE RAISE.', 72), L(0.4, 'THE DATE.', 72), L(0.8, 'THE CLIENT.', 72), L(1.6, '*ALL~BEHIND~ONE~ASK.*', 92)], [p_door(520, lambda lt: clamp((lt - 1.6) / 0.4)), fig('stand', 260)])
    r.text(3.0, [L(0, "'NO' COSTS YOU", 72), L(0.4, '*10~SECONDS.*', 120), L(1.2, 'NOT ASKING', 72), L(1.55, '*COSTS~YEARS.*', 116)], [clock(540, 640, speed=10), fig('stand', 250)])
    r.cta(2.6, ['WHAT WILL YOU', '*ASK~FOR~THIS~WEEK?*'], [p_door(560, 0.8), walk(260, 90)])
    R.append(r)
    return R

def cal_cycle_fn():
    def f(c, lt, A):
        days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
        lab = 'JAN 1' if lt < 1.3 else days[int((lt - 1.3) / 0.25) % 7] if lt < 2.3 else 'TUE'
        calendar(c['gd'], 520, 700, lab, A)
        draw_figure(c['gd'], 250, 'stand' if lt < 1.3 else 'point')
    return f

def calendar_fixed(label):
    def f(c, lt, A):
        calendar(c['gd'], 520, 700, label, A)
        draw_figure(c['gd'], 250, 'point')
    return f

if __name__ == '__main__':
    reels = build_all()
    mode = sys.argv[1]
    sel = sys.argv[2:] or [r.name[:2] for r in reels]
    for r in reels:
        if r.name[:2] not in sel: continue
        v = r.build()
        if mode == 'preview':
            ts = []; t = 0
            for kind, dur, d in r.items:
                ts += [t + 0.15, t + dur * 0.85]; t += dur
            v.render(OUT, preview_times=ts[:18])
        else:
            print(v.render(OUT), flush=True)
