"""2026-12-02 daily reel: D4 adapted, "Can your bot even run there?" (Prop Firm Intel, free).
Real footage only (F05 compare page, F04 stacking planner). No AI imagery, no Higgsfield.
Run: python3 -I studio/builds/build_2026-12-02.py
"""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'studio', 'type'))
import tqtype
from tqtype import render, contact_sheet
# Creative gate: no beige/brown look. Cool deep-ink plate instead of the default warm espresso grade.
tqtype.PLATE_GRADE = 'colorlevels=romax=0.20:gomax=0.24:bomax=0.40'
from overlays import headline_lockup, number_reveal

FOOT = os.path.join(ROOT, 'footage')
F05 = os.path.join(FOOT, 'tq_05_prop-firm-intel_compare-sort-firm-page_9x16.mp4')
F07 = os.path.join(FOOT, 'tq_07_homepage_hero-scroll_9x16.mp4')
F04 = os.path.join(FOOT, 'tq_04_account-stacking_hedging-warning_9x16.mp4')
OUT = os.path.join(ROOT, 'posts', '2026-12-02'); os.makedirs(OUT, exist_ok=True)
WORK = os.path.join(OUT, '_seg'); os.makedirs(WORK, exist_ok=True)

# ---- numbers, computed this run from the site's firm-rules snapshot (firm-owned sources, verified 2026-12-01)
snap = json.load(open(os.path.join(ROOT, 'engine', 'prop_rules_snapshot.json')))
firms = {}
for r in snap['records']:
    firms.setdefault(r['firm'], ((r.get('automation') or {}).get('status'),
                                 (r.get('ninjatrader8') or {}).get('supported')))
TOTAL = len(firms)
BOTH = sum(1 for a, n in firms.values() if a == 'allowed' and n is True)
PROHIB = sum(1 for a, n in firms.values() if a == 'prohibited')
assert (TOTAL, BOTH, PROHIB) == (7, 2, 3), (TOTAL, BOTH, PROHIB)
json.dump(dict(firms_tracked=TOTAL, automation_and_nt8_new_accounts=BOTH, automation_prohibited=PROHIB,
               source='engine/prop_rules_snapshot.json', snapshot_verified_on=snap['verified_on']),
          open(os.path.join(OUT, 'numbers.json'), 'w'), indent=1)

WT = dict(win=(90, 250, 900, 900), src_y=110)
TAGY = 250 + 900 + 44
segs = []

def seg(name, ov, **kw):
    p = os.path.join(WORK, name + '.mp4'); render(p, ov, workdir=os.path.join(WORK, 'tmp'), **kw); segs.append(p)

# 1 Hook (0-3.0): the Automation sort makes the allowed firms jump to the top
seg('s1', headline_lockup('CAN YOUR BOT|EVEN *run* THERE?', 'lower', kicker='The Quant Edit',
                          tag='Source-linked · verify with your firm', tag_y=TAGY, dur=3.4, t_in=0.0),
    bg=F05, bg_start=5.6, treatment='window', window=WT)
# 2 Setup (3.0-7.5): swipe through the columns
seg('s2', headline_lockup('EVERY FIRM WRITES|A DIFFERENT *book*.', 'lower', kicker='Firm policies',
                          sub='Automation. NinjaTrader 8. Copiers.', tag='Verified Dec 1, 2026', tag_y=TAGY,
                          dur=4.5, t_in=0.1),
    bg=F05, bg_start=1.2, treatment='window', window=WT)
# 3 Math (7.5-13.0): 7 firms -> 2
seg('s3', number_reveal('ALLOW BOTS + NT8 · NEW ACCOUNTS', TOTAL, BOTH, prefix='', dur=5.5, count_at=1.0,
                        count_dur=1.8, sub='Of the 7 firms we track.', note='Firm-owned pages · checked Dec 1, 2026'),
    bg=F05, bg_start=3.5, treatment='focus', focus_at=0.0, focus_dur=0.2)
# 4 Insight (13.0-17.0): the hedging warning lands
seg('s4', headline_lockup('NO CROSS-FIRM|*hedging*.', 'lower', kicker='Same everywhere we looked',
                          tag='Example data', tag_y=TAGY, dur=4.0, t_in=0.4),
    bg=F04, bg_start=8.7, treatment='window', window=dict(win=(90, 250, 900, 900), src_y=420))
# 5 Takeaway / CTA (17.0-22.0): open the firm page, focus pull, free tool URL
seg('s5', headline_lockup('READ THE RULES|*before* YOU BUY.', 'lower', kicker='Free · Prop Firm Intel',
                          sub='tradequantfutures.com/intel/compare', tag='Education, not financial advice',
                          tag_y=250 + 800 + 44, dur=4.6, t_in=0.2),
    bg=F07, bg_start=0.0, treatment='window', window=dict(win=(90, 250, 900, 800), src_y=0))

lst = os.path.join(WORK, 'list.txt')
open(lst, 'w').write(''.join("file '%s'\n" % p for p in segs))
short = os.path.join(OUT, 'short.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30',
                '-movflags', '+faststart', short], check=True)
# cover frame and QA sheet
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1.6', '-i', short, '-frames:v', '1',
                os.path.join(OUT, 'cover.png')], check=True)
contact_sheet(short, os.path.join(WORK, 'sheet.jpg'), [0.1, 1.5, 2.8, 5.5, 9.5, 12.5, 15.5, 20.5], h=560)
print('OK', short)
