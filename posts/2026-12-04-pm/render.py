import json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/home/claude/tq-media/engine/fonts/'
INK=(21,23,26); IV=(247,244,238); GOLD=(201,164,108); MUTE=(160,156,148); LINE=(52,55,60)
def F(name,size,w):
    f=ImageFont.truetype(FD+name,size)
    try: f.set_variation_by_axes([w])
    except Exception as e: print('varfail',e)
    return f
COR=lambda s,w=500:F('CormorantGaramond[wght].ttf',s,w)
JOS=lambda s,w=400:F('Jost[wght].ttf',s,w)
R=json.load(open('plan.json'))
q=[r['qty'] for r in R]; assert q==[6,3,1,4,7]
per=R[0]['per']; full5=5*per; assert full5==210
pct=[round(100*full5/r['room'],1) for r in R]; assert pct==[11.7,19.1,30.0,16.2,10.5], pct
assert 2*full5/R[2]['room']==0.6
DISC1='EXAMPLE ACCOUNTS · NOT A TRADING RESULT'
DISC2='Hypothetical examples. Education only, not financial advice.'
DISC3='Futures trading involves substantial risk of loss.'

def ctext(d,y,t,f,fill,W):
    w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=fill)
def device(img,shot,cx,top,width,maxh=None):
    s=Image.open(shot).convert('RGB'); sc=width/s.width; s=s.resize((width,int(s.height*sc)),Image.LANCZOS)
    if maxh and s.height>maxh: s=s.crop((0,0,width,maxh))
    pad=22; W2=width+2*pad; H2=s.height+2*pad
    sh=Image.new('RGBA',(W2+80,H2+80),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,52,40+W2,52+H2),48,fill=(0,0,0,170))
    sh=sh.filter(ImageFilter.GaussianBlur(22)); img.paste(sh,(int(cx-W2/2-40),top-40),sh)
    d=ImageDraw.Draw(img); x0=int(cx-W2/2)
    d.rounded_rectangle((x0,top,x0+W2,top+H2),46,fill=(10,11,13),outline=(70,72,78),width=3)
    m=Image.new('L',s.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,s.width,s.height),26,fill=255)
    img.paste(s,(x0+pad,top+pad),m); return top+H2
def frame(W,H,n):
    img=Image.new('RGB',(W,H),INK); d=ImageDraw.Draw(img)
    # subtle grid
    for x in range(0,W,90): d.line((x,0,x,H),fill=(27,29,33))
    for y in range(0,H,90): d.line((0,y,W,y),fill=(27,29,33))
    f=JOS(26,500); d.text((64,58),'TRADEQUANT FUTURES',font=f,fill=GOLD)
    t=f'{n}/5'; d.text((W-64-d.textlength(t,font=f),58),t,font=f,fill=MUTE)
    lab=JOS(24,500); tw=d.textlength(DISC1,font=lab)
    d.rounded_rectangle((64,104,64+tw+36,148),22,outline=GOLD,width=2); d.text((82,111),DISC1,font=lab,fill=GOLD)
    fs=JOS(25,400); d.text((64,H-118),DISC2,font=fs,fill=MUTE); d.text((64,H-82),DISC3,font=fs,fill=MUTE)
    return img,d
def slides(W,H,out):
    tall=H>1500; S=[]
    # 1 answer
    img,d=frame(W,H,1); y=330 if tall else 200
    d.text((64,y),'Same strategy. Five accounts.',font=COR(76 if tall else 70,600),fill=IV); y+=100
    d.text((64,y),'Five MNQ on each?',font=COR(76 if tall else 70,600),fill=GOLD); y+=140 if tall else 120
    d.text((64,y),"Today's size, from each account's own room:",font=JOS(34,400),fill=MUTE); y+=70
    cw=(W-128-4*20)/5
    for i,r in enumerate(R):
        x=64+i*(cw+20); h=440 if tall else 250
        d.rounded_rectangle((x,y,x+cw,y+h),18,fill=(30,32,36),outline=GOLD if r['k']=='C' else LINE,width=2)
        ctext_x=lambda t,f,yy,c: d.text((x+(cw-d.textlength(t,font=f))/2,yy),t,font=f,fill=c)
        ctext_x(r['k'],JOS(30,500),y+22,MUTE); ctext_x(str(r['qty']),JOS(170 if tall else 120,500),y+(110 if tall else 55),GOLD); ctext_x('MNQ',JOS(26,500),y+h-52,IV)
    y+= (440 if tall else 250)+50
    d.text((64,y),'The plan says 6 · 3 · 1 · 4 · 7. Not 5.',font=JOS(38,500),fill=IV)
    img.save(f'{out}/1.png'); 
    # 2 the cost
    img,d=frame(W,H,2); y=230 if tall else 200
    d.text((64,y),'One stop. One cost.',font=COR(84,600),fill=IV); y+=130
    d.text((64,y),'$42',font=JOS(200 if tall else 170,500),fill=GOLD); y+=(250 if tall else 205)
    d.text((64,y),'per MNQ: 20-pt stop + 2 ticks slippage + $1 fees',font=JOS(34,400),fill=IV); y+=70
    d.text((64,y),'5 MNQ at a full stop = $210, on every account.',font=JOS(38,500),fill=IV); y+=110
    device(img,'card0.png',W/2,y,620 if tall else 520,maxh=H-200-y-40)
    img.save(f'{out}/2.png')
    # 3 damage chart
    img,d=frame(W,H,3); y=230 if tall else 200
    d.text((64,y),'Same loss.',font=COR(84,600),fill=IV); y+=100
    d.text((64,y),'Different damage.',font=COR(84,600),fill=GOLD); y+=140 if tall else 120
    d.text((64,y),'One $210 stop (5 MNQ) takes this much room:',font=JOS(32,400),fill=MUTE); y+=80
    bw=W-128-260; rowh=175 if tall else 112
    for r,p in zip(R,pct):
        d.text((64,y+8),r['k'],font=JOS(44,600),fill=IV)
        d.text((120,y+14),f"${r['room']:,} room",font=JOS(28,400),fill=MUTE)
        bx=64; by=y+66; L=int(bw*p/30.0)
        d.rounded_rectangle((bx,by,bx+bw,by+30),15,fill=(34,36,40))
        d.rounded_rectangle((bx,by,bx+max(L,30),by+30),15,fill=GOLD if r['k']=='C' else (120,108,86))
        d.text((bx+bw+24,by-14),f'{p:.1f}%',font=JOS(44,600),fill=GOLD if r['k']=='C' else IV)
        y+=rowh
    y+=30
    d.text((64,y),'Two stops on C: $420, 60% of its room.',font=JOS(38,500),fill=IV)
    img.save(f'{out}/3.png')
    # 4 real app
    img,d=frame(W,H,4); y=230 if tall else 200
    d.text((64,y),'Size each account',font=COR(84,600),fill=IV); y+=100
    d.text((64,y),'from its own room.',font=COR(84,600),fill=GOLD); y+=130
    d.text((64,y),'Account C, $700 of room: half size, 1 MNQ.',font=JOS(34,400),fill=IV); y+=80
    device(img,'card2.png',W/2,y,700 if tall else 560,maxh=H-200-y-40)
    img.save(f'{out}/4.png')
    # 5 CTA
    img,d=frame(W,H,5); y=260 if tall else 210
    d.text((64,y),'Before the open:',font=COR(84,600),fill=IV); y+=100
    d.text((64,y),'one size per account.',font=COR(84,600),fill=GOLD); y+=150
    for t in ['1  Room = balance − floor − buffer','2  Lockout = 30% of that room','3  Size = lockout ÷ 2 trades ÷ $42']:
        d.text((64,y),t,font=JOS(36,400),fill=IV); y+=64
    y+=60
    d.rounded_rectangle((64,y,W-64,y+190),24,fill=(30,32,36),outline=GOLD,width=2)
    d.text((100,y+30),'Free Prop Firm Rules Cheat Sheet',font=JOS(40,600),fill=IV)
    d.text((100,y+100),'Every firm’s drawdown + daily rules · link in bio',font=JOS(30,400),fill=GOLD)
    y+=250
    if tall: device(img,'head.png',W/2,y,620,maxh=H-200-y-40)
    img.save(f'{out}/5.png')
import os
for sub,(W,H) in {'tt':(1080,1920),'ig':(1080,1350)}.items():
    os.makedirs('out/'+sub,exist_ok=True); slides(W,H,'out/'+sub)
print('ok')
