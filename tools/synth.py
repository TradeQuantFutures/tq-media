import numpy as np, scipy.io.wavfile as w, sys
SR=44100
def env(n,a=0.01,r=0.3):
    t=np.arange(n)/SR; e=np.minimum(1,t/a)*np.exp(-t/r); return e
def note(f): return 440*2**((f-69)/12)
def pad(dur,chords,bar):
    n=int(dur*SR); out=np.zeros(n); t=np.arange(n)/SR
    for i,ch in enumerate(chords*50):
        s=int(i*bar*SR)
        if s>=n: break
        L=min(int(bar*1.3*SR),n-s); tt=np.arange(L)/SR
        e=np.minimum(1,tt/0.8)*np.minimum(1,(L/SR-tt)/0.6)
        for m in ch:
            for d in (-0.08,0.08):
                out[s:s+L]+=0.06*e*np.sin(2*np.pi*note(m)*(1+d/100)*tt)
    return out
def kick(L=0.35):
    n=int(L*SR); t=np.arange(n)/SR; f=50+90*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)
def hat(): n=int(0.05*SR); return np.random.randn(n)*np.exp(-np.arange(n)/SR*90)*0.25
def tick(): n=int(0.12*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*1800*t)*np.exp(-t*45)*0.35
def riser(L=1.2):
    n=int(L*SR); t=np.arange(n)/SR; x=np.random.randn(n)
    x=np.convolve(x,np.ones(8)/8,'same'); return x*(t/L)**2*0.35
def hit(L=2.5):
    n=int(L*SR); t=np.arange(n)/SR
    return (kick(L)*0.9+ np.sin(2*np.pi*note(45)*t)*0.25)*np.exp(-t*1.6)
def place(buf,clip,sec,g=1):
    s=int(sec*SR); e=min(len(buf),s+len(clip)); 
    if s<len(buf): buf[s:e]+=g*clip[:e-s]
def build(style,dur,beats,endcard,out):
    n=int(dur*SR); m=np.zeros(n)
    if style=='institutional':   # minor-ish piano pad, 90 bpm soft pulse
        bpm=90; ch=[[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62]]
        m+=pad(dur,ch,4*60/bpm)
        for b in np.arange(0,dur-endcard,60/bpm): place(m,kick()*0.35,b)
    elif style=='viral':          # punchy 120 bpm
        bpm=120; ch=[[50,62,65,69],[46,58,62,65],[48,60,64,67],[45,57,60,64]]
        m+=pad(dur,ch,4*60/bpm)*0.8
        for b in np.arange(0,dur-endcard,60/bpm): place(m,kick()*0.9,b)
        for b in np.arange(30/bpm,dur-endcard,60/bpm): place(m,hat(),b)
    else:                         # analytical ambient 100 bpm
        bpm=100; ch=[[52,59,64,66],[48,55,62,64],[45,57,60,64],[47,54,59,62]]
        m+=pad(dur,ch,4*60/bpm)
        for b in np.arange(0,dur-endcard,30/bpm): place(m,hat()*0.6,b)
        for b in np.arange(0,dur-endcard,120/bpm): place(m,kick()*0.5,b)
    for b in beats: place(m,tick(),b)
    place(m,riser(),dur-endcard-1.2); place(m,hit(),dur-endcard)
    fade=int(0.8*SR); m[-fade:]*=np.linspace(1,0,fade)
    m/=np.max(np.abs(m))*1.1
    st=np.stack([m,np.roll(m,int(0.012*SR))],1)
    w.write(out,SR,(st*32767).astype(np.int16))
if __name__=='__main__':
    style,dur,end,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
    beats=np.arange(2,dur-end,2.0)
    build(style,dur,beats,end,out)
