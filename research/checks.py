"""Seven price checks. Every check uses only the past. One value per second. bp = 0.01%.
p1 shown price of the broker feed, a1 seconds since it last changed hands, p2 reference price, a2 seconds since its last trade."""
import numpy as np
from numba import njit
FRESH=30      # reference older than this = missing, reference checks stay silent ("blind")
HOLD=5        # an alarm stays on for 5 more seconds
@njit(cache=True)
def basis(p1,p2,a2):
    """usual ratio of the two feeds: median of the window from 660 to 60 seconds ago, only where the reference was fresh"""
    n=len(p1); b=np.full(n,np.nan); w=np.empty(601)
    for t in range(n):
        k=0
        for j in range(max(0,t-660),t-59):
            if a2[j]<=FRESH and p1[j]==p1[j] and p2[j]==p2[j]: w[k]=p1[j]/p2[j]; k+=1
        if k>=60: b[t]=np.median(w[:k])
    return b
@njit(cache=True)
def deviation(p1,p2,a2,b):
    n=len(p1); d=np.full(n,np.nan)
    for t in range(n):
        if a2[t]<=FRESH and b[t]==b[t] and b[t]>0 and p2[t]==p2[t] and p1[t]==p1[t]: d[t]=(p1[t]/p2[t]/b[t]-1)*1e4
    return d
@njit(cache=True)
def hold(x):
    y=x.copy(); last=-10**9
    for t in range(len(x)):
        if x[t]: last=t
        elif t-last<=HOLD: y[t]=True
    return y
@njit(cache=True)
def jump(p1,x,confirm,reset):
    """refuse a price further than x bp from the last accepted one. confirm>0: accept the new level when it has been steady for that many seconds.
    confirm=0: closed until a person looks (`reset` seconds)"""
    n=len(p1); y=np.zeros(n,np.bool_); A=np.nan; on=0
    for t in range(n):
        p=p1[t]
        if p!=p: continue
        if A!=A: A=p; continue
        if abs(p/A-1)*1e4<=x: A=p; on=0; continue
        on+=1; ok=False
        if confirm>0 and on>confirm and p>0:
            ok=True
            for j in range(t-confirm,t+1):
                if not abs(p1[j]/p-1)*1e4<=x: ok=False; break
        elif confirm==0 and on>reset and p>0: ok=True
        if ok: A=p; on=0
        else: y[t]=True
    return hold(y)
@njit(cache=True)
def no_update(a1,s): return hold(a1>s)
@njit(cache=True)
def reference_check(p1,p2,a2,b0,kind,x,k2,reset):
    """kind 0 second feed: |difference|>x.  1 lasting difference: 60-second mean>x (20 known).  2 simplified two-stage example: far from the last 60 s
    (x units of usual noise) and far from the reference (k2 units), unit at least 1 bp; not a copy of any product.
    b0 = usual ratio. While the alarm is on, the check does not learn the new ratio. After `reset` seconds a person has looked and the level is accepted."""
    n=len(p1); y=np.zeros(n,np.bool_); bad=np.zeros(n,np.bool_); d=np.full(n,np.nan); m=np.full(n,np.nan); w=np.empty(601); lastbad=-10**9; b=np.nan; on=0; stage=False; start=-10**9
    for t in range(n):
        known=a2[t]<=FRESH and p2[t]==p2[t] and p1[t]==p1[t]
        if lastbad<t-660 and start<t-660: b=b0[t]
        else:
            k=0; skipped=False
            for j in range(max(0,t-660,start),max(t-59,start+61)):
                if bad[j]: skipped=True
                elif a2[j]<=FRESH and p1[j]==p1[j] and p2[j]==p2[j]: w[k]=p1[j]/p2[j]; k+=1
            if k>=(60 if start<t-660 else 10): b=np.median(w[:k])
            elif not skipped: b=np.nan
        if known and b==b and b>0: d[t]=(p1[t]/p2[t]/b-1)*1e4
        z=False; was=t>0 and y[t-1]      # reference missing: an alarm that is on stays on, an alarm that is off stays off
        if kind==0: z=abs(d[t])>x if d[t]==d[t] else was
        elif kind==1:
            if t>=59:
                s=0.;k=0
                for j in range(max(t-59,start+61),t+1):
                    if d[j]==d[j]: s+=d[j];k+=1
                z=abs(s/k)>x if k>=20 else was
        else:
            if t>=60:
                s=0.
                for j in range(t-60,t): s+=p1[j]
                if s>0: m[t]=(p1[t]/(s/60)-1)*1e4
            if t>=720:
                a=0.;k=0;c=0.;q=0;r=0.
                for j in range(t-660,t-59):
                    if bad[j]: continue
                    if m[j]==m[j]: a+=m[j]*m[j];k+=1
                    if d[j]==d[j]: r+=d[j];c+=d[j]*d[j];q+=1
                s1=max(1.,np.sqrt(a/k)) if k>=60 else np.nan
                s2=max(1.,np.sqrt(max(0.,c/q-(r/q)**2))) if q>=60 else 1.
                far=d[t]==d[t] and abs(d[t])>k2*s2; one=abs(m[t])>x*s1
                if stage: stage=far if d[t]==d[t] else True
                else: stage=one and (far or d[t]!=d[t])
                z=stage
        if z:
            on+=1
            if on>reset: bad[max(0,t-reset-700):t+1]=False; lastbad=-10**9; on=0; stage=False; z=False; b=np.nan; start=t-60       # from now on the level of the last minute is the usual one
            else: bad[t]=True; lastbad=t
        elif d[t]==d[t]: on=0
        y[t]=z
    return hold(y)
@njit(cache=True)
def plain_gap(p1,p2,a2,x):
    """the two prices side by side, no learning at all"""
    n=len(p1); y=np.zeros(n,np.bool_)
    for t in range(n):
        if a2[t]<=FRESH and p2[t]==p2[t] and p1[t]==p1[t]: y[t]=abs(p1[t]/p2[t]-1)*1e4>x
        elif t>0: y[t]=y[t-1]
    return hold(y)
RESET=1800    # a person looks and reopens after 30 minutes (assumption; 5 minutes is reported next to it)
GRID={'jump limit':[10,25,50,100],'jump + confirmation':[1,3,5,10],'no-update timer':[5,15,30,60],'second feed':[5,10,25,50],'two-stage':[(3,2),(5,2),(5,3),(8,3)],'lasting difference':[3,5,10,20],'plain gap':[25,50,75,100]}
NAMES=list(GRID)+['timer + second feed + plain gap']
def alarms(name,v,p1,a1,p2,a2,b0,best,reset=RESET):
    if name=='jump limit': return jump(p1,float(v),0,reset)
    if name=='jump + confirmation': return jump(p1,float(best['jump limit']),int(v),reset)
    if name=='no-update timer': return no_update(a1,float(v))
    if name=='second feed': return reference_check(p1,p2,a2,b0,0,float(v),0.,reset)
    if name=='lasting difference': return reference_check(p1,p2,a2,b0,1,float(v),0.,reset)
    if name=='two-stage': return reference_check(p1,p2,a2,b0,2,float(v[0]),float(v[1]),reset)
    if name=='plain gap': return plain_gap(p1,p2,a2,float(v))
    return no_update(a1,float(best['no-update timer']))|alarms('second feed',best['second feed'],p1,a1,p2,a2,b0,best,reset)|plain_gap(p1,p2,a2,float(best['plain gap']))
