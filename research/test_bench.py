import numpy as np,pandas as pd
from checks import *; from failures import *
r=np.random.default_rng(5); n=3000; p=4000*np.exp(np.cumsum(r.normal(0,.3e-4,n))); q=p*1.001*np.exp(r.normal(0,.3e-4,n)); a=np.zeros(n); b=r.integers(0,40,n).astype(float)
B=basis(p,q,b); d=deviation(p,q,b,B); s=pd.Series(np.where(b<=30,p/q,np.nan)); ref=s.shift(60).rolling(601,min_periods=60).median()
assert np.allclose(B[800:],ref.values[800:]); assert np.allclose(np.isnan(d),(b>30)|np.isnan(B))
# only the past: changing the future changes nothing before it
p9=p.copy(); p9[2000:]*=1.5
for f in(lambda x:basis(x,q,b),lambda x:jump(x,25.,3,300),lambda x:reference_check(x,q,b,basis(x,q,b),0,25.,0.,1800),lambda x:reference_check(x,q,b,basis(x,q,b),1,5.,0.,1800),lambda x:reference_check(x,q,b,basis(x,q,b),2,5.,2.,1800),lambda x:plain_gap(x,q,b,50.)): assert np.array_equal(f(p)[:2000],f(p9)[:2000],equal_nan=True)
# quiet market: no alarm. step of 1%: jump alarm at once; confirmation lets it in after 3 s + hold, plain limit after 300 s
c=np.full(1000,4000.); assert not jump(c,10.,0,300).any(); e=c.copy(); e[500:]*=1.01; y=jump(e,25.,3,300); assert y[500] and y[500:].sum()==3+HOLD,y[500:].sum(); y=jump(e,25.,0,300); assert y[500:].sum()==300+HOLD
z=c.copy(); z[500:]=0; assert jump(z,25.,3,300)[500:].all()
g=np.random.default_rng(1); x,k=freeze(p,a,1500,g); assert (x[1500:]==p[1499]).all() and k[1500]==1 and k[-1]==1500 and no_update(k,15.)[1515] and not no_update(k,15.)[1514]
x,k=delay(60)(p,a,1500,g); assert x[1500+59]==p[1499] and x[1600]==p[1540] and k[1559]==60 and k[1600]==a[1540]
x,_=scale(-1.)(p,a,1500,g); assert (x[1500:]==0).all() and (x[:1500]==p[:1500]).all()
v=scale(.0033)(p,a,1500,g)[0]; f=b.copy(); f[:]=1; u=basis(v,q,f)
for kind,x,k2 in((0,25.,0.),(1,10.,0.),(2,5.,2.)):
    y=reference_check(v,q,f,u,kind,x,k2,1800); assert not y[700:1500].any() and y[1500:1530].any() and y[1530:].all(),kind      # keeps ringing, does not get used to the wrong price
    y=reference_check(v,q,f,u,kind,x,k2,300); assert y[1530:1790].all() and not y[1900:].any(),(kind,'reset')                      # after the person's look the level is accepted
assert not reference_check(p,q,f,basis(p,q,f),0,25.,0.,1800).any() and plain_gap(v,q,f,15.)[1500:].all() and not plain_gap(p,q,f,15.).any()
f2=f.copy(); f2[1700:1900]=99; y=reference_check(v,q,f2,basis(v,q,f2),0,25.,0.,1800); assert y[1530:].all(); assert plain_gap(v,q,f2,15.)[1500:].all()      # alarm stays on while the reference is missing
f3=f.copy(); f3[1400:1700]=99; assert not reference_check(v,q,f3,basis(v,q,f3),0,25.,0.,1800)[1440:1700].any()                                              # blind: no alarm, reported as reference missing
o,_=rounding(True)(p,a,1500,g); assert set(np.unique(o))<={3800.,3900.,4000.,4100.,4200.}
print('all tests passed')
