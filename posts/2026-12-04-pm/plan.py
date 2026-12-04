import math, json
TICK={'MNQ':0.5}
S=dict(instrument='MNQ',stopTicks=80,tradesPerDay=2,dailyPct=30,buffer=200,commission=1.0,slippage=2,userMax=0)
def floor_(a):
    start,dd=a['start'],a['dd']; peak=max(a.get('peak') or start,start)
    f=start-dd if a['ddt']=='static' else peak-dd
    if a.get('lock') and a['ddt']!='static':
        lockAt=start if a.get('lockAt') in ('',None) else a['lockAt']
        f=min(f,lockAt)
    return f
def plan(a,s=S):
    a=dict(a); a['peak']=max(a['peak'],a['balance'])
    fl=floor_(a); room=a['balance']-fl-s['buffer']
    lock=room*s['dailyPct']/100
    if a.get('dl',0)>0 and a['dl']<lock: lock=a['dl']
    left=lock+min(a.get('pnlToday',0),0)
    per=(s['stopTicks']+s['slippage'])*TICK[s['instrument']]+s['commission']
    rpt=left/max(1,s['tradesPerDay']); q=math.floor(rpt/per)
    q=min(q,a.get('maxMicros',40))
    full=q; status='TRADE'
    if room<a['dd']*0.4 or a.get('pnlToday',0)<0:
        q=q//2; status='REDUCE' if q>0 else 'LOCK'
    return dict(floor=fl,room=room,lockout=math.floor(lock),per=per,rpt=rpt,full=full,qty=q,status=status)
base=dict(start=50000,dd=2000,ddt='eod',dl=0,lock=True,lockAt='',pnlToday=0,maxMicros=40,maxMinis=4,phase='eval',tg=3000,cr=0)
ACCTS=[
 ('A','Fresh eval',dict(base,balance=50000,peak=50000)),
 ('B','Gave back a good day',dict(base,balance=50600,peak=51300)),
 ('C','Down $1,100',dict(base,balance=48900,peak=50000)),
 ('D','$1,500 drawdown plan',dict(base,dd=1500,balance=50000,peak=50000)),
 ('E','Static drawdown',dict(base,ddt='static',balance=50200,peak=50200)),
]
R=[]
for k,n,a in ACCTS:
    p=plan(a); p.update(k=k,name=n,balance=a['balance'],peak=a['peak'],dd=a['dd'],ddt=a['ddt'])
    p['pct5']=5*p['per']/p['room']; R.append(p)
    print(k,n,p)
assert [r['qty'] for r in R]==[6,3,1,4,7], [r['qty'] for r in R]
assert all(r['per']==42 for r in R)
assert [r['room'] for r in R]==[1800,1100,700,1300,2000]
assert [r['lockout'] for r in R]==[540,330,210,390,600]
json.dump(R,open('plan.json','w'),indent=1)
