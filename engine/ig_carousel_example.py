from PIL import Image, ImageDraw, ImageFont
import os; FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonts")+"/"
INK=(21,23,26); IV=(247,244,238); GOLD=(201,164,108); MUTE=(150,154,160); DIM=(38,41,46)
W,H=1080,1350
def S(sz,w=600):
    f=ImageFont.truetype(FD+"CormorantGaramond[wght].ttf",sz); f.set_variation_by_axes([w]); return f
def J(sz,w=400):
    f=ImageFont.truetype(FD+"Jost[wght].ttf",sz); f.set_variation_by_axes([w]); return f
def wrap(d,t,f,mw):
    out=[];cur=""
    for w in t.split():
        x=(cur+" "+w).strip()
        if d.textlength(x,font=f)<=mw: cur=x
        else: out.append(cur);cur=w
    out.append(cur);return out
def base(n):
    im=Image.new("RGB",(W,H),INK);d=ImageDraw.Draw(im)
    d.text((80,78),"TradeQuant",font=S(44),fill=IV); d.rectangle((80,134,128,136),fill=GOLD)
    d.text((W-80,90),f"{n} / 5",font=J(26,300),fill=MUTE,anchor="ra")
    d.line((80,H-120,W-80,H-120),fill=DIM,width=2)
    d.text((80,H-95),"Example uses a typical $50K evaluation. Education only, not financial advice.",font=J(21,300),fill=MUTE)
    return im,d
def para(d,y,t,f,c,mw=W-160,lh=1.22):
    for l in wrap(d,t,f,mw): d.text((80,y),l,font=f,fill=c); y+=int(f.size*lh)
    return y
# 1
im,d=base(1)
d.text((80,380),"YOUR $50K PROP ACCOUNT",font=J(30,500),fill=GOLD)
y=para(d,440,"is not a $50,000 account.",S(118),IV)
y=para(d,y+40,"Here is what you are really trading with.",J(40,300),IV)
d.text((80,H-210),"Swipe",font=J(28,400),fill=GOLD); d.line((180,H-192,240,H-192),fill=GOLD,width=2); d.polygon([(240,H-200),(254,H-192),(240,H-184)],fill=GOLD)
im.save("p1.png")
# 2
im,d=base(2)
d.text((80,230),"YOUR REAL RISK BUDGET",font=J(30,500),fill=GOLD)
d.text((80,280),"$2,000",font=S(260),fill=IV)
y=para(d,600,"A typical $50K evaluation lets you lose about $2,000 before the account is gone.",J(40,300),IV)
# bar graphic
by=y+70; d.rectangle((80,by,W-80,by+34),fill=DIM); wb=int((W-160)*0.04); d.rectangle((80,by,80+wb,by+34),fill=GOLD)
d.text((80,by+56),"4% of the headline number",font=J(30,400),fill=MUTE)
im.save("p2.png")
# 3
im,d=base(3)
d.text((80,230),"SIZE FROM THE $2,000",font=J(30,500),fill=GOLD)
y=para(d,285,"Not from the $50,000.",S(96),IV)
rows=[("4 MNQ, 20-point stop","≈ $170 per loss with fees"),("Losses you can absorb","11"),("The loss that fails the account","the 12th")]
y+=60
for a,b in rows:
    d.line((80,y,W-80,y),fill=DIM,width=2); y+=26
    d.text((80,y),a,font=J(34,300),fill=IV); d.text((W-80,y),b,font=J(34,500),fill=GOLD,anchor="ra"); y+=78
d.line((80,y,W-80,y),fill=DIM,width=2)
im.save("p3.png")
# 4
im,d=base(4)
d.text((80,230),"AND IT TRAILS",font=J(30,500),fill=GOLD)
y=para(d,285,"Every new high pulls the floor up behind you.",S(84),IV)
# chart: equity steps and trailing floor
import math
cx0,cy0,cw,ch=80,y+60,W-160,330
pts=[0,300,250,700,600,1000,900,1300,1250,1500]
xs=[cx0+i*cw/(len(pts)-1) for i in range(len(pts))]
sc=lambda v: cy0+ch-(v+2000)/3700*ch
peak=0;fl=[]
for v in pts: peak=max(peak,v); fl.append(peak-2000)
d.line([(x,sc(v)) for x,v in zip(xs,pts)],fill=GOLD,width=5)
d.line([(x,sc(v)) for x,v in zip(xs,fl)],fill=(200,97,90),width=4)
d.text((cx0,cy0+ch+20),"Balance",font=J(26,400),fill=GOLD); d.text((cx0+180,cy0+ch+20),"Trailing floor",font=J(26,400),fill=(200,97,90))
para(d,cy0+ch+80,"Your cushion stays about $2,000 until the trail stops. Profits do not buy you more room.",J(34,300),IV)
im.save("p4.png")
# 5
im,d=base(5)
d.text((80,230),"PLAN IT IN 60 SECONDS",font=J(30,500),fill=GOLD)
y=para(d,285,"The free Evaluation Planner.",S(104),IV)
y=para(d,y+30,"Pick your firm. Enter your stop and stats. Get your contract size, daily stop and a simulated pass estimate.",J(38,300),IV)
y+=40
for t in ["22 verified firm presets","Consistency-aware daily profit cap","Free, no sign-up"]:
    d.polygon([(92,y+10),(102,y+20),(92,y+30),(82,y+20)],fill=GOLD); d.text((130,y),t,font=J(34,400),fill=IV); y+=62
d.rectangle((80,y+40,W-80,y+150),outline=GOLD,width=2)
d.text((W//2,y+95),"tradequantfutures.com",font=J(42,500),fill=GOLD,anchor="mm")
im.save("p5.png")
