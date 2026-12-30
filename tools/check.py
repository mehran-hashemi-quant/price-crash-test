"""Recounts the numbers of the README from the files in this repository."""
import csv,hashlib,json,os,sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); bad=0
def eq(name,got,want,tol=.051):
    global bad; ok=abs(got-want)<=tol if isinstance(want,float) else got==want; bad+=not ok; print('ok  ' if ok else 'DIFF',f'{name:78}',round(got,3) if isinstance(got,float) else got,'' if ok else f'(README: {want})')
rows=lambda f:list(csv.DictReader(open('research/out/'+f))); mean=lambda v:sum(v)/len(v)
JUMP={'off by 1.1%','off by 2.6%','-36% (roll error)','-67% (wrong level)','+500% (index error)'}; LEARN=['second feed','two-stage','lasting difference']
I=[r for r in rows('judge_injected.csv') if r['check']!='-' and 'ours' not in r['shape']]; T=lambda r:r['caught']=='True'
def caught(c,shapes=None):
    s=sorted({r['shape'] for r in I} if shapes is None else shapes); return mean([100*mean([T(r) for r in I if r['shape']==x and r['check']==c]) for x in s])
eq('faults in the locked test',len({r['shape'] for r in I}),12)
for c,w in {'jump limit':56.,'jump + confirmation':8.,'no-update timer':8.,'second feed':65.,'two-stage':66.,'lasting difference':67.,'plain gap':69.,'timer + second feed + plain gap':81.}.items(): eq(f'{c}: faults held, %',caught(c),w,.51)
J=[r for r in I if r['shape'] in JUMP and r['check']=='jump + confirmation']; eq('jump + confirmation, five jump faults: alarm, %',100*mean([r['seconds_to_alarm']!='' and float(r['seconds_to_alarm'])<=60 for r in J]),100.); eq('jump + confirmation, five jump faults: held, %',100*mean([T(r) for r in J]),0.)
for tag,a,b in(('',29.9,30.0),('_reset5min',54.9,5.1)):
    L=rows(f'judge_long{tag}.csv'); m=lambda cs,k:mean([float(r[k]) for r in L if r['shape'] in JUMP and r['check'] in cs])
    eq(f'one hour, checks that learn{tag}: wrong price tradable, min',m(LEARN,'tradable_min'),a,.06); eq(f'one hour, checks that learn{tag}: right price blocked after, min',m(LEARN,'blocked_after_min'),b,.06)
    if not tag: eq('one hour, plain gap: wrong price tradable, seconds',60*m(['plain gap'],'tradable_min'),1.,.51); eq('one hour, plain gap: right price blocked after, seconds',60*m(['plain gap'],'blocked_after_min'),8.,.51)
eq('old rounding error: best check that learns, %',max(caught(c,['rounded, for months']) for c in LEARN),14.,.51); eq('old rounding error: plain gap, %',caught('plain gap',['rounded, for months']),83.,.51)
eq('late prices: best of all checks, %',max(caught(c,['60 s late','15 s late']) for c in {r['check'] for r in I}),0.); eq('plain gap, error of 0.33%: held, %',caught('plain gap',['off by 0.33%']),63.,.51)
H=rows('judge_healthy.csv'); stop=lambda c:100*sum(int(r['stopped']) for r in H if r['check']==c)/sum(int(r['seconds']) for r in H if r['check']==c)
eq('days in the locked test',len({r['day'] for r in H}),65); eq('plain gap: right price stopped, %',stop('plain gap'),.081,.0006); eq('highest of all checks: right price stopped, %',max(stop(c) for c in {r['check'] for r in H}),.082,.0006)
p=sorted((int(r['stopped']) for r in H if r['check']=='plain gap'),reverse=True); eq('plain gap: share of these stops on two days, %',100*sum(p[:2])/sum(p),91.,.51)
D=json.load(open('example_report/results.json')); n=lambda k,q,f=True:sum(r[q]=='PASS' for r in D[k].values() if r['fault']==f)
eq('example A: noticed, held, reopened, healthy',(n('System_A','noticed'),n('System_A','protected'),n('System_A','recovered'),n('System_A','recovered',False)),(8,1,4,3)); eq('example B: noticed, held, reopened, healthy',(n('System_B','noticed'),n('System_B','protected'),n('System_B','recovered'),n('System_B','recovered',False)),(10,10,13,3))
for l in open('research/FROZEN.txt'):
    if l.strip() and l[0]!='#': h,f=l.split(); eq(f'locked file unchanged: {f}',hashlib.sha256(open(f'research/{f}','rb').read().replace(b'\r\n',b'\n')).hexdigest()==h,True)
print('ALL NUMBERS AGREE' if not bad else f'{bad} DIFFERENCES'); sys.exit(1 if bad else 0)
