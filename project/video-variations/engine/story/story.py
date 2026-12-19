"""Story reels: pinned title + live counter + voice-timed captions + beat-driven scenes."""
import sys, json, math, re, os, subprocess
sys.path.insert(0, '/mnt/project-files/video-variations/engine')
sys.dont_write_bytecode = True
from reel import *   # engine + common + atoms

TITLE_Y = 150
CAP_Y = 548
def chunk_line(text):
    """'4 hours a day costs you *8 years.*' -> cards of 1-3 (word, accent) pairs"""
    toks = []; inacc = False
    for w in text.split():
        if w.startswith('*'): inacc = True
        acc = inacc
        if w.rstrip('.,?!').endswith('*') or w.endswith('*'): inacc = False
        toks.append((w.replace('*', ''), acc))
    cards, cur = [], []
    for w, a in toks:
        cur.append((w, a))
        plain = ' '.join(x for x, _ in cur)
        if len(cur) == 3 or w[-1:] in '.?!,' or len(plain) > 13:
            cards.append(cur); cur = []
    if cur: cards.append(cur)
    return cards

class Story:
    def __init__(self, key, spec, vo_json, scene_fn, counter_fn=None, bpm=92):
        self.key, self.spec = key, spec
        self.meta = json.load(open(vo_json))
        self.dur = self.meta['dur']
        self.v = Video(spec['name'], spec['accent'], self.dur, bpm=bpm, seed=int(key))
        self.v.pulse_from = 0.0
        self.A = self.v.accent
        self.scene_fn, self.counter_fn = scene_fn, counter_fn
        self.lines = self.meta['lines']
        # beats: (tag, start)
        self.beats = []
        for ln in self.lines:
            if not self.beats or self.beats[-1][0] != ln['tag']:
                self.beats.append((ln['tag'], ln['start'] - (0.25 if self.beats else ln['start'])))
        # caption cards with times
        self.cards = []
        for ln in self.lines:
            cards = chunk_line(ln['text'])
            lens = [sum(len(w) + 1 for w, _ in c) + (4 if c[-1][0][-1:] in '.,?!' else 0) for c in cards]
            tot = sum(lens); t = ln['start']; span = ln['end'] - ln['start']
            for c, L_ in zip(cards, lens):
                self.cards.append([t, t + span * L_ / tot, c]); t += span * L_ / tot
        for i in range(len(self.cards) - 1):
            self.cards[i][1] = min(self.cards[i + 1][0], self.cards[i][1] + 0.35)
        self.cards[-1][1] = self.dur - 0.5
        # sfx
        v = self.v
        v.sfx('boom', 0.02); v.shake(0.02, 0.3, 12)
        for tag, t in self.beats[1:]: v.sfx('whoosh', t)
        for t0, _, c in self.cards:
            if any(a for _, a in c): v.sfx('pop', t0)
        v.scenes.append((0, self.dur, 'spot', self.frame))

    def bt(self, tag):
        for b in self.beats:
            if b[0] == tag: return b[1]
        return 1e9

    def beat_at(self, t):
        cur = self.beats[0]
        for b in self.beats:
            if t >= b[1]: cur = b
        return cur[0], t - cur[1]

    def frame(self, c):
        t = c['t']; A = self.A
        tag, blt = self.beat_at(t)
        floor_line(c)
        self.scene_fn(self, c, t, tag, blt, A)
        if self.counter_fn: self.counter_fn(self, c, t, tag, blt, A)
        self.draw_title(c, t)
        self.draw_caption(c, t)
        c['fade'] = 1 - 0.8 * clamp((t - (self.dur - 0.5)) / 0.5)

    def draw_title(self, c, t):
        txt = self.spec['title']
        size = 50
        while font(FONT_B, size).getlength(txt) > W - 150: size -= 2
        tw = font(FONT_B, size).getlength(txt)
        x0, x1 = (W - tw) / 2 - 28, (W + tw) / 2 + 28
        y0, y1 = TITLE_Y, TITLE_Y + size + 34
        k = 1.0
        c['td'].rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(12, 12, 14, int(235 * k)), outline=self.A + (int(255 * k),), width=4)
        c['td'].text((W / 2, (y0 + y1) / 2 + 2), txt, font=font(FONT_B, size), fill=WHITE + (int(255 * k),), anchor='mm')

    def draw_caption(self, c, t):
        for t0, t1, card in self.cards:
            if t0 <= t < t1:
                size = 88
                while True:
                    tw = sum(font(FONT_B, size).getlength(w.rstrip('.,').upper()) for w, _ in card) + 0.28 * size * (len(card) - 1)
                    if tw < W - 80: break
                    size -= 4
                k = ease_out((t - t0) / 0.12); sc = 1 + 0.25 * (1 - k)
                fs = max(10, int(size * sc)); f = font(FONT_B, fs)
                tw = sum(f.getlength(w.rstrip('.,').upper()) for w, _ in card) + 0.28 * fs * (len(card) - 1)
                x = (W - tw) / 2
                for w, acc in card:
                    w = w.rstrip('.,').upper()
                    col = (self.A if acc else WHITE) + (255,)
                    # dark outline for legibility
                    c['td'].text((x, CAP_Y), w, font=f, fill=col, anchor='lm', stroke_width=5, stroke_fill=(0, 0, 0, 200))
                    x += f.getlength(w) + 0.28 * fs
                return

    def render(self, outdir, vo_wav, preview=None):
        os.makedirs(outdir, exist_ok=True)
        if preview:
            ims = [Image.fromarray(self.v.render_frame(int(pt * FPS))).resize((240, 427)) for pt in preview]
            cols = 6; rows = math.ceil(len(ims) / cols)
            sheet = Image.new('RGB', (240 * cols, 427 * rows))
            for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 240, (i // cols) * 427))
            p = os.path.join(outdir, self.spec['name'] + '_preview.jpg'); sheet.save(p, quality=85); return p
        bed = self.v.render(outdir + '/bed')  # video + synth bed
        final = os.path.join(outdir, self.spec['name'] + '.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', bed, '-i', vo_wav, '-filter_complex',
            "[0:a]aresample=48000,volume=0.45[m];[1:a]aresample=48000,apad,asplit[v1][v2];[m][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[d];[d][v2]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
            '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final], check=True)
        return final

# ---------------- shared widgets
def big_counter(c, value_txt, unit, A, y=330, size=124, col=None, alpha=255, sub_col=(200, 200, 200)):
    col = col or A
    c['td'].text((W / 2, y), value_txt, font=font(FONT_B, size), fill=col + (alpha,), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 180))
    if unit:
        c['td'].text((W / 2, y + size * 0.7), unit, font=font(FONT_XB, 34), fill=sub_col + (alpha,), anchor='mm')

def roll(t, t0, a, b, d=0.8):
    return a + (b - a) * ease_out((t - t0) / d)

def fmt(n): return f'{int(round(n)):,}'
