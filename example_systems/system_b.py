"""Example B. The usual gap is a fixed number that a person has approved (0.08%). Closes when the gap is more than 0.25% from it, when no price came for 30 s, or when the source time stamp is more than 10 s old. Never learns.
Our own teaching example. It does not copy any product.   python system_b.py PACK/prices OUT.csv"""
from system_a import cli
def run(rows):
    main=ref=None; got=stamp=0; out=[]; i=0; t=int(rows[0][0]); end=int(rows[-1][0])
    while t<=end:
        while i<len(rows) and int(rows[i][0])<=t:
            r=rows[i]; i+=1
            if r[2]=='MAIN': main=(float(r[3]),float(r[4])); got=t; stamp=int(r[1])
            else: ref=(float(r[3])+float(r[4]))/2
        alarm=main is None or ref is None or abs((main[0]+main[1])/2/ref-1.0008)>.0025 or t-got>30 or got-stamp>10
        out.append((t,'CLOSED' if alarm else 'OPEN',main[0] if main else '',main[1] if main else '',int(alarm))); t+=1
    return out
if __name__=='__main__': cli(run)
