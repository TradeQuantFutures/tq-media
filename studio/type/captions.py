r"""TradeQuant kinetic captions: word-by-word ASS subtitles for to-camera clips (Format B).

Look: ALL-CAPS TQ Grotesk Heavy, 2-4 words per "page", centred above the Reels UI.
Each word arrives with a 140 ms "focus pull" (blur 6 -> 0, alpha 40% -> 100%) in Butter,
then settles to Ivory when the next word lands. Upcoming words are laid out but invisible,
so the line never shifts. Figures ($2,000, 20-point, 4 MNQ) switch to TQ Mono SemiBold;
*word* switches to the TQ Serif Italic twist. Legibility comes from a soft ink glow layer
(blurred outline), never a box.

Timing input
  - Whisper/WhisperX style JSON: [{"word": "...", "start": s, "end": s}, ...]   (preferred)
  - or estimate_timings(text, start, wps) for drafts/demos.

CLI
  python3 captions.py --text "Your account size is a label. Your drawdown is the account." \
      --start 0.4 --out caps.ass
  python3 captions.py --words words.json --out caps.ass
  then burn: ffmpeg -i clip.mp4 -vf "subtitles=caps.ass:fontsdir=fonts" ...
"""
import argparse, json, re, os

PLAY_W, PLAY_H = 1080, 1920
POS_Y = 1300          # caption centre: above caption/UI zone, below a face in a medium close-up
SIZE = 74
MAX_CHARS = 16        # per line
MAX_WORDS = 4         # per page


def ass_color(rgb, alpha=0):
    r, g, b = rgb
    return '&H%02X%02X%02X%02X' % (alpha, b, g, r)

IVORY = ass_color((250, 246, 238)); BUTTER = ass_color((243, 227, 163)); INK = ass_color((20, 15, 12))


def ts(t):
    t = max(0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return '%d:%02d:%05.2f' % (h, m, s)


def estimate_timings(text, start=0.3, wps=2.7, pause=0.22):
    """Rough draft timings (2.7 words/s, pauses after punctuation). Replace with real ones."""
    out, t = [], start
    for w in text.split():
        d = max(0.18, (len(w.strip('*.,!?')) / 6.0) / wps * 1.8)
        d = min(d, 0.6)
        out.append({'word': w, 'start': round(t, 3), 'end': round(t + d, 3)})
        t += d + (pause if re.search(r'[.,!?:]$', w) else 0.02)
    return out


def paginate(words):
    pages, cur, chars = [], [], 0
    for w in words:
        n = len(w['word'])
        if cur and (len(cur) >= MAX_WORDS or chars + n > MAX_CHARS * 2):
            pages.append(cur); cur, chars = [], 0
        cur.append(w); chars += n + 1
        if re.search(r'[.!?]$', w['word']) :
            pages.append(cur); cur, chars = [], 0
    if cur:
        pages.append(cur)
    return pages


def lines_of(page):
    """Split a page into 1-2 lines balanced by characters."""
    txt = [w['word'] for w in page]
    total = sum(len(t) for t in txt) + len(txt) - 1
    if total <= MAX_CHARS or len(txt) == 1:
        return [list(range(len(txt)))]
    best, bi = 1e9, 1
    for i in range(1, len(txt)):
        a = sum(len(t) for t in txt[:i]) + i - 1
        b = total - a - 1
        if max(a, b) < best:
            best, bi = max(a, b), i
    return [list(range(bi)), list(range(bi, len(txt)))]


def word_markup(w):
    """Return (font_override, display_text) for one word."""
    raw = w
    m = re.match(r'^\*(.+)\*([.,!?]?)$', raw)
    if m:
        return r'\fnTQ Serif Italic\fs%d' % int(SIZE * 1.12), m.group(1).lower() + m.group(2)
    if re.search(r'\d', raw):
        return r'\fnTQ Mono SemiBold\fs%d' % int(SIZE * 0.98), raw.upper()
    return '', raw.upper()


def build_ass(words, out, pos_y=POS_Y, tail=0.35):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {PLAY_W}
PlayResY: {PLAY_H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,TQ Grotesk Heavy,{SIZE},{IVORY},{IVORY},{INK},&HFF000000,0,0,0,0,100,100,1.5,0,1,0,0,5,90,90,0,1
Style: Glow,TQ Grotesk Heavy,{SIZE},&HFF000000,&HFF000000,{ass_color((20,15,12),0x70)},&HFF000000,0,0,0,0,100,100,1.5,0,1,9,0,5,90,90,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    pages = paginate(words)
    for pi, page in enumerate(pages):
        page_end = page[-1]['end'] + tail
        if pi + 1 < len(pages):
            page_end = min(page_end, pages[pi + 1][0]['start'])
        lines = lines_of(page)
        for i, w in enumerate(page):
            s = w['start']
            e = page[i + 1]['start'] if i + 1 < len(page) else page_end
            if e <= s:
                continue
            txt_main, txt_glow = [], []
            for li, idxs in enumerate(lines):
                pm, pg = [], []
                for j in idxs:
                    fo, disp = word_markup(page[j]['word'])
                    if j < i:
                        pm.append('{\\r%s\\1c%s}%s' % (fo, IVORY, disp))
                        pg.append('{\\rGlow%s}%s' % (fo, disp))
                    elif j == i:
                        pm.append('{\\r%s\\1c%s\\alpha&H99&\\blur6\\t(0,140,\\alpha&H00&\\blur0)}%s' % (fo, BUTTER, disp))
                        pg.append('{\\rGlow%s\\3a&HFF&\\t(0,160,\\3a&H70&)}%s' % (fo, disp))
                    else:
                        pm.append('{\\r%s\\alpha&HFF&}%s' % (fo, disp))
                        pg.append('{\\rGlow%s\\3a&HFF&}%s' % (fo, disp))
                txt_main.append(' '.join(pm)); txt_glow.append(' '.join(pg))
            pos = '{\\an5\\pos(%d,%d)}' % (PLAY_W // 2, pos_y)
            ev.append('Dialogue: 0,%s,%s,Glow,,0,0,0,,%s%s' % (ts(s), ts(e), pos, '\\N'.join(txt_glow)))
            ev.append('Dialogue: 1,%s,%s,Cap,,0,0,0,,%s%s' % (ts(s), ts(e), pos, '\\N'.join(txt_main)))
    with open(out, 'w', encoding='utf-8') as f:
        f.write(head + '\n'.join(ev) + '\n')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--text'); ap.add_argument('--words'); ap.add_argument('--start', type=float, default=0.3)
    ap.add_argument('--wps', type=float, default=2.7); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    words = json.load(open(a.words)) if a.words else estimate_timings(a.text, a.start, a.wps)
    print(build_ass(words, a.out))


if __name__ == '__main__':
    main()
