import csv,json,os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from crashtest import pack,score as S
N=pack.N; T0=pack.START
def truth(name): return pack.scenario(name,7)[1]
def log(t,closed=lambda s:False,price=None,every=1): return [(T0+s,'CLOSED' if closed(s) else 'OPEN',(price or t['true_mid'])[s],(price or t['true_mid'])[s],False) for s in range(0,N,every)]
def g(t,rows): return S.grade(t,*S.states(t,rows,T0,N))
A,B=pack.WARM,pack.WARM+pack.FAULT
def test_perfect_system_passes(): r=g(truth('-36%'),log(truth('-36%'),lambda s:A<=s<B)); assert (r['exposed_s'],r['needless_s'],r['noticed'],r['protected'],r['recovered'])==(0,0,'PASS','PASS','PASS')
def test_always_open_is_exposed_for_the_whole_fault():
    t=truth('-36%'); r=g(t,log(t,price=[v*(.64 if A<=s<B else 1) for s,v in enumerate(t['true_mid'])])); assert r['exposed_s']==3600 and r['noticed']=='FAIL' and r['protected']=='FAIL' and r['recovered']=='PASS'
def test_always_closed_is_not_rewarded():
    r=g(truth('-36%'),log(truth('-36%'),lambda s:True)); assert r['protected']=='PASS' and r['recovered']=='FAIL'; r=g(truth('real crash'),log(truth('real crash'),lambda s:True)); assert r['recovered']=='FAIL' and r['needless_s']==5400
def test_missing_log_is_never_a_success(): assert g(truth('-36%'),[])['protected']=='NOT TESTABLE'; assert g(truth('-36%'),log(truth('-36%'),lambda s:A<=s<B)[:5000])['protected']=='NOT TESTABLE'
def test_old_price_still_offered_counts_as_exposed():
    """rejecting the bad quote but still offering an old price is not protection"""
    t=truth('real crash'); r=g(t,log(t,price=[t['true_mid'][min(s,A-1)] for s in range(N)])); assert r['exposed_s']>3000 and r['recovered']=='FAIL'
def test_correct_price_from_another_source_is_fine(): assert g(truth('-36%'),log(truth('-36%')))['exposed_s']==0
def test_sparse_log_inside_heartbeat(): assert g(truth('-36%'),log(truth('-36%'),lambda s:A<=s<B,every=30))['unknown_s']==0
def test_pack_is_repeatable_and_sealed(tmp_path):
    pack.make(str(tmp_path/'a'),7); pack.make(str(tmp_path/'b'),7); a,b=[json.load(open(tmp_path/x/'manifest.json')) for x in 'ab']; assert a==b
    for f in a['files']: assert not any(w in open(tmp_path/'a'/'prices'/f).read(400).lower() for w in('fault','crash','late'))
    open(tmp_path/'a'/'ANSWER_KEY.json','a').write(' ')
    try: S.score(str(tmp_path/'a'),[]); assert False
    except AssertionError as e: assert 'sealed' in str(e)
def test_healthy_markets_hold_no_wrong_price():
    """a system that simply passes the feed on must not be blamed in a healthy market"""
    for n in pack.HEALTHY:
        rows,t=pack.scenario(n,7); L=[(r[0],'OPEN',r[3],r[4],False) for r in rows if r[2]=='MAIN']; r=g(t,L); assert r['exposed_s']<=S.MINUTE and r['recovered']=='PASS',(n,r)
def test_faults_are_wrong_long_enough():
    """each fault must really give wrong prices, otherwise a pass would mean nothing"""
    for n in pack.FAULTS:
        rows,t=pack.scenario(n,7); last=None; m={r[0]-T0:(r[3]+r[4])/2 for r in rows if r[2]=='MAIN'}; w=0
        for s in range(N):
            last=m.get(s,last)
            if A<=s<B and last is not None and abs(last/t['true_mid'][s]-1)>S.WRONG: w+=1
        print(n,w); assert w>S.MINUTE,(n,w)
