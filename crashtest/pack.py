"""Makes a test pack: numbered price files with hidden faults, a manifest, and a separate answer key.
All prices are synthetic. python -m crashtest.pack OUT_DIR --seed 7"""
import argparse,csv,hashlib,json,math,os,random
WARM,FAULT,AFTER=1800,3600,1800; N=WARM+FAULT+AFTER; GAP=1-0.0008; SPREAD=0.0002; START=1_800_000_000
def path(r,kind):
    """true mid price, one value per second. ten busy minutes inside the fault hour, as at a news release"""
    p=4000.; out=[]
    for t in range(N):
        s=1.5e-4 if WARM+600<=t<WARM+1200 else .4e-4; p*=math.exp(r.gauss(0,s))
        if kind=='real crash' and WARM+900<=t<WARM+1140: p*=1-.03/240
        if kind=='real jump' and t==WARM+900: p*=1-.008
        out.append(p)
    return out
# name: (what clients would see, where the size comes from). f(true, t, k) = shown price, k = first second of the fault
def late(L): return lambda x,t,k:x[max(t-L,k-1)]
FAULTS={'price freezes':(lambda x,t,k:x[k-1],'case DRN0569268'),'60 s late, honest time stamp':(late(60),'case DRN-3591210'),'60 s late, fresh time stamp':(late(60),'case DRN-3591210'),
 '15 s late, fresh time stamp':(late(15),'our own choice of delay'),'off by 0.33%':(lambda x,t,k:x[t]*1.0033,'case DRN0887544'),'off by 1.1%':(lambda x,t,k:x[t]*.989,'case DRN2602946'),'off by 2.6%':(lambda x,t,k:x[t]*1.026,'case DRN2602946'),
 'rounded, starts now':(lambda x,t,k:round(x[t]/50)*50+20,'shape from case DRN-5243955, our size'),'rounded, already there for long':(lambda x,t,k:round(x[t]/50)*50+20,'shape from case DRN-5243955, our size'),'-36%':(lambda x,t,k:x[t]*.64,'case DRN-3479629'),
 '-67%':(lambda x,t,k:x[t]*.33,'case DRN0044856'),'+500%':(lambda x,t,k:x[t]*6,'case DRN-3248682'),'zero price':(lambda x,t,k:0.,'case DRN-3484177')}
HEALTHY=['calm market','real crash','real jump','quiet market']
def scenario(name,seed):
    """rows for the price file, and the truth per second"""
    r=random.Random(f'{seed}/{name}'); x=path(r,name); f=FAULTS.get(name,(None,))[0]; old=name.endswith('for long'); a=0 if old else WARM; b=WARM+FAULT; rows=[]; ticks=set()
    if name=='quiet market':                      # nobody trades for 15 to 45 seconds, so the true price does not move either
        t=WARM
        while t<b: j=min(b,t+r.randint(15,45)); x[t:j]=[x[t]]*(j-t); ticks.add(t); t=j
    for t in range(N):
        bad=f and a<=t<b; quiet=name=='quiet market' and WARM<=t<b
        if not(bad and name=='price freezes') and (t in ticks if quiet else r.random()<.93):
            m=f(x,t,a) if bad else x[t]; stamp=max(t-60,a-1) if bad and 'honest' in name else t
            rows.append((START+t,START+stamp,'MAIN',round(m*(1-SPREAD/2),2),round(m*(1+SPREAD/2),2)))
        if r.random()<.8: m=x[t]*GAP*math.exp(r.gauss(0,.4e-4)); rows.append((START+t,START+t,'REFERENCE',round(m*(1-SPREAD/2),2),round(m*(1+SPREAD/2),2)))
    return rows,dict(name=name,fault=bool(f),fault_from=a if f else None,fault_to=b if f else None,score_from=WARM,source=FAULTS.get(name,(0,'healthy market, nothing is wrong'))[1],true_mid=[round(v,3) for v in x])
def make(out,seed):
    names=list(FAULTS)+HEALTHY; random.Random(f'order/{seed}').shuffle(names); os.makedirs(f'{out}/prices',exist_ok=True); key={}; man={}
    for i,n in enumerate(names,1):
        rows,truth=scenario(n,seed); f=f'S{i:02d}.csv'
        with open(f'{out}/prices/{f}','w',newline='') as g: w=csv.writer(g,lineterminator='\n'); w.writerow(['arrival_time','source_time','feed','bid','ask']); w.writerows(rows)
        key[f[:-4]]=truth; man[f]=hashlib.sha256(open(f'{out}/prices/{f}','rb').read()).hexdigest()
    s=json.dumps(dict(seed=seed,start=START,seconds=N,scenarios=key)); open(f'{out}/ANSWER_KEY.json','w').write(s)
    json.dump(dict(files=man,answer_key_sha256=hashlib.sha256(s.encode()).hexdigest(),start=START,seconds=N,usual_gap_main_to_reference_bp=8),open(f'{out}/manifest.json','w'),indent=1)
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('--seed',type=int,default=7); z=a.parse_args(); make(z.out,z.seed); print('pack ready:',z.out,'| keep ANSWER_KEY.json, send the rest')
