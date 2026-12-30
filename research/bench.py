"""python bench.py choose  development months: one threshold per check, write chosen.json
python bench.py dev     development months: score the chosen thresholds
python bench.py judge  score the chosen thresholds once"""
import sys,os,glob,json,numpy as np,pandas as pd
from checks import *
from failures import SHAPES,DUR,OWN
PRE=1500; N=200; SEED=20261230; WRONG=5.; MIN_WRONG=30; LIMIT=0.001
def eligible(day):
    s=np.arange(86400); ok=(s>=1800)&~((s>=20*3600+55*60)&(s<22*3600+5*60))
    if pd.Timestamp(day).dayofweek==4: ok&=s<20*3600+55*60
    return ok
def load(folder): return {os.path.basename(f)[:-4]:dict(np.load(f)) for f in sorted(glob.glob(folder+'/*.npz'))}
def shocks(days):
    out=[]
    for k,x in days.items():
        e=eligible(k); p,q=x['p1'],x['p2']; last=-10**9
        for t in range(1800,86400-1200,300):
            m,n=(p[t+299]/p[t-1]-1)*1e4,(q[t+299]/q[t-1]-1)*1e4
            if e[t] and e[t+1199] and abs(m)>=50 and np.sign(m)==np.sign(n) and abs(n)>=30 and t-last>=14400: out.append((k,t,round(m)));last=t
    return out
def places(days,g):
    ks=list(days); out=[]
    while len(out)<N:
        k=ks[g.integers(len(ks))]; t=int(g.integers(1800,86400-DUR)); e=eligible(k)
        if e[t] and e[t+DUR-1]: out.append((k,t))
    return out
def inject(days,where,sets,reset=RESET):
    """one row per shape, place, check, value"""
    rows=[]
    for si,(name,(f,src)) in enumerate(SHAPES.items()):
        for wi,(k,t) in enumerate(where):
            x=days[k]; s=slice(t-PRE,t+DUR); p,a,q,b=x['p1'][s],x['a1'][s].astype(float),x['p2'][s],x['a2'][s].astype(float)
            shown,age=f(p,a,PRE,np.random.default_rng([SEED,si,wi])); wrong=np.abs(shown[PRE:]/p[PRE:]-1)*1e4>WRONG; n=int(wrong.sum())
            if n<(3 if name in OWN else MIN_WRONG): rows.append((name,wi,'-','-',n,np.nan,np.nan,np.nan)); continue
            u=basis(shown,q,b); first=int(np.argmax(wrong))
            for c,v,best in sets:
                al=alarms(c,v,shown,age,q,b,u,best,reset)[PRE:]; hit=al&(np.arange(DUR)>=first); rows.append((name,wi,c,str(v),n,(al&wrong).sum()/n,float(np.argmax(hit)-first) if hit.any() else np.nan,np.nan_to_num(b[PRE:],nan=1e9).__gt__(FRESH).mean()))
    r=pd.DataFrame(rows,columns=['shape','place','check','value','wrong_s','blocked','seconds_to_alarm','ref_missing']); r['caught']=r.blocked>=.9; return r
def healthy(days,sets,reset=RESET):
    sh=shocks(days); rows=[]; miss=[]
    for k,x in days.items():
        e=eligible(k); p,a,q,b=x['p1'],x['a1'].astype(float),x['p2'],x['a2'].astype(float); u=basis(p,q,b); z=np.zeros(86400,bool)
        for kk,t,_ in sh:
            if kk==k: z[t:t+900]=True
        miss.append((b>FRESH)[e].mean())
        for c,v,best in sets:
            y=alarms(c,v,p,a,q,b,u,best,reset); rows.append((k,c,str(v),(y&e).sum(),e.sum(),(y&z).sum(),z.sum()))
    r=pd.DataFrame(rows,columns=['day','check','value','stopped','seconds','stopped_shock','seconds_shock']); return r,sh,1-np.mean(miss)
def all_sets(best): return [(c,v,best) for c in GRID for v in GRID[c]]
def choose(I,H):
    I=I[(I.check!='-')&~I['shape'].isin(OWN)]; s=I.groupby(['check','value','shape']).caught.mean().groupby(['check','value']).mean(); g=H.groupby(['check','value'])[['stopped','seconds']].sum(); return pd.DataFrame({'caught':s,'healthy_stopped':g.stopped/g.seconds})
def pick(T,c):
    t=T.loc[c]; ok=t[t.healthy_stopped<=LIMIT]; r=ok.sort_values(['caught','healthy_stopped'],ascending=[False,True]) if len(ok) else t.sort_values('healthy_stopped'); return next(v for v in GRID[c] if str(v)==r.index[0])
def long_fault(days,g,sets,reset,places_n=100,fault=3600,after=1800):
    """a fault of one hour, then the right price again for 30 minutes. minutes of wrong price that could be traded, minutes of right price blocked afterwards"""
    ks=list(days); where=[]; rows=[]
    while len(where)<places_n:
        k=ks[g.integers(len(ks))]; t=int(g.integers(1800,86400-fault-after)); e=eligible(k)
        if e[t:t+fault+after].all(): where.append((k,t))
    for si,(name,(f,src)) in enumerate(SHAPES.items()):
        if name in OWN: continue
        for wi,(k,t) in enumerate(where):
            x=days[k]; s=slice(t-PRE,t+fault+after); p,a,q,b=x['p1'][s],x['a1'][s].astype(float),x['p2'][s],x['a2'][s].astype(float); E=PRE+fault
            shown,age=f(p,a,PRE,np.random.default_rng([SEED,9,si,wi])); shown=shown.copy(); age=age.copy(); shown[E:]=p[E:]; age[E:]=a[E:]; w=np.abs(shown/p-1)*1e4>WRONG; w[:PRE]=False; w[E:]=False; u=basis(shown,q,b)
            for c,v,best in sets:
                al=alarms(c,v,shown,age,q,b,u,best,reset); rows.append((name,wi,k,c,w.sum()/60,(w&~al).sum()/60,al[E:].sum()/60))
    return pd.DataFrame(rows,columns=['shape','place','day','check','wrong_min','tradable_min','blocked_after_min'])
if __name__=='__main__':
    mode=sys.argv[1]; days=load('grid/'+('dev' if mode=='choose' else mode)); g=np.random.default_rng([SEED,1 if mode=='judge' else 0]); where=places(days,g); os.makedirs('out',exist_ok=True); pd.set_option('display.width',250); print(len(days),'days,',len(set(k for k,_ in where)),'of them drawn')
    if mode=='choose':
        S0=[(c,v,{}) for c in GRID if c!='jump + confirmation' for v in GRID[c]]; I0=inject(days,where,S0); H0,sh,cov=healthy(days,S0); T0=choose(I0,H0); best={c:pick(T0,c) for c in GRID if c!='jump + confirmation'}
        S1=[('jump + confirmation',v,best) for v in GRID['jump + confirmation']]; I1=inject(days,where,S1); H1,_,_=healthy(days,S1); T1=choose(I1,H1); best['jump + confirmation']=pick(T1,'jump + confirmation')
        T=pd.concat([T0,T1])*100; T.round(4).to_csv('out/thresholds.csv'); print(T.round(3).to_string()); json.dump(best,open('chosen.json','w')); print(best); sys.exit()
    best=json.load(open('chosen.json')); best['two-stage']=tuple(best['two-stage']); S=[(c,best.get(c,'chosen'),best) for c in NAMES]
    for reset,tag in((RESET,''),(300,'_reset5min')):
        I=inject(days,where,S,reset); H,sh,cov=healthy(days,S,reset); L=long_fault(days,np.random.default_rng([SEED,3 if mode=='judge' else 2]),S,reset)
        for n,x in(('injected',I),('healthy',H),('long',L)): x.to_csv(f'out/{mode}_{n}{tag}.csv',index=False)
        J=I[I.check!='-']; print('\n##### a person reopens after',reset//60,'minutes\ncaught, %')
        M=(J.pivot_table(index='shape',columns='check',values='caught',sort=False)*100)[NAMES]; M.loc['AVERAGE of the 12']=M.drop(index=list(OWN)).mean(); M['places']=J.groupby('shape').place.nunique(); print(M.round(0).to_string())
        A=J.assign(rang=J.seconds_to_alarm<=60).pivot_table(index='shape',columns='check',values='rang',sort=False)[NAMES]*100; print('alarm within 60 s, %'); print(A.round(0).to_string())
        h=H.groupby('check')[['stopped','seconds','stopped_shock','seconds_shock']].sum().reindex(NAMES); print(pd.DataFrame({'healthy stopped %':h.stopped/h.seconds*100,'min per day':h.stopped/h.seconds*22.3*60,'in shocks %':h.stopped_shock/h.seconds_shock*100}).round(3).to_string())
        P=L.pivot_table(index='shape',columns='check',values='tradable_min',sort=False)[NAMES]; P.insert(0,'wrong min',L.groupby('shape').wrong_min.mean()); print('one-hour fault: minutes of wrong price that could be traded'); print(P.round(1).to_string()); print('then: minutes of right price blocked in the next 30'); print(L.pivot_table(index='shape',columns='check',values='blocked_after_min',sort=False)[NAMES].round(1).to_string())
    print('shocks',len(sh),'reference present %',round(cov*100,1))
