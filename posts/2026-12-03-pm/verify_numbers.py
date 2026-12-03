import math
start,dd,bal,peak,buf,pct,stop,slip,comm,tpd,tick=50000,2000,50600,50600,200,30,40,2,1.0,2,0.5
floor=min(peak-dd,start)  # EOD trailing, trail stops at start
room=bal-floor-buf; lock=room*pct/100; per=(stop+slip)*tick+comm
q0=min(math.floor(lock/tpd/per),40)
loss=q0*per; left=lock-loss; q1=math.floor(left/tpd/per); q2=q1//2
assert (floor,room,lock,per,q0)==(48600,1800,540,22,12),(floor,room,lock,per,q0)
assert (loss,left,left/tpd,q1,q2)==(264,276,138,6,3)
assert room>=dd*0.4  # REDUCE triggered by negative P&L, not low room
print(floor,room,lock,per,q0,loss,left,q1,q2)
