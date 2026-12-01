"""Render the type-system demo reels (9:16, -preset veryfast) into demos/.

Run: python3 -I demos.py [name ...]     names: editorial lower statement captions number endcard reel
Uses real TradeQuant screen recordings from tq-hq/footage/ where they exist;
otherwise the cinematic placeholder plate (graded gradient, light shaft, bokeh, film grain).
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tqtype import render, contact_sheet, Overlay, WINDOW_TOP, WINDOW_LOW
from overlays import headline_lockup, number_reveal, end_card
from captions import estimate_timings, build_ass

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'demos'); os.makedirs(OUT, exist_ok=True)
FOOT = '/home/claude/tq-hq/footage/'
TOOLKIT = FOOT + 'tq_08_hybrid-toolkit_daily-plan-pan_9x16.mp4'
PLANNER = FOOT + 'tq_01_eval-planner_mff-builder-50k_9x16.mp4'   # shows SIMULATED 90% pass: tag required
POSSIZE = FOOT + 'tq_02_position-size_mnq-nq-zero-contracts_9x16.mp4'
DRAWDOWN = FOOT + 'tq_03_drawdown-calculator_trailing-floor_9x16.mp4'
COMPARE = FOOT + 'tq_05_prop-firm-intel_compare-sort-firm-page_9x16.mp4'
def have(p): return p if os.path.exists(p) else None


def editorial():
    ov = headline_lockup('YOUR $50K|ACCOUNT IS|NOT WHAT YOU|*think* IT IS.', 'editorial',
                         kicker='Alexa Explains · No. 01',
                         sub='On most 50K plans, it is a $2,000 drawdown.',
                         tag='Simulated example · not a guarantee', dur=6.0, t_out=5.5, size=92)
    return render(os.path.join(OUT, 'demo_a1_headline_editorial.mp4'), ov, bg=have(PLANNER), bg_start=9.5,
                  treatment='window', window=dict(win=(90, 860, 900, 820), src_y=150))

def lower():
    ov = headline_lockup('FIVE ACCOUNTS.|ONE MORNING *plan*.', 'lower', kicker='Inside TradeQuant',
                         sub='TRADE, REDUCE or LOCK. Every account, every day.', tag='Example data', tag_y=1154,
                         dur=6.0, t_in=0.6)
    return render(os.path.join(OUT, 'demo_a2_headline_lowerthird.mp4'), ov, bg=have(TOOLKIT), bg_start=2.0,
                  treatment='window', window=dict(win=(90, 250, 900, 860), src_y=40))

def statement():
    ov = headline_lockup('TRADE THE *rules*.|NOT THE|ACCOUNT SIZE.', 'statement', kicker="Founder's Notes",
                         tag='Source-linked · verify with your firm', dur=5.5, t_out=5.1)
    return render(os.path.join(OUT, 'demo_a3_headline_statement.mp4'), ov, bg=have(COMPARE), bg_start=6.0,
                  treatment='focus', focus_at=0.15, focus_dur=0.9, mood='morning', seed=4)

def captions():
    line = ('Your account size is a label. Your *drawdown* is the account. '
            '4 MNQ, a 20-point stop: about $170 a loss. Eleven fit. The twelfth fails.')
    words = estimate_timings(line, start=0.35, wps=2.8)
    ass = build_ass(words, os.path.join(OUT, 'demo_b_captions.ass'))
    dur = words[-1]['end'] + 0.8
    blank = Overlay(lambda t: None, dur)
    # VO-over-demo use: captions on real footage (no to-camera Alexa clip exists yet)
    return render(os.path.join(OUT, 'demo_b_kinetic_captions.mp4'), blank, bg=have(POSSIZE), bg_start=0.0,
                  treatment='window', window=dict(win=(90, 250, 900, 900), src_y=330), mood='library', seed=5, ass=ass)

def number():
    ov = number_reveal('A typical $50K evaluation', 50000, 2000,
                       sub='is the money you can actually lose.',
                       note='≈ 4% max drawdown · example · verify your firm', dur=6.5)
    return render(os.path.join(OUT, 'demo_c_number_reveal.mp4'), ov, bg=have(DRAWDOWN), bg_start=4.0,
                  treatment='focus', focus_at=0.1, focus_dur=1.0,
                  mood='blue', seed=8)

def endcard():
    ov = end_card('PLAN', 'for the free Evaluation Planner', dur=4.5)
    return render(os.path.join(OUT, 'demo_d_endcard.mp4'), ov, bg=have(POSSIZE), bg_start=5.0,
                  treatment='focus', focus_at=0.0, focus_dur=0.6, focus_sigma=28)

def reel():
    parts = ['demo_a1_headline_editorial.mp4', 'demo_a2_headline_lowerthird.mp4',
             'demo_a3_headline_statement.mp4', 'demo_b_kinetic_captions.mp4',
             'demo_c_number_reveal.mp4', 'demo_d_endcard.mp4']
    lst = os.path.join(OUT, '_concat.txt')
    with open(lst, 'w') as f:
        for p in parts: f.write("file '%s'\n" % os.path.join(OUT, p))
    out = os.path.join(OUT, 'tq_type_system_showreel.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-c', 'copy', '-movflags', '+faststart', out], check=True)
    os.remove(lst)
    return out

ALL = ['editorial', 'lower', 'statement', 'captions', 'number', 'endcard', 'reel']
if __name__ == '__main__':
    for n in (sys.argv[1:] or ALL):
        print(globals()[n]())
