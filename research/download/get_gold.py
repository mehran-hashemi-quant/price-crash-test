"""Real Crash or Bad Price? - judge months. Reads ONLY time and price of xyz:GOLD from the public archive
Hydromancer/hyperliquid-reservoir (CC BY 4.0, https://hydromancer.xyz). No account column, no key, nothing is uploaded.
python get_gold.py test -> one known day (2026-05-05)      python get_gold.py all -> weekdays 3 Aug to 30 Oct 2026. Safe to stop and start again."""
import sys,os,time,csv,hashlib,datetime as dt
import duckdb
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); OUT=os.path.join(ROOT,'raw'); os.makedirs(OUT,exist_ok=True)
SRC=os.environ.get('RCB_SRC','hf://datasets/Hydromancer/hyperliquid-reservoir/fills_perp/xyz')
FIRST,LAST=dt.date(2026,8,3),dt.date(2026,10,30); TEST=dt.date(2026,5,5); EXPECT=(30372, 138457428.6)
def con():
    c=duckdb.connect(); c.execute("set timezone='UTC'"); c.execute('set enable_progress_bar=false')
    if SRC.startswith('hf:'): c.execute('install httpfs'); c.execute('load httpfs'); c.execute('set http_timeout=120'); c.execute('set http_retries=8')
    return c
def one(d):
    assert d==TEST or FIRST<=d<=LAST,f'{d} is outside the allowed period'
    f=os.path.join(OUT,f'gold_{d}.parquet'); p=f+'.part'
    if os.path.exists(f): print(d,'already here'); return f
    for k in range(1,6):
        try:
            if os.path.exists(p): os.remove(p)
            t=time.time(); c=con()
            c.execute(f"copy (select coin,\"timestamp\",price,file_row_number rn from read_parquet('{SRC}/fills_perp_xyz_{d}.parquet',file_row_number=true) where coin='xyz:GOLD' order by rn) to '{p.replace(chr(39),chr(39)*2)}' (format parquet,compression zstd)")
            n=c.execute(f"select count(*) from read_parquet('{p}')").fetchone()[0]; c.close(); assert n>0,'empty file'
            os.replace(p,f); h=hashlib.sha256(open(f,'rb').read()).hexdigest(); log=os.path.join(OUT,'download_log.csv'); new=not os.path.exists(log)
            with open(log,'a',newline='') as g:
                w=csv.writer(g); new and w.writerow(['day','rows','bytes','sha256','seconds','utc']); w.writerow([d,n,os.path.getsize(f),h,round(time.time()-t),dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')])
            print(d,f'{n:,} rows',f'{os.path.getsize(f)/1e6:.1f} MB',f'{time.time()-t:.0f} s',flush=True); return f
        except Exception as e: print(d,f'try {k} failed:',str(e)[:300],flush=True); time.sleep(10*k)
if __name__=='__main__':
    if (sys.argv[1:] or ['test'])[0]=='test':
        f=one(TEST); r=con().execute(f"select count(*),round(sum(price::double),2) from read_parquet('{f}')").fetchone() if f else (0,0)
        ok=r[0]==EXPECT[0] and abs(r[1]-EXPECT[1])<1; print('found',r,'expected',EXPECT); print('TEST PASSED' if ok else 'TEST FAILED'); sys.exit(0 if ok else 1)
    if not os.path.exists(os.path.join(ROOT,'plan','FROZEN.txt')): sys.exit('The plan is not frozen yet.')
    days=[FIRST+dt.timedelta(i) for i in range((LAST-FIRST).days+1)]; days=[d for d in days if d.weekday()<5]; bad=[str(d) for d in days if not one(d)]
    print(f'{len(days)-len(bad)} of {len(days)} days are complete.'); print('ALL DONE' if not bad else 'NOT DONE YET, run it again. Missing: '+' '.join(bad))
