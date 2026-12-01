"""Build the TradeQuant static font instances from the downloaded OFL variable fonts.

Why static instances: PIL and libass (ASS captions) both handle single-style static
fonts far more reliably than variable fonts, and a unique family name per cut lets the
ASS files reference each cut exactly ("TQ Grotesk Heavy", "TQ Serif Italic"...).

Run: python3 -I build_fonts.py   (reads fonts/_dl/, writes fonts/*.ttf)
All sources are SIL Open Font License 1.1 (licenses copied next to the outputs).
"""
import os, shutil, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(HERE, 'fonts', '_dl')
OUT = os.path.join(HERE, 'fonts')

# (output file, family name, source file, axis location)
CUTS = [
    ('TQSerif-Display.ttf', 'TQ Serif Display', 'fraunces__Fraunces[SOFT,WONK,opsz,wght].ttf',
     dict(opsz=144, wght=560, SOFT=30, WONK=0)),
    ('TQSerif-Italic.ttf', 'TQ Serif Italic', 'fraunces__Fraunces-Italic[SOFT,WONK,opsz,wght].ttf',
     dict(opsz=144, wght=460, SOFT=100, WONK=1)),
    ('TQSerif-Light.ttf', 'TQ Serif Light', 'fraunces__Fraunces[SOFT,WONK,opsz,wght].ttf',
     dict(opsz=72, wght=340, SOFT=50, WONK=0)),
    ('TQGrotesk-Black.ttf', 'TQ Grotesk Black', 'intertight__InterTight[wght].ttf', dict(wght=900)),
    ('TQGrotesk-Heavy.ttf', 'TQ Grotesk Heavy', 'intertight__InterTight[wght].ttf', dict(wght=800)),
    ('TQGrotesk-Semi.ttf', 'TQ Grotesk Semi', 'intertight__InterTight[wght].ttf', dict(wght=600)),
    ('TQGrotesk-Text.ttf', 'TQ Grotesk Text', 'intertight__InterTight[wght].ttf', dict(wght=450)),
    ('TQMono-Medium.ttf', 'TQ Mono Medium', 'ibmplexmono__IBMPlexMono-Medium.ttf', None),
    ('TQMono-SemiBold.ttf', 'TQ Mono SemiBold', 'ibmplexmono__IBMPlexMono-SemiBold.ttf', None),
    ('TQMono-Regular.ttf', 'TQ Mono Regular', 'ibmplexmono__IBMPlexMono-Regular.ttf', None),
]


def rename(font, family):
    name = font['name']
    ps = family.replace(' ', '') + '-Regular'
    for rec in list(name.names):
        if rec.nameID in (16, 17, 21, 22, 25):
            name.removeNames(nameID=rec.nameID)
    for nid, val in ((1, family), (2, 'Regular'), (3, ps + ';TQ'), (4, family), (6, ps)):
        name.setName(val, nid, 3, 1, 0x409)
        name.setName(val, nid, 1, 0, 0)
    if 'OS/2' in font:
        font['OS/2'].usWeightClass = 400
        font['OS/2'].fsSelection = (font['OS/2'].fsSelection & ~0b1100001) | 0b1000000  # REGULAR
    if 'head' in font:
        font['head'].macStyle = 0
    for t in ('DSIG', 'STAT'):
        if t in font:
            del font[t]


def main():
    for out, fam, src, loc in CUTS:
        f = TTFont(os.path.join(DL, src))
        if loc:
            f = instancer.instantiateVariableFont(f, loc)
        rename(f, fam)
        f.save(os.path.join(OUT, out))
        print('built', out)
    os.makedirs(os.path.join(OUT, 'licenses'), exist_ok=True)
    for lic in ('fraunces', 'intertight', 'ibmplexmono'):
        shutil.copy(os.path.join(DL, lic + '__OFL.txt'), os.path.join(OUT, 'licenses', lic + '_OFL.txt'))


if __name__ == '__main__':
    sys.exit(main())
