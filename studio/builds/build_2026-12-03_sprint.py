"""Overnight sprint 2026-12-03: three 1080x1920 reels from real product footage.
Run from the repo root with docs/ served on :8765 (python -m http.server 8765 -d docs).
Usage: python studio/builds/build_2026-12-03_sprint.py OUTDIR WORKDIR
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from playwright.sync_api import sync_playwright

OUT, WORK = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
W, H, FPS = 1080, 1920, 30
INK, IVORY, GOLD, MUTED = (21, 23, 26), (247, 244, 238), (201, 164, 108), (150, 154, 160)
SERIF, SANS = 'engine/fonts/CormorantGaramond[wght].ttf', 'engine/fonts/Jost[wght].ttf'
BASE = 'http://localhost:8765'


def font(path, size, wght):
    f = ImageFont.truetype(path, size)
    f.set_variation_by_axes([wght])
    return f

# ---------------------------------------------------------------- numbers (Python port of tqPlan, docs/app)
TICK = {'MNQ': 0.5}
S = dict(instrument='MNQ', stopTicks=80, tradesPerDay=2, dailyPct=30, buffer=200, commission=1.0, slippage=2, userMax=0)


def floor_of(a):
    start, dd = a['start'], a['dd']
    peak = max(a.get('peak') or start, start, a['balance'])
    f = start - dd if a['ddt'] == 'static' else peak - dd
    if a.get('lock') and a['ddt'] != 'static':
        f = min(f, start)
    return f


def plan(a, s=S):
    fl = floor_of(a); room = a['balance'] - fl - s['buffer']
    if room <= 0: return dict(status='LOCK', qty=0, lockout=0, floor=fl, room=room)
    lock = room * s['dailyPct'] / 100
    if a.get('dl', 0) > 0 and a['dl'] < lock: lock = a['dl']
    pnl = a.get('pnl', 0); left = lock + min(pnl, 0)
    lockout = max(0, math.floor(lock))
    per = (s['stopTicks'] + s['slippage']) * TICK[s['instrument']] + s['commission']
    rpt = left / max(1, s['tradesPerDay']); q = math.floor(rpt / per)
    if a.get('maxMicros') and q > a['maxMicros']: q = a['maxMicros']
    if q == 0: return dict(status='LOCK', qty=0, lockout=lockout, floor=fl, room=room, per=per)
    if room < a['dd'] * 0.4 or pnl < 0:
        h = q // 2
        return dict(status='LOCK' if h == 0 else 'REDUCE', qty=h, full=q, lockout=lockout, floor=fl, room=room, per=per)
    return dict(status='TRADE', qty=q, lockout=lockout, floor=fl, room=room, per=per, rpt=rpt)


def acct(nick, bal, peak, ddt, dd=2000, dl=0, pnl=0):
    return dict(id=nick[-1].lower() + 'x', nick=nick, preset='', phase='eval', start=50000, balance=bal, peak=peak,
                pnlToday=pnl, pnl=pnl, dd=dd, ddt=ddt, dl=dl, tg=3000, cr=0, lock=True, lockAt='', maxMinis=4, maxMicros=40,
                automated=False)

# V1 Before the Bell: three example accounts, one rulebook (EOD trailing $2,000)
V1 = [acct('Example account A', 51050, 51050, 'eod'), acct('Example account B', 50500, 51000, 'eod'),
      acct('Example account C', 48600, 50000, 'eod')]
# V2 Three rulebooks: same balance, three drawdown rules
V2 = [acct('Rulebook A · EOD trailing', 50600, 50600, 'eod'), acct('Rulebook B · Intraday trailing', 50600, 51100, 'intraday'),
      acct('Rulebook C · Static + $500 daily limit', 50600, 50600, 'static', dl=500)]
P1 = [plan(a) for a in V1]; P2 = [plan(a) for a in V2]

# V3 path: same five days, two orders, EOD trailing $2,000 with the trail locking at the $50,000 start
def path(days, start=50000, dd=2000):
    bal, peak, out = start, start, []
    for i, d in enumerate(days, 1):
        fl = min(peak - dd, start); bal += d
        out.append((i, d, bal, fl))
        if bal <= fl: return out, i
        peak = max(peak, bal)
    return out, None
DAYS_A = [800, -1200, -900, 1500, 1000]
DAYS_B = [-1200, 800, 1500, -900, 1000]
PA, FAIL_A = path(DAYS_A); PB, FAIL_B = path(DAYS_B)

nums = dict(V1=P1, V2=P2, V3=dict(A=PA, failA=FAIL_A, B=PB, failB=FAIL_B, totalA=sum(DAYS_A), totalB=sum(DAYS_B)))
json.dump(nums, open(f'{WORK}/numbers.json', 'w'), indent=1, default=str)
print(json.dumps(nums, default=str))
assert [p['qty'] for p in P1] == [6, 4, 0] and [p['status'] for p in P1] == ['TRADE', 'TRADE', 'LOCK']
assert [p['floor'] for p in P2] == [48600, 49100, 48000] and [p['qty'] for p in P2] == [6, 4, 5]
assert FAIL_A == 3 and FAIL_B is None and sum(DAYS_A) == sum(DAYS_B) == 1200 and PB[-1][2] == 51200
assert PA[2][2] == 48700 and PA[2][3] == 48800

# ---------------------------------------------------------------- footage capture (real pages, simulated inputs)
def capture(name, url, vw, vh, script, seconds, pre_js=None):
    d = f'{WORK}/{name}'; os.makedirs(d, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); ctx = b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=2)
        pg = ctx.new_page()
        if pre_js: pg.add_init_script(pre_js)
        pg.goto(url); pg.wait_for_timeout(700)
        pg.add_style_tag(content='html{scroll-behavior:auto!important} #toast{display:none!important}')
        n = int(seconds * 15)
        for i in range(n):
            t = i / 15
            script(pg, t)
            pg.screenshot(path=f'{d}/{i:04d}.jpg', type='jpeg', quality=90)
        b.close()
    return d


def ease(a, b, t0, t1, t):
    if t <= t0: return a
    if t >= t1: return b
    x = (t - t0) / (t1 - t0); x = x * x * (3 - 2 * x)
    return a + (b - a) * x


def seed(accts):
    st = dict(s={k: v for k, v in S.items()}, accts=[{k: v for k, v in a.items() if k != 'pnl'} for a in accts])
    return "localStorage.setItem('tq-morning-plan-v1', %s);" % json.dumps(json.dumps(st))

APP = f'{BASE}/app/mp-018aa2f13082/index.html'


def plan_top(pg):
    return pg.evaluate("document.querySelector('#plan').getBoundingClientRect().top + window.scrollY")


def s_v1(pg, t):
    top = plan_top(pg) - 12
    pg.evaluate(f"window.scrollTo(0,{ease(0, top + ease(0, 640, 6.0, 11.0, t), 0.4, 2.2, t)})")


def s_v2(pg, t):
    top = plan_top(pg) - 12
    pg.evaluate(f"window.scrollTo(0,{ease(0, top, 0.4, 2.0, t) + ease(0, 700, 5.5, 11.5, t)})")


def s_v3(pg, t):
    # Real typing into the free Trailing Drawdown Calculator: high-water mark 50,800, balance 48,700
    y_inputs = pg.evaluate("document.getElementById('hwm').getBoundingClientRect().top + window.scrollY") - 260
    y_res = pg.evaluate("document.querySelector('form#f').getBoundingClientRect().bottom + window.scrollY") - 120
    pg.evaluate(f"window.scrollTo(0,{ease(y_inputs, y_res, 7.2, 8.6, t)})")
    for fid, val, t0 in (('hwm', '50800', 2.2), ('bal', '48700', 4.6)):
        if t0 <= t < t0 + 0.07:
            pg.evaluate(f"(function(){{var e=document.getElementById('{fid}');e.focus();e.value='{val}';e.dispatchEvent(new Event('input',{{bubbles:true}}));}})()")


# ---------------------------------------------------------------- overlay drawing
F_HOOK = font(SERIF, 96, 600); F_HOOK_S = font(SERIF, 80, 600)
F_ANS = font(SANS, 44, 500); F_PILL = font(SANS, 50, 600); F_SMALL = font(SANS, 27, 400); F_KICK = font(SANS, 30, 600)
F_END_H = font(SERIF, 92, 600); F_END_B = font(SANS, 44, 400); F_END_CTA = font(SANS, 50, 600)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines


def pill(img, text, cy, f=F_PILL, fg=IVORY, bg=INK, alpha=235):
    d = ImageDraw.Draw(img)
    lines = wrap(d, text, f, W - 220)
    lh = int(f.size * 1.22); th = lh * len(lines); tw = max(d.textlength(l, font=f) for l in lines)
    x0, y0 = (W - tw) / 2 - 38, cy - th / 2 - 26
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle([x0, y0, x0 + tw + 76, y0 + th + 52], radius=30, fill=bg + (alpha,), outline=GOLD + (255,), width=3)
    img.alpha_composite(ov)
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 26 + i * lh + lh / 2), l, font=f, fill=fg, anchor='mm')


def hook_band(img, kicker, hook, ans, y=0, h=470):
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([0, y, W, y + h], fill=INK + (240,))
    od.line([70, y + h - 2, W - 70, y + h - 2], fill=GOLD + (255,), width=3)
    img.alpha_composite(ov); d = ImageDraw.Draw(img)
    d.text((70, y + 70), kicker.upper(), font=F_KICK, fill=GOLD)
    yy = y + 120
    for l in wrap(d, hook, F_HOOK, W - 140):
        d.text((70, yy), l, font=F_HOOK, fill=IVORY); yy += 100
    for l in wrap(d, ans, F_ANS, W - 140):
        d.text((70, yy + 18), l, font=F_ANS, fill=GOLD); yy += 56


def legal(img, extra=None):
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([0, H - 118, W, H], fill=INK + (225,)); img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    d.text((W / 2, H - 82), 'Simulated example · not a trading result', font=F_SMALL, fill=IVORY, anchor='mm')
    d.text((W / 2, H - 44), extra or 'Education, not financial advice. Futures trading involves substantial risk of loss.', font=F_SMALL, fill=MUTED, anchor='mm')


def end_card(title, body, cta, sub):
    img = Image.new('RGBA', (W, H), INK + (255,)); d = ImageDraw.Draw(img)
    d.text((W / 2, 420), 'TRADEQUANT', font=F_KICK, fill=GOLD, anchor='mm')
    yy = 560
    for l in wrap(d, title, F_END_H, W - 160):
        d.text((W / 2, yy), l, font=F_END_H, fill=IVORY, anchor='mm'); yy += 104
    yy += 40
    for l in wrap(d, body, F_END_B, W - 200):
        d.text((W / 2, yy), l, font=F_END_B, fill=(220, 216, 208), anchor='mm'); yy += 60
    yy += 80
    tw = d.textlength(cta, font=F_END_CTA)
    d.rounded_rectangle([(W - tw) / 2 - 50, yy - 52, (W + tw) / 2 + 50, yy + 52], radius=52, fill=GOLD)
    d.text((W / 2, yy), cta, font=F_END_CTA, fill=INK, anchor='mm')
    yy += 120
    for l in wrap(d, sub, F_SMALL, W - 200):
        d.text((W / 2, yy), l, font=F_SMALL, fill=MUTED, anchor='mm'); yy += 40
    return img

# ---------------------------------------------------------------- audio: original bed generated in code
SR = 48000


def music(dur, beats, end_t, seed_=1):
    rng = np.random.default_rng(seed_); n = int(dur * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    chords = [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]]  # Am7 Fmaj7 G7 Em7
    seg = 2.4
    for ci in range(int(dur / seg) + 1):
        c = chords[ci % 4]; s0 = int(ci * seg * SR); s1 = min(n, int((ci + 1) * seg * SR) + int(0.4 * SR))
        if s0 >= n: break
        tt = np.arange(s1 - s0) / SR; env = np.minimum(1, tt / 0.6) * np.minimum(1, (s1 - s0) / SR - tt + 0.05)
        for m in c:
            f = 440 * 2 ** ((m - 69) / 12)
            out[s0:s1] += 0.06 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.3) + 0.15 * np.sin(2 * np.pi * f * 1.003 * tt))
    bpm = 96; step = 60 / bpm
    k = 0
    while k * step < end_t - 0.05:  # soft pulse (filtered kick + hat)
        s0 = int(k * step * SR); L = int(0.25 * SR); tt = np.arange(min(L, n - s0)) / SR
        out[s0:s0 + len(tt)] += 0.35 * np.sin(2 * np.pi * (55 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
        h0 = int((k + 0.5) * step * SR)
        if h0 + 2000 < n:
            nz = rng.standard_normal(2000); nz = np.diff(np.concatenate([[0], nz]))
            out[h0:h0 + 2000] += 0.05 * nz * np.exp(-np.arange(2000) / SR * 60)
        k += 1
    for bt in beats:  # tick on each caption change
        s0 = int(bt * SR); L = int(0.06 * SR)
        if s0 + L < n:
            tt = np.arange(L) / SR; out[s0:s0 + L] += 0.25 * np.sin(2 * np.pi * 1760 * tt) * np.exp(-tt * 70)
    r0 = int((end_t - 1.6) * SR); r1 = int(end_t * SR)  # riser into end card
    tt = np.arange(r1 - r0) / SR; fr = 200 + 1400 * (tt / tt[-1]) ** 2
    out[r0:r1] += 0.12 * (tt / tt[-1]) ** 2 * (np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.5 * rng.standard_normal(len(tt)) * (tt / tt[-1]))
    s0 = r1; L = min(int(1.8 * SR), n - s0); tt = np.arange(L) / SR  # hit
    out[s0:s0 + L] += 0.6 * np.sin(2 * np.pi * (45 + 80 * np.exp(-tt * 20)) * tt) * np.exp(-tt * 3)
    for m in (57, 64, 69, 72):
        out[s0:s0 + L] += 0.07 * np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * tt) * np.exp(-tt * 1.5)
    fade = int(0.4 * SR); out[-fade:] *= np.linspace(1, 0, fade)
    out /= np.max(np.abs(out)) + 1e-9; out *= 0.8
    st = np.stack([out, np.roll(out, 240)], 1)
    return (st * 32767).astype(np.int16)


def write_wav(path, data):
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())

# ---------------------------------------------------------------- render
def render(name, dur, frames_dir, layout, beats, end_t, endimg):
    files = sorted(os.listdir(frames_dir)); raw = f'{WORK}/{name}_v.mp4'
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', raw], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        t = i / FPS
        if t >= end_t:
            a = min(1, (t - end_t) / 0.3); fr = endimg.copy()
            if a < 1:
                prev = layout(Image.open(f'{frames_dir}/{files[min(len(files) - 1, int(end_t * 15))]}'), end_t - 0.01)
                fr = Image.blend(prev, endimg, a)
        else:
            src = Image.open(f'{frames_dir}/{files[min(len(files) - 1, int(t * 15))]}')
            fr = layout(src, t)
        pr.stdin.write(fr.convert('RGB').tobytes())
    pr.stdin.close(); pr.wait()
    wav = f'{WORK}/{name}.wav'; write_wav(wav, music(dur, beats, end_t, seed_=len(name)))
    out = f'{OUT}/{name}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    return out


def beat_text(beats, t):
    cur = None
    for bt, txt in beats:
        if t >= bt: cur = txt
    return cur

# ---- V1: split screen, Before the Bell
alexa = Image.open('docs/img/alexa_prewar_mac.jpg').convert('RGB').crop((335, 40, 1005, 615))  # no laptop logo in frame
TOPH = 1000; BOTH = H - TOPH
B1 = [(0.0, None), (1.8, f'Account A: {P1[0]["qty"]} MNQ. Lockout ${P1[0]["lockout"]}.'),
      (4.6, f'Account B: {P1[1]["qty"]} MNQ. Lockout ${P1[1]["lockout"]}.'),
      (7.4, 'Account C: 0. Under 40% room. LOCK.'), (10.2, 'Zero is a valid answer.'),
      (12.4, 'Decided before the open. Not during it.')]


def lay1(src, t):
    img = Image.new('RGBA', (W, H), INK + (255,))
    top = src.convert('RGB').resize((W, int(src.height * W / src.width)))
    img.paste(top.crop((0, 0, W, TOPH)), (0, 0))
    z = 1 + 0.06 * t / 16; cw, ch = alexa.width / z, alexa.height / z
    a = alexa.crop(((alexa.width - cw) / 2, (alexa.height - ch) / 2 + 10 * (z - 1), (alexa.width + cw) / 2, (alexa.height + ch) / 2))
    a = a.resize((W, int(W * ch / cw)))
    img.paste(a.crop((0, 0, W, BOTH)), (0, TOPH))
    ImageDraw.Draw(img).line([0, TOPH, W, TOPH], fill=GOLD, width=4)
    hook_band(img, 'Before the bell · simulated example', 'Tomorrow’s size, decided tonight.', '3 accounts: 6, 4 and 0 MNQ.', h=430)
    txt = beat_text(B1, t)
    if txt: pill(img, txt, TOPH + 150)
    d = ImageDraw.Draw(img); d.text((W - 30, H - 140), 'AI-generated brand character', font=F_SMALL, fill=IVORY, anchor='rd')
    legal(img)
    return img

# ---- V2: three rulebooks, full-frame app
B2 = [(0.0, None), (2.2, 'Same $50,600 balance. Same $2,000 drawdown.'),
      (4.6, f'EOD trailing: floor ${P2[0]["floor"]:,} = {P2[0]["qty"]} MNQ'),
      (7.0, f'Intraday trailing: floor ${P2[1]["floor"]:,} = {P2[1]["qty"]} MNQ'),
      (9.4, f'Static + $500 daily limit: floor ${P2[2]["floor"]:,} = {P2[2]["qty"]} MNQ'),
      (11.8, 'Know the rulebook before you size.')]


def lay_full(hook, beats, pill_y=1290):
    def f(src, t):
        img = Image.new('RGBA', (W, H), INK + (255,))
        fr = src.convert('RGB').resize((W, int(src.height * W / src.width)))
        img.paste(fr.crop((0, 0, W, H)), (0, 0))
        hook_band(img, *hook)
        txt = beat_text(beats, t)
        if txt: pill(img, txt, pill_y)
        legal(img)
        return img
    return f

# ---- V3: profitable but failed, free Trailing Drawdown Calculator
B3 = [(0.0, None), (1.8, 'Day 1 +$800. Day 2 −$1,200. Day 3 −$900.'),
      (4.6, 'Peak $50,800, so floor $48,800. Balance $48,700.'),
      (7.6, 'Failed on day 3. Days 4–5 (+$2,500) never happen.'),
      (10.2, 'Same 5 days, losses first: ends $51,200. Passes.'),
      (12.6, 'The total is the same. The order isn’t.')]

if __name__ == '__main__':
    only = os.environ.get('ONLY', '123')
    if '1' in only:
        fd = capture('v1', APP, 540, 500, s_v1, 14.0, pre_js=seed(V1))
        render('before_the_bell_v2_split', 16.5, fd, lay1, [b for b, _ in B1[1:]], 14.0,
               end_card('Morning Plan', 'Every account, its own contracts and its own lockout. Before the open.',
                        '$39 · link in bio', 'Works in any browser. Does not place trades. 7-day money-back guarantee. Education, not financial advice.'))
    if '2' in only:
        fd = capture('v2', APP, 540, 960, s_v2, 14.0, pre_js=seed(V2))
        render('three_rulebooks', 16.5, fd, lay_full(('Three rulebooks · simulated example', 'Same balance. Three floors.', 'Floors $48,600 · $49,100 · $48,000. Size 6, 4, 5 MNQ.'), B2),
               [b for b, _ in B2[1:]], 14.0,
               end_card('Which rulebook is yours?', 'Drawdown type and daily limits for each firm, on one page.',
                        'Free cheat sheet · link in bio', 'Free Prop Firm Rules Cheat Sheet. Rules change; verify with your firm. Education, not financial advice.'))
    if '3' in only:
        fd = capture('v3', f'{BASE}/tools/drawdown-calculator.html', 540, 960, s_v3, 14.0)
        render('profitable_still_failed', 16.5, fd, lay_full(('Why profitable traders fail evals', 'Up $1,200. Still failed.', 'The floor hit on day 3, before the green days.'), B3, pill_y=1500),
               [b for b, _ in B3[1:]], 14.0,
               end_card('Check your floor first.', 'Where is your max-loss line right now? Free Trailing Drawdown Calculator.',
                        'Free calculators · link in bio', 'tradequantfutures.com/tools. Education, not financial advice.'))
