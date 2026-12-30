"""The judge months, once. Checks the lock first, then builds the grid, scores and tests the written predictions."""
import hashlib,os,subprocess,sys
for l in open('FROZEN.txt'):
    if l[:1]=='#' or not l.strip(): continue
    h,f=l.split(); assert hashlib.sha256(open(f,'rb').read()).hexdigest()==h,f'{f} was changed after the freeze'
assert not os.path.exists('out/judge_injected.csv'),'the judge months were already scored'
for c in(['prep.py','judge'],['bench.py','judge'],['predictions.py','judge']): subprocess.run([sys.executable,*c],check=True)
