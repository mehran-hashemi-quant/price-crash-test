"""Failure shapes taken from published decisions. Everything here is a SIMULATION on real gold prices, not a replay of the real incidents."""
import numpy as np
DUR=600       # seconds that are scored
def freeze(p,a,i,g): q,b=p.copy(),a.copy(); q[i:]=p[i-1]; b[i:]=a[i-1]+np.arange(1,len(p)-i+1); return q,b
def delay(L):
    def f(p,a,i,g):
        q,b=p.copy(),a.copy(); j=np.maximum(np.arange(i,len(p))-L,i-1); q[i:]=p[j]; b[i:]=np.where(np.arange(i,len(p))-L<i,a[i-1]+np.arange(1,len(p)-i+1),a[j]); return q,b
    return f
def scale(s,sign=False):
    def f(p,a,i,g): q=p.copy(); q[i:]=p[i:]*(1+(s*(1 if g.random()<.5 else -1) if sign else s)); return q,a
    return f
def rounding(old):
    def f(p,a,i,g): q=p.copy(); k=0 if old else i; q[k:]=np.round(p[k:]/100)*100; return q,a
    return f
def spike(s,L):
    def f(p,a,i,g): q=p.copy(); q[i:i+L]=p[i:i+L]*(1+s*(1 if g.random()<.5 else -1)); return q,a
    return f
OWN={'3 s spike of 1.1% (ours)'}      # added by us so that the confirmation check gets the case it is made for. Not from a decision, never used for choosing thresholds
SHAPES={'price freezes':(freeze,'DRN0569268'),'60 s late':(delay(60),'DRN-3591210'),'15 s late':(delay(15),'DRN0887544'),'off by 0.33%':(scale(.0033,True),'DRN0887544'),'off by 1.1%':(scale(.011,True),'DRN2602946'),
 'off by 2.6%':(scale(.026,True),'DRN2602946'),'rounded, starts now':(rounding(False),'DRN-5243955'),'rounded, for months':(rounding(True),'DRN-5243955'),'-36% (roll error)':(scale(-.36),'DRN-3479629'),'-67% (wrong level)':(scale(-.67),'DRN0044856'),
 '+500% (index error)':(scale(5.),'DRN-3248682'),'zero':(scale(-1.),'DRN-3484177'),'3 s spike of 1.1% (ours)':(spike(.011,3),'none')}
