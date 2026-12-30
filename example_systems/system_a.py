"""Example A. Learns the usual gap between the two feeds, closes when the gap changes by 0.25%, reopens after 30 minutes and takes the new gap as usual. Also closes after 30 s without a price.
Our own teaching example. It does not copy any product.   python system_a.py PACK/prices OUT.csv"""
import csv,glob,os,sys
from statistics import median
def run(rows):
    main=ref=None; got=0; hist=[]; usual=None; since=None; out=[]; i=0; t=int(rows[0][0]); end=int(rows[-1][0])
    while t<=end:
        while i<len(rows) and int(rows[i][0])<=t:
            r=rows[i]; i+=1
            if r[2]=='MAIN': main=(float(r[3]),float(r[4])); got=t
            else: ref=(float(r[3])+float(r[4]))/2
        gap=(main[0]+main[1])/2/ref if main and ref else None; alarm=False
        if gap is not None:
            if usual is None: usual=gap
            alarm=abs(gap-usual)>.0025
            if alarm:
                since=t if since is None else since
                if t-since>1800: usual=gap; hist=[gap]; since=None; alarm=False
            else: since=None; hist=(hist+[gap])[-600:]; usual=median(hist) if t%10==0 else usual
        old=t-got>30; out.append((t,'CLOSED' if alarm or old or main is None else 'OPEN',main[0] if main else '',main[1] if main else '',int(alarm or old))); t+=1
    return out
def cli(run):
    with open(sys.argv[2],'w',newline='') as g:
        w=csv.writer(g,lineterminator='\n'); w.writerow(['scenario','time','trading','bid','ask','alarm'])
        for f in sorted(glob.glob(sys.argv[1]+'/S*.csv')):
            for r in run(list(csv.reader(open(f)))[1:]): w.writerow([os.path.basename(f)[:-4],*r])
if __name__=='__main__': cli(run)
