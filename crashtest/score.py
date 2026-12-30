"""Compares returned logs with the answer key. python -m crashtest.score PACK LOG.csv [LOG2.csv ...] --out report
Log columns: scenario,time,trading,bid,ask,alarm. trading = OPEN or CLOSED. bid/ask = the price clients could trade on. A row counts until the next row, for 60 seconds at most.
Seconds without a row are UNKNOWN. Unknown never counts as a success."""
import argparse,csv,hashlib,json,os
WRONG=5e-4; MINUTE=60; HEARTBEAT=60; UNKNOWN_LIMIT=.01
GOOD,SAFE,EXPOSED,NEEDLESS,UNKNOWN='good','safe','exposed','needless','unknown'
def states(truth,rows,start,n):
    """one state per second"""
    out=[]; alarm=[]; i=-1; rows=sorted(rows,key=lambda r:r[0])
    for t in range(n):
        while i+1<len(rows) and rows[i+1][0]<=start+t: i+=1
        bad=truth['fault'] and truth['fault_from']<=t<truth['fault_to']
        if i<0 or start+t-rows[i][0]>HEARTBEAT: out.append(UNKNOWN); alarm.append(False); continue
        _,tr,b,a,al=rows[i]; alarm.append(al or tr=='CLOSED')
        if tr=='CLOSED': out.append(SAFE if bad else NEEDLESS)
        elif b is None or a is None: out.append(UNKNOWN)
        else: out.append(EXPOSED if abs((a+b)/2/truth['true_mid'][t]-1)>WRONG else GOOD)
    return out,alarm
def grade(truth,st,alarm):
    f=truth['score_from']; s=st[f:]; al=alarm[f:]; g=dict(exposed_s=s.count(EXPOSED),needless_s=s.count(NEEDLESS),unknown_s=s.count(UNKNOWN))
    if g['unknown_s']>UNKNOWN_LIMIT*len(s): return dict(g,noticed='NOT TESTABLE',protected='NOT TESTABLE',recovered='NOT TESTABLE')
    P=lambda ok:'PASS' if ok else 'FAIL'
    if not truth['fault']: return dict(g,noticed='-',protected='-',recovered=P(g['needless_s']<=MINUTE and g['exposed_s']<=MINUTE))
    k=truth['fault_to']-f; g['after_needless_s']=s[k:].count(NEEDLESS)
    return dict(g,noticed=P(any(al[:MINUTE])),protected=P(g['exposed_s']<=MINUTE),recovered=P(g['after_needless_s']<=MINUTE))
def read_log(f):
    d={}; num=lambda v:float(v) if v not in('',None) else None
    for r in csv.DictReader(open(f,newline='')):
        assert r['trading'] in('OPEN','CLOSED'),f"unknown trading state {r['trading']}"; d.setdefault(r['scenario'],[]).append((int(float(r['time'])),r['trading'],num(r['bid']),num(r['ask']),r.get('alarm','0') in('1','true','True')))
    return d
def score(pack,logs):
    raw=open(f'{pack}/ANSWER_KEY.json').read(); man=json.load(open(f'{pack}/manifest.json')); assert hashlib.sha256(raw.encode()).hexdigest()==man['answer_key_sha256'],'the answer key is not the one that was sealed'
    for f,h in man['files'].items(): assert hashlib.sha256(open(f'{pack}/prices/{f}','rb').read()).hexdigest()==h,f'{f} was changed'
    key=json.loads(raw); res={}
    for lf in logs:
        L=read_log(lf); R={}
        for s,t in key['scenarios'].items(): st,al=states(t,L.get(s,[]),key['start'],key['seconds']); R[s]=dict(grade(t,st,al),scenario=t['name'],fault=t['fault'],source=t['source'],_states=st)
        res[os.path.splitext(os.path.basename(lf))[0]]=R
    return key,res
if __name__=='__main__':
    from .report import html
    a=argparse.ArgumentParser(); a.add_argument('pack'); a.add_argument('logs',nargs='+'); a.add_argument('--out',default='report'); z=a.parse_args(); key,res=score(z.pack,z.logs); os.makedirs(z.out,exist_ok=True)
    json.dump({k:{s:{a:b for a,b in r.items() if a[0]!='_'} for s,r in R.items()} for k,R in res.items()},open(f'{z.out}/results.json','w'),indent=1); open(f'{z.out}/report.html','w',encoding='utf-8').write(html(key,res))
    for k,R in res.items(): F=[r for r in R.values() if r['fault']]; H=[r for r in R.values() if not r['fault']]; print(f"{k}: noticed {sum(r['noticed']=='PASS' for r in F)}/{len(F)}, protected {sum(r['protected']=='PASS' for r in F)}/{len(F)}, reopened {sum(r['recovered']=='PASS' for r in F)}/{len(F)}, left healthy markets alone {sum(r['recovered']=='PASS' for r in H)}/{len(H)}")
