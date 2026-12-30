"""One-second price grids from the original trade time stamps. Price at second t = last trade before the end of second t. Prices only: no account column is read.
python prep.py dev    -> weekdays of the 72 files already on disk (March to July 2026)
python prep.py judge  -> 3 Aug to 30 Oct 2026; refuses to run before FROZEN.txt exists"""
import sys,os,glob,zipfile,duckdb,numpy as np,pandas as pd
BN=os.environ.get('BN','data/binance/'); HL=os.environ.get('HL','data/reference/gold_{}.parquet'); LAST=pd.Timestamp('2026-10-30')
def second_grid(ms,p,a):
    """last trade price at the end of each second and seconds since that trade"""
    t=a+1000*np.arange(1,86401)-1; i=np.searchsorted(ms,t,'right')-1; ok=i>=0; q=np.where(ok,p[np.maximum(i,0)],np.nan); return q,np.where(ok,(t-ms[np.maximum(i,0)])//1000,1e9)
def month(m):
    z=zipfile.ZipFile(f'{BN}XAUUSDT-aggTrades-{m}.zip'); L=[]
    for k in pd.read_csv(z.open(z.namelist()[0]),chunksize=3_000_000,usecols=[1,5],dtype=str,header=None):
        if not k.iloc[0,0].replace('.','').isdigit(): k=k.iloc[1:]
        L.append(pd.DataFrame({'ms':k[5].astype('int64').values,'p':k[1].astype('float64').values}))
    x=pd.concat(L); x=x[~((x.ms.diff()==0)&(x.p.diff()==0))]; assert x.ms.is_monotonic_increasing; return x.ms.values,x.p.values
def run(days,out):
    c=duckdb.connect(); c.execute("set timezone='UTC'"); cur=None
    for d in days:
        assert d<=LAST
        if not os.path.exists(HL.format(d.date())): print(d.date(),'has no reference file, left out'); continue
        m=d.strftime('%Y-%m')
        if m!=cur: ms,p=month(m); cur=m
        a=int(d.value//10**6); s=slice(*np.searchsorted(ms,[a,a+86400000])); p1,a1=second_grid(ms[s],p[s],a)
        h=c.execute(f"select epoch_ms(\"timestamp\") ms,price::double p from read_parquet('{HL.format(d.date())}') where coin='xyz:GOLD' order by rn").df(); assert h.ms.is_monotonic_increasing; p2,a2=second_grid(h.ms.values,h.p.values,a)
        np.savez_compressed(f'{out}/{d.date()}.npz',p1=p1,a1=a1.astype('float32'),p2=p2,a2=a2.astype('float32'))
    print(len(days),'days',days[0].date(),days[-1].date())
if __name__=='__main__':
    if sys.argv[1]=='dev': ds=[pd.Timestamp(os.path.basename(f)[-18:-8]) for f in sorted(glob.glob(HL.format('*')))]; ds=[d for d in ds if d.dayofweek<5]; os.makedirs('grid/dev',exist_ok=True); run(ds,'grid/dev')
    else: assert os.path.exists('FROZEN.txt'),'plan is not frozen'; os.makedirs('grid/judge',exist_ok=True); run(list(pd.bdate_range('2026-08-03','2026-10-30')),'grid/judge')
