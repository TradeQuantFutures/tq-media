r"""TradeQuant overlay generators (headline lockups, number reveal, end card).

Each generator returns a tqtype.Overlay: a function t -> RGBA frame. Composite it with
tqtype.render(out_mp4, overlay, bg=<footage or None>). Captions live in captions.py.

CLI examples
  python3 overlays.py headline --layout editorial --kicker "Alexa Explains · No. 01" \
      --text "YOUR $50K|ACCOUNT IS|NOT WHAT YOU|*think* IT IS." --bg clip.mp4 --out out.mp4
  python3 overlays.py number --label "A typical \$50K evaluation" --start 50000 --end 2000 --out n.mp4
  python3 overlays.py endcard --keyword PLAN --promise "for the free Evaluation Planner" --out e.mp4
"""
import argparse
from PIL import Image, ImageDraw
from tqtype import (W, H, PAL, SCALE, TRACK, SAFE, Style, Block, Overlay, font, scrim,
                    kicker_sprite, text_sprite, hairline, with_alpha, prog, ease_out_expo,
                    ease_out_cubic, ease_in_out_cubic, ease_in_out_quint, parse_headline, figure_sprite,
                    word_width, render, text_width)

LAYOUTS = ('editorial', 'lower', 'statement')


def _fit_size(text, sizes, max_w, base_font='grotesk_heavy'):
    """Largest size from `sizes` at which every explicit line fits max_w."""
    for s in sizes:
        st = Style(s, base_font=base_font)
        lines = parse_headline(text)
        space = font(base_font, s).getlength(' ') + 0.07 * s
        widest = max(sum(word_width(w, st) for w in ln) + space * (len(ln) - 1) for ln in lines)
        if widest <= max_w:
            return s
    return sizes[-1]


def headline_lockup(text, layout='editorial', kicker=None, sub=None, tag=None, dur=6.0,
                    t_in=0.35, t_out=None, size=None, scrim_strength=None, light_ground=False, tag_y=None):
    """Headline over full-bleed media.

    layout: 'editorial' (top-left), 'lower' (lower third), 'statement' (centred).
    kicker: small tracked mono line with a gold hairline (series name / product).
    sub: one sentence in serif italic under the headline.
    tag: tiny mono compliance tag, right-aligned, e.g. 'EXAMPLE DATA' (top-right unless tag_y given;
         with a top Window put it under the window: tag_y = window bottom + 44).
    light_ground: set True only if the photo is bright and you deliberately want espresso type
                  (no scrim); default is ivory type over a warm-ink gradient scrim.
    """
    assert layout in LAYOUTS
    L, R = SAFE['left'], SAFE['right']
    col = PAL['espresso'] if light_ground else PAL['ivory']
    sub_col = PAL['espresso'] if light_ground else PAL['champagne']
    stop = PAL['cherry'] if light_ground else PAL['signal']
    shadow = 0 if light_ground else 0.34

    if layout == 'editorial':
        size = size or _fit_size(text, [SCALE['h1'], 104, SCALE['h2'], 82, SCALE['h3']], R - L)
        sc = None if light_ground else scrim('top', scrim_strength or 0.74, end=1250)
        ky = SAFE['top'] + 40
        st = Style(size, color=col, stop=stop, shadow=shadow)
        blk = Block(text, st, L, ky + 86, align='left', valign='top')
        sub_y = blk.bottom + int(size * 0.72)
        anchor_x = L
    elif layout == 'lower':
        size = size or _fit_size(text, [SCALE['h2'], 82, SCALE['h3'], 64], R - L)
        sc = None if light_ground else scrim('bottom', scrim_strength or 0.86, start=760)
        bottom = SAFE['bottom'] - (int(SCALE['sub'] * 1.5) if sub else 0)
        st = Style(size, color=col, stop=stop, shadow=shadow)
        blk = Block(text, st, L, bottom, align='left', valign='bottom')
        ky = blk.top - 86
        sub_y = blk.bottom + int(SCALE['sub'] * 1.45)
        anchor_x = L
    else:
        size = size or _fit_size(text, [SCALE['display'], 128, SCALE['h1'], 104, SCALE['h2']], R - L)
        sc = None if light_ground else scrim('center', scrim_strength or 0.62, cy=880, rx=820, ry=700)
        st = Style(size, base_font='grotesk_black', tracking=TRACK['display_caps'], color=col,
                   stop=stop, shadow=shadow)
        blk = Block(text, st, W / 2, 880, align='center', valign='middle')
        ky = blk.top - 96
        sub_y = blk.bottom + int(size * 0.58)
        anchor_x = W / 2

    k_img = None
    if kicker:
        if layout == 'statement':
            k_img, kpad = kicker_sprite(kicker, rule=0,
                                        color=PAL['espresso'] if light_ground else PAL['champagne'])
        else:
            k_img, kpad = kicker_sprite(kicker, color=PAL['espresso'] if light_ground else PAL['champagne'],
                                        rule_color=PAL['gold'] if light_ground else PAL['gold_lt'])
    s_img = None
    if sub:
        s_img, spad, sbase, sw = text_sprite(sub, 'serif_italic', SCALE['sub'], sub_col,
                                             shadow=0 if light_ground else 0.4)
    t_img = None
    if tag:
        t_img, tpad, tbase, tw = text_sprite(tag.upper(), 'mono', SCALE['micro'], PAL['champagne'],
                                             track=TRACK['mono_label'], shadow=0.5)
    n_words = len(blk.words)
    head_done = t_in + 0.25 + n_words * 0.075 + 0.4

    def frame(t):
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        out_q = ease_in_out_cubic(prog(t, t_out, 0.4)) if t_out is not None else 0.0
        if sc is not None:
            a = ease_out_cubic(prog(t, t_in - 0.3, 0.7)) * (1 - out_q)
            c.alpha_composite(with_alpha(sc, a))
        # kicker: hairline draws, then text fades in
        if k_img is not None:
            pk = ease_out_expo(prog(t, t_in, 0.7)) * (1 - out_q)
            if pk > 0:
                kx = int(anchor_x - k_img.width / 2) if layout == 'statement' else int(anchor_x - kpad)
                img = k_img
                if layout != 'statement':
                    # reveal left -> right like a line being drawn
                    wv = max(1, int(img.width * pk))
                    img = img.crop((0, 0, wv, img.height))
                c.alpha_composite(with_alpha(img, pk), (kx, int(ky - kpad)))
        blk.draw(c, t, t_in=t_in + 0.22, t_out=t_out)
        if s_img is not None:
            ps = ease_out_cubic(prog(t, head_done, 0.6)) * (1 - out_q)
            if ps > 0:
                sx = int(anchor_x - spad) if layout != 'statement' else int(anchor_x - s_img.width / 2)
                c.alpha_composite(with_alpha(s_img, ps), (sx, int(sub_y - sbase + (1 - ps) * 14)))
        if t_img is not None:
            pt = ease_out_cubic(prog(t, t_in, 0.5)) * (1 - out_q)
            if pt > 0:
                c.alpha_composite(with_alpha(t_img, pt), (int(R - tw - tpad), int((tag_y or SAFE['top'] - 10) - tbase)))
        return c
    return Overlay(frame, dur)


def number_reveal(label, start, end, prefix='$', suffix='', decimals=0, dur=6.5, t_in=0.3,
                  count_at=1.5, count_dur=2.0, sub=None, note=None, bar=True):
    """A figure counts from start to end in tabular mono; a gold bar shrinks in proportion.

    Count uses ease-in-out-quint so the number lingers at both ends (readable start & end).
    The final figure lands in butter with a Signal Cherry hard-stop dot.
    """
    L, R = SAFE['left'], SAFE['right']
    sc = scrim('center', 0.66, cy=900, rx=900, ry=760)
    num_size = SCALE['num_xl']
    fnum = font('mono_semi', num_size)
    tr = -0.02 * num_size
    fmt = '{:,.%df}' % decimals
    def s(v):
        return prefix + fmt.format(v) + suffix
    k_img, kpad = kicker_sprite(label, rule=0)
    cy = 900
    base = cy + int(num_size * 0.36)
    # fit the widest figure inside the safe area, then glide the left edge so the number
    # stays optically centred from the first figure to the last (+ room for the hard-stop dot)
    while num_size > 120 and figure_sprite(s(max(abs(start), abs(end))), 'mono_semi', num_size,
                                           PAL['ivory'], shadow=0)[3] > (R - L) - 40:
        num_size -= 8
    start_w = figure_sprite(s(start), 'mono_semi', num_size, PAL['ivory'], shadow=0)[3]
    end_w = figure_sprite(s(end), 'mono_semi', num_size, PAL['ivory'], shadow=0)[3]
    left_start = W / 2 - start_w / 2
    left_end = W / 2 - (end_w + 40) / 2
    bar_y, bar_w = base + 70, R - L
    s_img = n_img = None
    if sub:
        s_img, spad, sbase, sw = text_sprite(sub, 'serif_italic', SCALE['sub'] + 6, PAL['ivory'], shadow=0.45)
    if note:
        n_img, npad, nbase, nw = text_sprite(note.upper(), 'mono', SCALE['micro'], PAL['champagne'],
                                             track=TRACK['mono_label'], shadow=0.5)
    # pre-render digit sprites lazily per string (small cache)
    cache = {}
    def num_sprite(txt, color):
        key = (txt, color)
        if key not in cache:
            img, pad, b, w = figure_sprite(txt, 'mono_semi', num_size, color)
            cache[key] = (img, pad, b, w)
            if len(cache) > 400:
                cache.pop(next(iter(cache)))
        return cache[key]

    def frame(t):
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        c.alpha_composite(with_alpha(sc, ease_out_cubic(prog(t, 0, 0.8))))
        pk = ease_out_cubic(prog(t, t_in, 0.6))
        if pk > 0:
            c.alpha_composite(with_alpha(k_img, pk), (int(W / 2 - k_img.width / 2), int(cy - num_size * 0.95 - kpad)))
        pn = ease_out_expo(prog(t, t_in + 0.25, 0.8))
        if pn <= 0:
            return c
        q = ease_in_out_quint(prog(t, count_at, count_dur))
        v = start + (end - start) * q
        v = round(v, decimals)
        done = q >= 1
        img, pad, b, w = num_sprite(s(v), PAL['butter'] if done else PAL['ivory'])
        x = int(left_start + (left_end - left_start) * q - pad)
        y = int(base - b + (1 - pn) * 40)
        c.alpha_composite(with_alpha(img, pn), (x, y))
        if done:  # hard-stop dot after the final figure
            pd = ease_out_expo(prog(t, count_at + count_dur, 0.4))
            d = ImageDraw.Draw(c)
            r = 13 * pd
            cx0 = x + pad + w + 26
            if r > 0.5:
                d.ellipse((cx0 - r, base - r - 4, cx0 + r, base + r - 4), fill=PAL['signal'] + (255,))
        if bar:
            frac = (v / start) if start else 0
            pb = ease_out_expo(prog(t, t_in + 0.5, 0.9))
            full = bar_w * pb
            hairline(c, L, bar_y, full, PAL['ivory'], thick=2, alpha=0.22 * pn)
            hairline(c, L, bar_y - 3, full * frac, PAL['signal'] if done else PAL['gold_lt'], thick=8, alpha=pn)
            # end labels under the bar
        if s_img is not None:
            ps = ease_out_cubic(prog(t, count_at + count_dur + 0.25, 0.7))
            if ps > 0:
                c.alpha_composite(with_alpha(s_img, ps), (int(W / 2 - s_img.width / 2), int(bar_y + 118 - sbase + (1 - ps) * 16)))
        if n_img is not None:
            pnn = ease_out_cubic(prog(t, count_at + count_dur + 0.7, 0.6))
            if pnn > 0:
                c.alpha_composite(with_alpha(n_img, pnn), (int(W / 2 - n_img.width / 2), int(bar_y + 200 - nbase)))
        return c
    return Overlay(frame, dur)


def end_card(keyword='PLAN', promise='for the free Evaluation Planner', url='tradequantfutures.com',
             disclaimer='Educational tool, not financial advice.', dur=4.5, t_in=0.2, price=None):
    """End card: wordmark, COMMENT + keyword (with hard stop), promise, URL, disclaimer."""
    sc = scrim('full', 0.62)
    sc2 = scrim('center', 0.25, cy=860, rx=700, ry=600)
    wm, wpad, wbase, ww = text_sprite('TradeQuant', 'serif_display', 64, PAL['ivory'], shadow=0.3)
    wf, wfpad, wfbase, wfw = text_sprite('FUTURES', 'grotesk_semi', 20, PAL['champagne'], track=0.42, shadow=0)
    k_img, kpad = kicker_sprite('Comment', rule=0, color=PAL['champagne'], key='mono', size=SCALE['label'])
    st = Style(250, base_font='grotesk_black', tracking=-0.01, color=PAL['ivory'], shadow=0.35)
    kw_size = 250
    while True:
        st = Style(kw_size, base_font='grotesk_black', tracking=-0.01, color=PAL['ivory'], shadow=0.35)
        if word_width(parse_headline(keyword.upper() + '.')[0][0], st) <= SAFE['right'] - SAFE['left']:
            break
        kw_size -= 10
    blk = Block(keyword.upper() + '.', st, W / 2, 860, align='center', valign='middle')
    p_img, ppad, pbase, pw = text_sprite(promise, 'serif_italic', SCALE['sub'] + 4, PAL['ivory'], shadow=0.4)
    pr_img = None
    if price:
        pr_img, prpad, prbase, prw = text_sprite(price.upper(), 'mono', SCALE['label'], PAL['butter'],
                                                 track=TRACK['mono_label'], shadow=0.4)
    u_img, upad, ubase, uw = text_sprite(url, 'mono', 40, PAL['ivory'], track=0.02, shadow=0.4)
    d_img, dpad, dbase, dw = text_sprite(disclaimer, 'grotesk_text', 24, PAL['champagne'], shadow=0)
    y_promise = blk.bottom + 96
    y_url = 1330

    def frame(t):
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        a0 = ease_out_cubic(prog(t, 0, 0.5))
        c.alpha_composite(with_alpha(sc, a0)); c.alpha_composite(with_alpha(sc2, a0))
        p1 = ease_out_cubic(prog(t, t_in, 0.6))
        if p1 > 0:
            c.alpha_composite(with_alpha(wm, p1), (int(W / 2 - wm.width / 2), int(380 - wbase)))
            c.alpha_composite(with_alpha(wf, p1), (int(W / 2 - wf.width / 2), int(424 - wfbase)))
        p2 = ease_out_cubic(prog(t, t_in + 0.25, 0.5))
        if p2 > 0:
            c.alpha_composite(with_alpha(k_img, p2), (int(W / 2 - k_img.width / 2), int(blk.top - 112 - kpad)))
        blk.draw(c, t, t_in=t_in + 0.35, stagger=0.0, dur=0.8, rise=0.4)
        p3 = ease_out_cubic(prog(t, t_in + 0.9, 0.6))
        if p3 > 0:
            c.alpha_composite(with_alpha(p_img, p3), (int(W / 2 - p_img.width / 2), int(y_promise - pbase + (1 - p3) * 12)))
            if pr_img is not None:
                c.alpha_composite(with_alpha(pr_img, p3), (int(W / 2 - pr_img.width / 2), int(y_promise + 78 - prbase)))
        p4 = ease_out_expo(prog(t, t_in + 1.2, 0.9))
        if p4 > 0:
            half = 160 * p4
            hairline(c, int(W / 2 - half), y_url - 74, 2 * half, PAL['gold_lt'], thick=2)
            c.alpha_composite(with_alpha(u_img, min(1, p4 * 1.4)), (int(W / 2 - u_img.width / 2), int(y_url - ubase)))
        p5 = ease_out_cubic(prog(t, t_in + 1.5, 0.6))
        if p5 > 0:
            c.alpha_composite(with_alpha(d_img, p5 * 0.9), (int(W / 2 - d_img.width / 2), int(1420 - dbase)))
        return c
    return Overlay(frame, dur)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    h = sp.add_parser('headline'); h.add_argument('--text', required=True)
    h.add_argument('--layout', default='editorial', choices=LAYOUTS)
    h.add_argument('--kicker'); h.add_argument('--sub'); h.add_argument('--tag')
    h.add_argument('--dur', type=float, default=6.0)
    n = sp.add_parser('number'); n.add_argument('--label', required=True)
    n.add_argument('--start', type=float, required=True); n.add_argument('--end', type=float, required=True)
    n.add_argument('--prefix', default='$'); n.add_argument('--sub'); n.add_argument('--note')
    n.add_argument('--dur', type=float, default=6.5)
    e = sp.add_parser('endcard'); e.add_argument('--keyword', default='PLAN')
    e.add_argument('--promise', default='for the free Evaluation Planner'); e.add_argument('--price')
    e.add_argument('--dur', type=float, default=4.5)
    for p in (h, n, e):
        p.add_argument('--bg'); p.add_argument('--bg-start', type=float, default=0.0)
        p.add_argument('--bg-filter'); p.add_argument('--mood', default='dusk')
        p.add_argument('--out', required=True)
    a = ap.parse_args()
    if a.cmd == 'headline':
        ov = headline_lockup(a.text, a.layout, a.kicker, a.sub, a.tag, a.dur)
    elif a.cmd == 'number':
        ov = number_reveal(a.label, a.start, a.end, a.prefix, sub=a.sub, note=a.note, dur=a.dur)
    else:
        ov = end_card(a.keyword, a.promise, price=a.price, dur=a.dur)
    render(a.out, ov, bg=a.bg, bg_start=a.bg_start, bg_filter=a.bg_filter, mood=a.mood)
    print(a.out)


if __name__ == '__main__':
    main()
