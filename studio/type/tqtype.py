"""TradeQuant type & motion system: core library.

Everything the overlay generators share: palette, fonts, type scale, safe zones,
tracked rich-text layout, gradient scrims, easing, the cinematic placeholder
background and the ffmpeg compositor.

Markup used in every headline string
  *word*   -> the "twist": TQ Serif Italic, lowercase, one per headline (max two)
  [word]   -> accent colour (butter on dark, espresso on light)
  |        -> forced line break
  The LAST full stop of a headline is the "hard stop": Signal Cherry.

Canvas is 1080x1920 (9:16). All sizes are pixels at that width.
"""
import math, os, re, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, 'fonts')
W, H, FPS = 1080, 1920, 30

# ---------------------------------------------------------------- palette
PAL = {
    'ivory':      (250, 246, 238),  # #FAF6EE  main type colour on photos
    'champagne':  (233, 216, 180),  # #E9D8B4  kickers, secondary
    'butter':     (243, 227, 163),  # #F3E3A3  accent word / active caption word
    'powder':     (191, 211, 230),  # #BFD3E6  data accent (cool)
    'gold':       (184, 151, 90),   # #B8975A  hairlines only
    'gold_lt':    (214, 183, 122),  # #D6B77A  hairlines on dark footage
    'cherry':     (184, 35, 47),    # #B8232F  hard stop on LIGHT grounds
    'signal':     (224, 67, 79),    # #E0434F  hard stop / marks on DARK grounds
    'espresso':   (59, 42, 32),     # #3B2A20  type on light grounds
    'ink':        (20, 15, 12),     # #140F0C  scrim colour (warm black, never pure)
    'burgundy':   (110, 31, 46),    # #6E1F2E
    'emerald':    (47, 107, 79),    # #2F6B4F
}

def hexc(rgb):
    return '#%02X%02X%02X' % rgb

# ---------------------------------------------------------------- fonts
FONTS = {
    'grotesk_black': 'TQGrotesk-Black.ttf',
    'grotesk_heavy': 'TQGrotesk-Heavy.ttf',
    'grotesk_semi':  'TQGrotesk-Semi.ttf',
    'grotesk_text':  'TQGrotesk-Text.ttf',
    'serif_display': 'TQSerif-Display.ttf',
    'serif_italic':  'TQSerif-Italic.ttf',
    'serif_light':   'TQSerif-Light.ttf',
    'mono':          'TQMono-Medium.ttf',
    'mono_semi':     'TQMono-SemiBold.ttf',
    'mono_reg':      'TQMono-Regular.ttf',
}
_fcache = {}
def font(key, size):
    k = (key, int(round(size)))
    if k not in _fcache:
        _fcache[k] = ImageFont.truetype(os.path.join(FONT_DIR, FONTS[key]), k[1])
    return _fcache[k]

# ---------------------------------------------------------------- scale (ratio 1.25, base 24)
SCALE = {
    'micro': 24,    # disclaimers, source lines (mono)
    'label': 30,    # kickers, data labels (mono, tracked)
    'body': 38,     # sublines in grotesk
    'sub': 46,      # serif italic sublines
    'h4': 58,
    'h3': 72,       # captions on to-camera clips
    'h2': 92,       # lower-third headline
    'h1': 114,      # editorial headline
    'display': 144, # centred statement
    'num': 180,
    'num_xl': 224,  # number reveal
}
# tracking in em (fraction of font size)
TRACK = {'display_caps': 0.005, 'headline_caps': 0.012, 'caption_caps': 0.02,
         'kicker': 0.16, 'mono': 0.04, 'mono_label': 0.12, 'serif': 0.0}
LEADING_CAPS = 0.95     # line height for all-caps headlines (no descenders)
WORD_SPACE = 0.06       # extra word space (em) for caps headlines
TWIST_SIZE = 1.10       # serif italic twist word size vs headline size
SAFE = dict(left=96, right=984, top=250, bottom=1480)  # keep text out of Reels UI


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))
def ease_out_expo(x):
    x = clamp(x); return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)
def ease_out_cubic(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out_cubic(x):
    x = clamp(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def ease_in_out_quint(x):
    x = clamp(x); return 16 * x ** 5 if x < 0.5 else 1 - (-2 * x + 2) ** 5 / 2
def prog(t, start, dur):
    return clamp((t - start) / dur) if dur > 0 else float(t >= start)


# ---------------------------------------------------------------- tracked text
def text_width(txt, f, tracking_px):
    if not txt:
        return 0.0
    return f.getlength(txt) + tracking_px * (len(txt) - 1)

def draw_tracked(draw, xy, txt, f, fill, tracking_px, anchor='ls'):
    """Draw text on a baseline with letter-spacing; keeps kerning via prefix lengths."""
    x0, y0 = xy
    if abs(tracking_px) < 0.01:
        draw.text((x0, y0), txt, font=f, fill=fill, anchor=anchor); return
    for i, ch in enumerate(txt):
        x = x0 + f.getlength(txt[:i]) + tracking_px * i
        draw.text((x, y0), ch, font=f, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- headline markup -> runs
def parse_headline(s):
    """Return list of lines; each line a list of words; each word a list of (text, style)."""
    last_stop = s.rfind('.')
    out_lines = []
    pos = 0
    for raw_line in s.split('|'):
        words = []
        for raw_word in raw_line.strip().split():
            runs = []
            for m in re.finditer(r'\*([^*]+)\*|\[([^\]]+)\]|([^*\[\]]+)', raw_word):
                if m.group(1):
                    runs.append([m.group(1), 'twist'])
                elif m.group(2):
                    runs.append([m.group(2), 'accent'])
                else:
                    runs.append([m.group(3), 'base'])
            words.append(runs)
        out_lines.append(words)
    # mark the hard stop: the last '.' of the headline, if it ends a run
    if last_stop >= 0:
        flat = [(runs, j) for words in out_lines for runs in words for j in range(len(runs))]
        for runs, j in reversed(flat):
            txt, sty = runs[j]
            if '.' in txt:
                if txt.endswith('.') and sty != 'twist':
                    runs[j:j + 1] = ([[txt[:-1], sty]] if txt[:-1] else []) + [['.', 'stop']]
                break
    return out_lines


class Style:
    """Visual style for a headline block."""
    def __init__(self, size, base_font='grotesk_heavy', tracking=TRACK['headline_caps'],
                 color=PAL['ivory'], accent=PAL['butter'], twist_color=None, stop=PAL['signal'],
                 shadow=0.34, caps=True, leading=LEADING_CAPS):
        self.size, self.base_font, self.tracking = size, base_font, tracking
        self.color, self.accent, self.stop = color, accent, stop
        self.twist_color = twist_color or color
        self.shadow, self.caps, self.leading = shadow, caps, leading

    def run_font(self, style):
        if style == 'twist':
            return font('serif_italic', self.size * TWIST_SIZE), 0.0
        return font(self.base_font, self.size), self.tracking * self.size

    def run_color(self, style):
        return {'base': self.color, 'accent': self.accent, 'twist': self.twist_color,
                'stop': self.stop}[style]

    def run_text(self, txt, style):
        if style == 'twist':
            return txt.lower()
        return txt.upper() if self.caps else txt


def word_width(runs, st):
    w = 0.0
    for i, (txt, sty) in enumerate(runs):
        f, tr = st.run_font(sty)
        t = st.run_text(txt, sty)
        w += text_width(t, f, tr)
        if i < len(runs) - 1:
            w += tr  # tracking continues across run boundaries
        if sty == 'twist':
            w += st.size * 0.04  # italic overhang breathing room
    return w


def render_word(runs, st, pad=None):
    """Render one word to an RGBA sprite. Returns (img, baseline_offset_y, left_pad)."""
    pad = pad or int(st.size * 0.45)
    w = int(word_width(runs, st)) + 2 * pad
    h = int(st.size * 1.6) + 2 * pad
    base_y = pad + int(st.size * 1.05)
    txt_layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt_layer)
    x = pad
    for i, (txt, sty) in enumerate(runs):
        f, tr = st.run_font(sty)
        t = st.run_text(txt, sty)
        draw_tracked(d, (x, base_y), t, f, st.run_color(sty) + (255,), tr)
        x += text_width(t, f, tr) + (tr if i < len(runs) - 1 else 0)
        if sty == 'twist':
            x += st.size * 0.04
    if st.shadow > 0:
        a = txt_layer.split()[3]
        sh = Image.new('RGBA', (w, h), PAL['ink'] + (0,))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(st.size * 0.16)).point(lambda v: int(v * st.shadow)))
        out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        out.alpha_composite(sh, (0, int(st.size * 0.03)))
        out.alpha_composite(txt_layer)
        txt_layer = out
    return txt_layer, base_y, pad


def wrap_headline(lines, st, max_w):
    """Auto-wrap parsed lines to max_w (explicit | breaks are kept)."""
    space = font(st.base_font, st.size).getlength(' ') + (st.tracking + WORD_SPACE) * st.size
    out = []
    for words in lines:
        cur, cw = [], 0.0
        for wd in words:
            ww = word_width(wd, st)
            if cur and cw + space + ww > max_w:
                out.append(cur); cur, cw = [], 0.0
            cw = ww if not cur else cw + space + ww
            cur.append(wd)
        if cur:
            out.append(cur)
    return out


class Block:
    """A laid-out headline: words with absolute baseline positions, ready to animate."""
    def __init__(self, text, st, x, y, max_w=None, align='left', valign='top'):
        self.st = st
        lines = parse_headline(text)
        if max_w:
            lines = wrap_headline(lines, st, max_w)
        space = font(st.base_font, st.size).getlength(' ') + (st.tracking + WORD_SPACE) * st.size
        lh = st.size * st.leading
        cap = st.size * 0.73  # Inter Tight cap height
        n = len(lines)
        total_h = cap + (n - 1) * lh
        if valign == 'top':
            first_base = y + cap
        elif valign == 'bottom':
            first_base = y - (n - 1) * lh
        else:  # middle
            first_base = y - total_h / 2 + cap
        self.words, self.lines_box = [], []
        k = 0
        for li, words in enumerate(lines):
            widths = [word_width(wd, st) for wd in words]
            lw = sum(widths) + space * (len(words) - 1)
            lx = x if align == 'left' else (x - lw / 2 if align == 'center' else x - lw)
            base = first_base + li * lh
            self.lines_box.append((lx, base - cap, lx + lw, base))
            cx = lx
            for wd, ww in zip(words, widths):
                img, by, pad = render_word(wd, st)
                self.words.append(dict(img=img, x=cx - pad, y=base - by, line=li, i=k,
                                       base=base, cap_top=base - cap))
                cx += ww + space; k += 1
        self.top = first_base - cap
        self.bottom = first_base + (n - 1) * lh
        self.left = min(b[0] for b in self.lines_box)
        self.right = max(b[2] for b in self.lines_box)

    def draw(self, canvas, t, t_in=0.0, stagger=0.075, dur=0.62, rise=0.55, t_out=None, out_dur=0.35,
             mode='mask'):
        """Animate: each word rises out of a mask under its line (editorial reveal)."""
        st = self.st
        for w in self.words:
            p = ease_out_expo(prog(t, t_in + w['i'] * stagger, dur))
            if p <= 0:
                continue
            a = p
            if t_out is not None:
                q = ease_in_out_cubic(prog(t, t_out, out_dur))
                a *= 1 - q
            if a <= 0.003:
                continue
            dy = (1 - p) * rise * st.size
            img = w['img']
            if a < 0.999:
                img = img.copy(); img.putalpha(img.split()[3].point(lambda v, a=a: int(v * a)))
            x, y = int(round(w['x'])), int(round(w['y'] + dy))
            if mode == 'mask':
                clip_bottom = w['base'] + st.size * 0.30  # descender room for serif twist
                hh = int(clip_bottom - y)
                if hh <= 0:
                    continue
                img = img.crop((0, 0, img.width, min(img.height, hh)))
            canvas.alpha_composite(img, (x, y)) if 0 <= x and 0 <= y else paste_clipped(canvas, img, x, y)


def paste_clipped(canvas, img, x, y):
    sx, sy = max(0, -x), max(0, -y)
    if sx >= img.width or sy >= img.height:
        return
    canvas.alpha_composite(img.crop((sx, sy, img.width, img.height)), (max(0, x), max(0, y)))


# ---------------------------------------------------------------- small elements
def kicker_sprite(text, color=PAL['champagne'], size=SCALE['label'], key='mono', track=TRACK['mono_label'],
                  rule=56, rule_color=PAL['gold_lt'], dot=None):
    """Kicker: gold hairline + tracked mono caps. Returns (img, rule_px, pad)."""
    f = font(key, size)
    tr = track * size
    t = text.upper()
    tw = text_width(t, f, tr)
    gap = 20 if rule else 0
    pad = 24
    w = int(rule + gap + tw) + 2 * pad
    h = int(size * 1.8) + 2 * pad
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = pad + int(size * 1.15)
    mid = base - size * 0.36
    if rule:
        d.rectangle((pad, mid - 1, pad + rule, mid + 1), fill=rule_color + (255,))
    draw_tracked(d, (pad + rule + gap, base), t, f, color + (255,), tr)
    return img, pad


def hairline(canvas, x0, y, length, color=PAL['gold_lt'], thick=2, alpha=1.0):
    if length <= 0.5:
        return
    d = ImageDraw.Draw(canvas)
    d.rectangle((x0, y, x0 + length, y + thick - 1), fill=color + (int(255 * alpha),))


def with_alpha(img, a):
    if a >= 0.999:
        return img
    img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * a))); return img


def text_sprite(text, key, size, color, track=0.0, shadow=0.3, anchor_pad=None):
    f = font(key, size)
    tr = track * size
    pad = anchor_pad or int(size * 0.5)
    w = int(text_width(text, f, tr)) + 2 * pad
    h = int(size * 1.7) + 2 * pad
    base = pad + int(size * 1.08)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw_tracked(ImageDraw.Draw(lay), (pad, base), text, f, color + (255,), tr)
    if shadow:
        a = lay.split()[3]
        sh = Image.new('RGBA', (w, h), PAL['ink'] + (0,))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(size * 0.18)).point(lambda v: int(v * shadow)))
        out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.alpha_composite(sh, (0, 2)); out.alpha_composite(lay)
        lay = out
    return lay, pad, base, text_width(text, f, tr)


def figure_sprite(txt, key, size, color, shadow=0.38, punct=0.42):
    """Tabular figures with tightened punctuation: digits keep their fixed advance (no jitter
    while counting) but , and . get `punct` em, closing the monospace gaps."""
    f = font(key, size)
    adv = [size * punct if ch in ',.' else f.getlength(ch) for ch in txt]
    pad = int(size * 0.5)
    w = int(sum(adv)) + 2 * pad
    h = int(size * 1.7) + 2 * pad
    base = pad + int(size * 1.08)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x = pad
    for ch, a in zip(txt, adv):
        if ch in ',.':
            d.text((x + a / 2, base), ch, font=f, fill=color + (255,), anchor='ms')
        else:
            d.text((x, base), ch, font=f, fill=color + (255,), anchor='ls')
        x += a
    if shadow:
        al = lay.split()[3]
        sh = Image.new('RGBA', (w, h), PAL['ink'] + (0,))
        sh.putalpha(al.filter(ImageFilter.GaussianBlur(size * 0.18)).point(lambda v: int(v * shadow)))
        out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.alpha_composite(sh, (0, 2)); out.alpha_composite(lay)
        lay = out
    return lay, pad, base, sum(adv)


# ---------------------------------------------------------------- scrims (never boxes)
def _smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def scrim(kind, strength=0.72, color=PAL['ink'], **kw):
    """Full-frame RGBA gradient scrim. kinds: top, bottom, left, center, full."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if kind == 'top':
        end = kw.get('end', 1150)
        a = 1 - _smooth(yy / end)
        a = a * (0.78 + 0.22 * (1 - xx / W))     # slightly heavier on the text side
    elif kind == 'bottom':
        start = kw.get('start', 820)
        a = _smooth((yy - start) / (H - start))
        a = a ** 0.85
    elif kind == 'left':
        a = 1 - _smooth(xx / kw.get('end', 900))
    elif kind == 'center':
        cy = kw.get('cy', 900); ry = kw.get('ry', 620); rx = kw.get('rx', 760)
        r = np.sqrt(((xx - W / 2) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        a = 1 - _smooth(r)
        a = 0.35 * kw.get('floor', 1) + 0.65 * a if kw.get('floor') else a
    elif kind == 'full':
        a = np.full((H, W), 1.0, np.float32)
    else:
        raise ValueError(kind)
    # dither to avoid 8-bit banding in video
    a = a * strength + np.random.default_rng(3).normal(0, 0.004, a.shape)
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = color
    rgba[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


# ---------------------------------------------------------------- placeholder background
def make_placeholder_plate(path, seed=11, mood='dusk'):
    """A soft cinematic still: warm room, window-light shaft, lamp bokeh. Upscaled & graded by ffmpeg."""
    rng = np.random.default_rng(seed)
    w, h = 720, 1280
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    moods = {
        'dusk':    ((26, 19, 15), (92, 62, 42), (236, 196, 140)),
        'morning': ((58, 48, 40), (168, 140, 112), (250, 232, 200)),
        'library': ((18, 22, 17), (60, 66, 44), (226, 196, 128)),
        'blue':    ((14, 18, 26), (46, 60, 82), (214, 186, 140)),
    }
    dark, mid, light = [np.array(c, np.float32) for c in moods[mood]]
    # base vertical falloff
    g = _smooth(1 - yy / h * 0.9)[..., None]
    img = dark + (mid - dark) * g * 0.55
    # window light shaft (diagonal soft band)
    d = (xx * 0.62 + yy * 0.78 - 520) / 150.0
    shaft = np.exp(-d ** 2)[..., None] * _smooth(1 - yy / h)[..., None]
    img = img + (light - img) * shaft * 0.42
    # second fainter shaft
    d2 = (xx * 0.62 + yy * 0.78 - 820) / 70.0
    img = img + (light - img) * (np.exp(-d2 ** 2) * _smooth(1 - yy / (h * 1.1)))[..., None] * 0.18
    # lamp bokeh orbs bottom-right
    for _ in range(9):
        cx, cy = rng.uniform(380, 700), rng.uniform(760, 1180)
        r = rng.uniform(26, 70)
        orb = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))[..., None]
        img = img + (light * 0.95 - img) * orb * rng.uniform(0.18, 0.42)
    img = np.clip(img, 0, 255).astype(np.uint8)
    Image.fromarray(img).filter(ImageFilter.GaussianBlur(6)).save(path)
    return path


def placeholder_input(dur, mood='dusk', seed=11, workdir='/tmp'):
    """ffmpeg input args + filter producing a slow drifting graded plate with film grain."""
    plate = os.path.join(workdir, 'plate_%s_%d.png' % (mood, seed))
    if not os.path.exists(plate):
        make_placeholder_plate(plate, seed, mood)
    args = ['-loop', '1', '-framerate', str(FPS), '-t', '%.3f' % dur, '-i', plate]
    # slow push-in + lateral drift ("slow dolly"), subtle breathing exposure
    flt = ("scale=1296:2304:flags=lanczos,"
           "crop=1080:1920:'(iw-ow)/2+40*sin(t/%.2f)':'(ih-oh)/2-60*t/%.2f',"
           "eq=brightness='0.012*sin(t*1.3)':eval=frame,setsar=1" % (dur * 0.9, dur))
    return args, flt


# ---------------------------------------------------------------- compositor
class Overlay:
    """Wrap a frame function f(t)->RGBA Image (or None) for piping into ffmpeg."""
    def __init__(self, fn, dur):
        self.fn, self.dur = fn, dur


def _window_assets(win, radius, workdir):
    """Rounded-corner mask + soft drop shadow PNGs for the Window treatment."""
    x, y, w, h = win
    key = os.path.join(workdir, 'win_%d_%d_%d_%d_%d' % (x, y, w, h, radius))
    if not os.path.exists(key + '_mask.png'):
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
        m.save(key + '_mask.png')
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        a = Image.new('L', (W, H), 0)
        ImageDraw.Draw(a).rounded_rectangle((x, y + 24, x + w, y + h + 24), radius, fill=150)
        a = a.filter(ImageFilter.GaussianBlur(38))
        sh = Image.new('RGBA', (W, H), PAL['ink'] + (0,)); sh.putalpha(a)
        # thin champagne keyline drawn by the shadow layer, 1px, very low alpha
        d = ImageDraw.Draw(sh)
        d.rounded_rectangle((x - 1, y - 1, x + w, y + h), radius + 1, outline=PAL['champagne'] + (70,), width=2)
        sh.save(key + '_shadow.png')
    return key + '_mask.png', key + '_shadow.png'


# Defocused plates are tone-mapped so white UI becomes warm espresso-grey (ivory type stays >7:1)
PLATE_GRADE = 'colorlevels=romax=0.40:gomax=0.34:bomax=0.30'

WINDOW_TOP = dict(win=(90, 250, 900, 900), src_y=180)      # headline goes BELOW (lower-third layout)
WINDOW_LOW = dict(win=(90, 860, 900, 820), src_y=120)      # headline goes ABOVE (editorial layout)


def render(out, overlay, bg=None, dur=None, mood='dusk', seed=11, grain=7, bg_filter=None,
           bg_start=0.0, ass=None, workdir='/tmp/tqtype', crf=20, treatment=None, window=None,
           focus_at=0.25, focus_dur=0.9, focus_sigma=22, radius=28):
    """Composite an animated RGBA overlay over a background video (or the placeholder).

    bg: path to a video, or None for the cinematic placeholder.
    treatment (for product screen recordings; never put type straight on top of UI text):
      None     -> full-bleed (photos / cinematic footage / AI shots)
      'focus'  -> 'focus pull': footage starts sharp, racks to a soft, darkened plate as type lands
      'window' -> footage framed sharp in a rounded window over a defocused copy of itself;
                  window=dict(win=(x,y,w,h), src_y=crop offset in the 900-wide scaled clip)
    ass: optional ASS subtitle file burned on top (kinetic captions).
    """
    os.makedirs(workdir, exist_ok=True)
    dur = dur or overlay.dur
    n = int(round(dur * FPS))
    extra_in = []
    if bg:
        bg_args = ['-ss', '%.3f' % bg_start, '-t', '%.3f' % dur, '-i', bg]
        bflt = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=%d"
                % FPS) + ((',' + bg_filter) if bg_filter else '') + ',tpad=stop_mode=clone:stop_duration=30'
    else:
        bg_args, bflt = placeholder_input(dur, mood, seed, workdir)
        if bg_filter:
            bflt += ',' + bg_filter
    if treatment == 'window':
        wcfg = window or WINDOW_LOW
        x, y, w, h = wcfg['win']
        mask, shadow = _window_assets(wcfg['win'], radius, workdir)
        extra_in = ['-loop', '1', '-i', mask, '-loop', '1', '-i', shadow]
        fc = ('[0:v]%s,split[a][b];'
              '[a]gblur=sigma=34,eq=saturation=0.55,@GRADE@,format=rgba[soft];'
              '[b]scale=%d:-2,crop=%d:%d:0:%d,format=rgba[sharp];'
              '[2:v]format=gray,scale=%d:%d[m];[sharp][m]alphamerge[win];'
              '[soft][3:v]overlay=0:0:shortest=1[sh];[sh][win]overlay=%d:%d:shortest=1[bg];'
              % (bflt, w, w, h, wcfg.get('src_y', 0), w, h, x, y))
    elif treatment == 'focus':
        fc = ('[0:v]%s,split[a][b];'
              '[b]gblur=sigma=%d,eq=saturation=0.6,@GRADE@,format=rgba,'
              'fade=in:st=%.2f:d=%.2f:alpha=1[bl];[a]format=rgba[sa];[sa][bl]overlay=0:0[bg];'
              % (bflt, focus_sigma, focus_at, focus_dur))
    else:
        fc = '[0:v]%s,format=rgba[bg];' % bflt
    fc = fc.replace('@GRADE@', PLATE_GRADE)
    fc += '[bg][1:v]overlay=0:0:format=auto[o]'
    last = 'o'
    if ass:
        fc += ';[%s]subtitles=filename=%s:fontsdir=%s[s]' % (last, ass.replace(':', r'\:'), FONT_DIR)
        last = 's'
    if grain:
        fc += ';[%s]noise=alls=%d:allf=t+u[g]' % (last, grain); last = 'g'
    fc += ';[%s]format=yuv420p[v]' % last
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y'] + bg_args + [
        '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-'] + extra_in + [
        '-filter_complex', fc, '-map', '[v]', '-frames:v', str(n),
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    blank = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    try:
        for i in range(n):
            t = i / FPS
            fr = overlay.fn(t)
            p.stdin.write((fr if fr is not None else blank).tobytes())
    except BrokenPipeError:
        pass
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError('ffmpeg failed for ' + out)
    return out


def still(out_png, overlay, t, bg_png=None):
    """Render a single frame to PNG (for QA or static ads)."""
    fr = overlay.fn(t)
    base = Image.open(bg_png).convert('RGBA').resize((W, H)) if bg_png else Image.new('RGBA', (W, H), PAL['ink'] + (255,))
    if fr is not None:
        base.alpha_composite(fr)
    base.convert('RGB').save(out_png)
    return out_png


def contact_sheet(video, out, times, h=640):
    ins, flt = [], []
    for i, t in enumerate(times):
        ins += ['-ss', '%.2f' % t, '-i', video]
        flt.append('[%d:v]scale=-2:%d,trim=end_frame=1[v%d]' % (i, h, i))
    if len(times) > 1:
        flt.append(''.join('[v%d]' % i for i in range(len(times))) + 'hstack=inputs=%d' % len(times))
    else:
        flt[-1] = flt[-1].rsplit('[', 1)[0]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(flt),
                    '-frames:v', '1', out], check=True)
    return out
