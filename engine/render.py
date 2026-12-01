"""Render a TradeQuant carousel + vertical video from a JSON spec.
Usage: python engine/render.py specs/YYYY-MM-DD.json
Spec: {"date":"2026-12-02","slides":[{"blocks":[["text","serif|sans",size,"ivory|gold|mute",gap,weight]]}]}
Outputs posts/<date>/s_N.png and posts/<date>/short.mp4
"""
import json, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); FD=os.path.join(HERE,"fonts")
C={"ink":(21,23,26),"ivory":(247,244,238),"gold":(201,164,108),"mute":(190,193,198)}
W,H=1080,1920
def font(kind,size,w=None):
    if kind=="serif":
        f=ImageFont.truetype(os.path.join(FD,"CormorantGaramond[wght].ttf"),size); f.set_variation_by_axes([w or 600])
    else:
        f=ImageFont.truetype(os.path.join(FD,"Jost[wght].ttf"),size); f.set_variation_by_axes([w or 400])
    return f
def wrap(d,text,f,maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else:
            if cur: lines.append(cur)
            cur=w
    lines.append(cur); return lines
def slide(n,total_n,blocks,path):
    im=Image.new("RGB",(W,H),C["ink"]); d=ImageDraw.Draw(im)
    d.text((90,120),"TradeQuant",font=font("serif",52),fill=C["ivory"])
    d.rectangle((90,190,150,192),fill=C["gold"])
    d.text((W-90,135),f"{n}/{total_n}",font=font("sans",34,300),fill=C["mute"],anchor="ra")
    laid=[];tot=0
    for b in blocks:
        text,kind,size,color,gap=b[:5]; w=b[5] if len(b)>5 else None
        f=font(kind,size,w); ls=wrap(d,text,f,W-180)
        for l in ls:
            if d.textlength(l,font=f)>W-180: raise SystemExit(f"Word too wide on slide {n}: {l}")
        lh=int(size*1.18); laid.append((ls,f,C[color],lh,gap)); tot+=lh*len(ls)+gap
    if tot>H-520: raise SystemExit(f"Slide {n} text overflows; shorten it")
    y=(H-tot)/2+40
    for ls,f,col,lh,gap in laid:
        for l in ls: d.text((90,y),l,font=f,fill=col); y+=lh
        y+=gap
    d.text((90,H-150),"Education, not financial advice. Example numbers are illustrative.",font=font("sans",26,300),fill=C["mute"])
    im.save(path)
def main(spec_path):
    spec=json.load(open(spec_path)); out=os.path.join("posts",spec["date"]); os.makedirs(out,exist_ok=True)
    n=len(spec["slides"]); paths=[]
    for i,s in enumerate(spec["slides"],1):
        p=os.path.join(out,f"s_{i}.png"); slide(i,n,s["blocks"],p); paths.append(p)
    dur=3.5; xf=0.4; args=["ffmpeg","-loglevel","error","-y"]
    for p in paths: args+=["-loop","1","-t",str(dur),"-i",p]
    chain=[];prev="0"
    for i in range(1,n):
        lab=f"v{i}"; off=round(i*(dur-xf),2)
        chain.append(f"[{prev}][{i}]xfade=transition=slideleft:duration={xf}:offset={off}[{lab}]"); prev=lab
    fc=";".join(chain)+f";[{prev}]format=yuv420p[v]" if chain else "[0]format=yuv420p[v]"
    args+=["-filter_complex",fc,"-map","[v]","-r","30","-c:v","libx264","-preset","veryfast","-crf","20","-movflags","+faststart",os.path.join(out,"short.mp4")]
    subprocess.run(args,check=True); print("OK",out,n,"slides")
if __name__=="__main__": main(sys.argv[1])
