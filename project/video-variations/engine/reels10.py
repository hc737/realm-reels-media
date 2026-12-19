import sys
from reel import *

def five(c, lt, A):
    for i, x in enumerate([130, 245, 475, 590]):
        draw_figure(c['gd'], x, 'stand', s=0.8, color=(170, 170, 170), facing=1 if x < 360 else -1)
    draw_figure(c['gd'], 360, 'stand')
    if lt > 2.1:
        k = clamp((lt - 2.1) / 0.3)
        draw_figure(c['gd'], 360, 'stand', color=A)

def cal_cycle(c, lt, A):
    days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
    calendar(c['gd'], 520, 700, days[int(lt / 0.3) % 7], A)
    draw_figure(c['gd'], 250, 'stand')

def vanish(c, lt, A):
    a = 1.0 if lt < 0.5 else (0.0 if lt < 1.4 else clamp((lt - 1.4) / 0.4))
    col = WHITE if lt < 1.4 else A
    draw_figure(c['gd'], 360, 'stand', color=col, alpha=int(255 * a))

def build_all():
    R = []
    # 5 comfort zone - violet
    r = Reel('05_comfort_zone_violet', '#A855F7', seed=5)
    r.text(3.0, [L(0, 'YOUR', 70), L(0.3, '*COMFORT~ZONE*', 104), L(1.0, 'IS KILLING YOU.', 72), L(1.7, '*SLOWLY.*', 128)], [sit(330)])
    r.text(3.0, [L(0, 'IT FEELS LIKE', 64), L(0.35, '*REST.*', 130), L(1.4, "IT'S ACTUALLY", 64), L(1.75, '*RUST.*', 130)], [sit(330)])
    r.swap(2.6, 'GO OUT.', 'STAY IN.', 1.0, [p_door(520, 0.9), fig('point', 320)], [p_door(580, dim=True), sit(300)])
    r.swap(2.6, 'TRY.', 'SCROLL.', 1.0, [p_desk(470), fig('stand', 300)], [p_desk(540, True), phone_glow(300)])
    r.swap(2.6, 'GROW.', 'SETTLE.', 1.0, [walk(260, 40)], [sit(330)])
    r.ring(4.2, [L(0, 'ONE YEAR LATER:', 56), L(0.3, '*SAME~COUCH.*', 100)], [(0, '2026'), (1.2, '2027'), (1.8, '2028'), (2.4, '2029')], pose='slump', sub='SAME LIFE.')
    r.text(3.2, [L(0, 'GROWTH LIVES', 64), L(0.35, 'ONE STEP OUTSIDE', 64), L(1.0, "*WHAT'S~EASY.*", 110)], [p_door(560, 1.0), walk(200, 90)])
    r.cta(2.6, ['GET UNCOMFORTABLE', '*ON~PURPOSE.*'], [walk(300, 100)])
    R.append(r)

    # 6 phone - hot pink
    r = Reel('06_your_phone_knows_pink', '#FF2D87', seed=6)
    r.text(3.0, [L(0, 'YOUR PHONE', 80), L(0.4, '*KNOWS~YOU*', 120), L(1.2, 'BETTER THAN', 72), L(1.55, '*YOU~DO.*', 124)], [phone_glow(330)])
    r.text(3.0, [L(0, 'IT KNOWS WHEN', 64), L(0.35, "YOU'RE BORED.", 64), L(1.0, "WHEN YOU'RE SAD.", 64), L(1.7, "*WHEN~YOU'RE~WEAK.*", 90)], [phone_glow(330)])
    r.ring(4.0, [L(0, 'YOU PICK IT UP', 60), L(0.3, '*96~TIMES~A~DAY.*', 96)], [(0, 'x1'), (0.9, 'x24'), (1.5, 'x60'), (2.1, 'x96')], pose='stand', sub='(ASURION SURVEY, 2019)')
    r.swap(2.6, 'READ.', 'REFRESH.', 1.0, [p_desk(470), fig('stand', 300)], [p_desk(540, True), phone_glow(300)])
    r.swap(2.6, 'SLEEP.', 'SCROLL.', 1.0, [sit(330)], [phone_glow(330)])
    r.text(3.2, [L(0, "IT'S NOT A PHONE.", 64), L(0.8, "IT'S A", 64), L(1.15, '*SLOT~MACHINE.*', 110)], [phone_glow(330), floaters(430, 860, '$')])
    r.text(2.8, [L(0, 'PUT IT DOWN', 80), L(0.5, '*FOR~ONE~HOUR.*', 104)], [fig(mix('phone', 'stand', 0.5), 330)])
    r.cta(2.6, ['FOLLOW, THEN', '*PUT~IT~DOWN.*'], [fig('stand', 360), pulse_ring()])
    R.append(r)

    # 7 motivation - blue
    r = Reel('07_motivation_is_a_lie_blue', '#3B82F6', seed=7)
    r.text(3.0, [L(0, '*MOTIVATION*', 124), L(0.5, 'IS A LIE', 92), L(1.1, 'THEY SOLD YOU.', 80)], [fig(mix('stand', 'shrug', 1.1), 360)])
    r.text(3.4, [L(0, 'MOTIVATION SHOWS UP', 56), L(0.4, '*WHEN~IT~WANTS.*', 96), L(1.6, 'DISCIPLINE SHOWS UP', 56), L(2.0, '*ANYWAY.*', 130)], [walk(220, 50)])
    r.swap(2.6, 'FEEL LIKE IT.', 'DO IT ANYWAY.', 1.0, [sit(330)], [p_dumbbell(470), fig('stand', 320)], size=84)
    r.swap(2.6, 'WAIT.', 'START.', 1.0, [sit(330)], [p_check(470), walk(300, 50)])
    r.text(4.0, [L(0, 'MOTIVATION:', 60), L(0.3, '*SOME~DAYS.*', 96), L(1.8, 'DISCIPLINE:', 60), L(2.1, '*EVERY~DAY.*', 110)],
           [bars(150, [0.25, 0.8, 0.15, 0.55, 0.1], t0=0.3, step=0.2, labels=['M', 'T', 'W', 'T', 'F'])])
    r.text(3.0, [L(0, "DON'T WAIT TO", 64), L(0.35, '*FEEL~READY.*', 110), L(1.4, 'FEELINGS FOLLOW', 60), L(1.75, '*ACTION.*', 130)], [walk(200, 70)])
    r.cta(2.6, ['FOLLOW FOR', '*DAILY~DISCIPLINE.*'], [walk(300, 100)])
    R.append(r)

    # 8 five people - mint
    r = Reel('08_five_people_mint', '#34F5A0', seed=8)
    r.text(3.2, [L(0, "YOU'RE THE AVERAGE", 64), L(0.4, 'OF THE', 64), L(0.7, '*5~PEOPLE*', 130), L(1.5, 'AROUND YOU.', 72), L(2.1, '*LOOK~AROUND.*', 96)], [five])
    r.grid(4.2, [L(0, '5 FRIENDS.', 80), L(0.5, '4 OF THEM', 64), L(0.85, '*SETTLED.*', 120)], 1, 5, 4, 0.85, y0=960)
    r.text(3.2, [L(0, 'GUESS WHERE', 68), L(0.35, 'THAT LEAVES', 68), L(1.0, '*YOU.*', 160)], [fig(mix('stand', 'slump', 1.0), 360)])
    r.swap(2.6, 'BUILD.', 'GOSSIP.', 1.0, [p_desk(470), fig('stand', 300)], [fig('shrug', 300), fig('shrug', 470, facing=-1, s=0.85)])
    r.swap(2.6, 'GYM.', 'GAMES.', 1.0, [p_dumbbell(470), fig('stand', 300)], [p_dumbbell(600, True), phone_glow(320)])
    r.text(3.4, [L(0, "YOU DON'T NEED", 64), L(0.35, 'NEW GOALS.', 64), L(1.1, 'YOU NEED', 64), L(1.45, '*NEW~ROOMS.*', 120)], [p_door(560, 1.0), walk(150, 80)])
    r.cta(2.6, ['TAG THE FRIEND', '*WHO~PUSHES~YOU.*'], [fig('stand', 360), pulse_ring()])
    R.append(r)

    # 9 4000 weeks - red
    r = Reel('09_4000_weeks_red', '#FF2440', base=(11, 8, 9), seed=9)
    r.text(3.2, [L(0, 'YOU GET ABOUT', 68), L(0.35, '*4,000~WEEKS.*', 116), L(1.3, "IF YOU'RE 25,", 64), L(1.7, '*1,300~ARE~GONE.*', 96)], [clock(540, 640), fig('stand', 250)])
    r.text(3.0, [L(0, 'THIS WEEK', 72), L(0.35, '*COUNTS.*', 130), L(1.3, 'EVEN IF', 64), L(1.6, 'YOU WASTE IT.', 72)], [clock(540, 640, speed=12), fig(mix('stand', 'slump', 1.3), 250)])
    r.ring(4.2, [L(0, 'WEEKS LEFT:', 64)], [(0, '2,700'), (0.8, '2,699'), (1.4, '2,698'), (2.0, '2,697'), (2.6, '2,696')], pose='stand',
           prog=lambda lt: 1 - 0.5 * clamp(lt / 4), sub='TICK. TICK. TICK.')
    r.swap(2.6, 'CALL MOM.', 'NEXT WEEK.', 1.0, [phone_glow(330)], [sit(330)], size=84)
    r.swap(2.6, 'TRAVEL.', 'SOMEDAY.', 1.0, [walk(260, 40)], [sit(330)])
    r.text(3.4, [L(0, 'SOMEDAY', 72), L(0.35, 'IS NOT A', 72), L(0.75, '*DAY~OF~THE~WEEK.*', 96)], [cal_cycle])
    r.cta(2.6, ['SPEND THIS WEEK', '*LIKE~IT~COUNTS.*'], [walk(300, 100)])
    R.append(r)

    # 10 overthinking - yellow
    r = Reel('10_overthinking_yellow', '#FFE135', seed=10)
    r.text(3.0, [L(0, "YOU DON'T NEED", 72), L(0.35, '*MORE~INFO.*', 120), L(1.2, 'YOU NEED TO', 72), L(1.55, '*START.*', 150)], [phone_glow(330)])
    r.ring(4.0, [L(0, 'VIDEOS WATCHED', 56), L(0.3, 'ON HOW TO START:', 56)], [(0, '1'), (0.8, '12'), (1.4, '31'), (2.0, '47')], pose='slump', sub='TIMES ACTUALLY STARTED: 0')
    r.swap(2.6, 'RESEARCH.', 'RE-RESEARCH.', 1.0, [p_desk(470), fig('stand', 300)], [p_desk(540, True), phone_glow(300)], size=84)
    r.swap(2.6, 'PLAN.', 'RE-PLAN.', 1.0, [p_desk(470), fig('stand', 300)], [fig('slump', 330), floaters(360, 760, '?')])
    r.text(3.2, [L(0, "CLARITY DOESN'T", 64), L(0.35, 'COME FROM', 64), L(0.7, '*THINKING.*', 116), L(1.6, 'IT COMES FROM', 64), L(1.95, '*DOING.*', 130)], [walk(200, 70)])
    r.text(2.6, [L(0, '*5~MINUTES.*', 130), L(0.6, 'START BADLY.', 80), L(1.2, 'START NOW.', 80)], [p_check(520), walk(260, 80)])
    r.cta(2.6, ["COMMENT *'STARTED'*", 'WHEN YOU DO.'], [walk(300, 100)])
    R.append(r)

    # 11 excuses - coral
    r = Reel('11_whats_your_excuse_coral', '#FF7A59', seed=11)
    r.text(3.0, [L(0, "WHAT'S YOUR", 76), L(0.35, '*EXCUSE*', 140), L(1.0, 'TODAY?', 90), L(1.8, "I'LL WAIT.", 72)], [clock(560, 640, speed=3), fig('hips', 330, facing=-1)])
    r.text(3.6, [L(0, 'TOO TIRED.', 72), L(0.5, 'TOO BUSY.', 72), L(1.0, 'NOT READY.', 72), L(1.5, 'BAD TIMING.', 72), L(2.3, '*SAME~EXCUSE.*', 96), L(2.7, '*NEW~DAY.*', 96)], [sit(470)])
    r.swap(2.6, 'GYM.', 'TOMORROW.', 1.0, [p_dumbbell(470), fig('stand', 300)], [p_dumbbell(600, True), sit(330)])
    r.swap(2.6, 'APPLY.', 'NEXT YEAR.', 1.0, [p_door(500, 0.9), fig('point', 320)], [p_door(580, dim=True), sit(300)])
    r.grid(4.0, [L(0, 'EXCUSES', 80), L(0.4, "DON'T EXPIRE.", 80), L(1.5, '*NEITHER~DOES~REGRET.*', 80)], 3, 5, 9, 1.5, y0=800)
    r.text(3.0, [L(0, 'YOU CAN HAVE', 64), L(0.35, '*EXCUSES*', 120), L(1.0, 'OR', 64), L(1.3, '*RESULTS.*', 130), L(2.1, 'NOT BOTH.', 64)], [walk(200, 70)])
    r.cta(2.6, ['COMMENT YOUR EXCUSE.', '*THEN~BREAK~IT.*'], [walk(300, 100)])
    R.append(r)

    # 12 nobody is coming - ice blue
    r = Reel('12_nobody_is_coming_ice', '#9FD8FF', base=(7, 9, 12), seed=12)
    r.text(3.2, [L(0, '*NOBODY*', 150), L(0.5, 'IS COMING', 88), L(0.95, 'TO SAVE YOU.', 88)], [p_door(520), fig('stand', 260)])
    r.text(3.4, [L(0, 'NOT YOUR PARENTS.', 60), L(0.5, 'NOT LUCK.', 60), L(1.0, 'NOT MONDAY.', 60), L(1.5, "NOT 'THE RIGHT TIME.'", 60)], [p_door(520), clock(560, 640, speed=8), fig('stand', 260)])
    r.swap(2.6, 'MOVE.', 'WAIT.', 1.0, [walk(260, 40)], [p_door(520), fig('stand', 260)])
    r.ring(4.0, [L(0, 'YOU WAITED', 64), L(0.35, '*1,000~DAYS.*', 110)], [(0, '1'), (0.7, '90'), (1.4, '400'), (2.1, '1,000')], pose='stand', sub='THE DOOR NEVER OPENED.')
    r.text(3.2, [L(0, "THAT'S THE", 72), L(0.35, '*BEST~NEWS*', 120), L(1.0, "YOU'LL HEAR TODAY.", 64)], [fig(mix('stand', 'point', 1.0), 330)])
    r.text(3.4, [L(0, 'BECAUSE IT MEANS', 64), L(0.5, 'THE ONE WHO', 64), L(0.9, 'SAVES YOU', 72), L(1.5, '*IS~YOU.*', 160)],
           [p_door(560, lambda lt: clamp((lt - 1.5) / 0.4)), walk(200, 80)], fx=[lambda v, t0: v.flash(t0 + 1.5, 0.3, 0.5)])
    r.cta(2.6, ['SEND THIS TO SOMEONE', "*WHO'S~STILL~WAITING.*"], [p_door(560, 0.6)])
    R.append(r)

    # 13 1% - lavender
    r = Reel('13_one_percent_lavender', '#8B8CFF', seed=13)
    r.text(3.2, [L(0, 'DO THIS FOR', 72), L(0.35, '*1~YEAR*', 140), L(1.2, "AND YOU WON'T", 68), L(1.55, '*RECOGNIZE~YOURSELF.*', 88)], [orbit(), fig('stand', 360)])
    r.text(3.0, [L(0, 'GET', 80), L(0.3, '*1%~BETTER*', 130), L(1.0, 'EVERY DAY.', 80), L(1.7, "THAT'S IT.", 64)], [walk(220, 50)])
    r.ring(4.4, [L(0, '1.01 ^ 365 =', 72)], [(0, '1.0x'), (0.8, '1.5x'), (1.4, '4.6x'), (2.0, '12x'), (2.6, '37x')], pose='point', sub='37 TIMES BETTER.')
    r.text(3.4, [L(0, 'BUT 1% WORSE', 68), L(0.35, 'EVERY DAY?', 68), L(1.1, '*0.03x.*', 160), L(2.0, 'ALMOST NOTHING LEFT.', 56)], [fig(mix('stand', 'kneel', 1.1), 360)])
    r.swap(2.6, 'ONE PAGE.', 'ONE REEL.', 1.0, [p_desk(470), fig('stand', 300)], [p_desk(540, True), phone_glow(300)])
    r.text(2.8, [L(0, 'SMALL DAYS', 80), L(0.4, 'BUILD', 80), L(0.8, '*BIG~YEARS.*', 120)], [bars(130, [0.12, 0.22, 0.38, 0.6, 1.0])])
    r.cta(2.6, ['FOLLOW FOR', '*YOUR~DAILY~1%.*'], [walk(300, 100)])
    R.append(r)

    # 14 disappear - rose gold
    r = Reel('14_disappear_6_months_rose', '#F4A6A0', base=(10, 9, 9), seed=14)
    r.text(3.2, [L(0, '*DISAPPEAR*', 130), L(0.5, 'FOR 6 MONTHS.', 84), L(1.4, 'COME BACK', 72), L(1.75, '*UNRECOGNIZABLE.*', 100)], [vanish])
    r.text(3.2, [L(0, 'NO POSTS.', 72), L(0.5, 'NO ANNOUNCING.', 72), L(1.0, 'NO EXCUSES.', 72), L(1.7, '*JUST~WORK.*', 120)], [p_desk(470), fig('stand', 320)])
    r.ring(4.2, [L(0, 'QUIET DAYS:', 64)], [(0, '1'), (0.8, '30'), (1.4, '90'), (2.0, '180')], pose='stand', sub='NOBODY SAW IT. GOOD.')
    r.swap(2.6, 'POST IT.', 'PROVE IT.', 1.0, [phone_glow(320)], [p_dumbbell(470), fig('stand', 320)])
    r.swap(2.6, 'TALK.', 'BUILD.', 1.0, [fig('shrug', 330)], [p_desk(470), fig('stand', 320)])
    r.text(3.4, [L(0, 'LET THEM', 72), L(0.35, '*WONDER*', 130), L(1.1, 'WHAT HAPPENED', 64), L(1.5, 'TO YOU.', 64)], [fig('stand', 300), ghost(520, 0.4, pose='slump')])
    r.cta(2.6, ['SAVE THIS.', '*DAY~1~STARTS~NOW.*'], [walk(300, 100)])
    R.append(r)
    return R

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
            v.render('/home/user/out10', preview_times=ts[:18])
        elif mode == 'vo':
            pass
        else:
            print(v.render('/home/user/out10'), flush=True)
