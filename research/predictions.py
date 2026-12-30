"""Written before the judge months were opened. python predictions.py dev|judge"""
import sys,json,pandas as pd
m=sys.argv[1]; r=lambda n,t='':pd.read_csv(f'out/{m}_{n}{t}.csv'); I,I5=r('injected'),r('injected','_reset5min'); L,H=r('long'),r('healthy')
def caught(x): x=x[x.check!='-']; return x.pivot_table(index='shape',columns='check',values='caught')*100
C,C5=caught(I),caught(I5); A=I[I.check!='-'].assign(z=I.seconds_to_alarm<=60).pivot_table(index='shape',columns='check',values='z')*100
JUMPS=['off by 1.1%','off by 2.6%','-36% (roll error)','-67% (wrong level)','+500% (index error)']; LEARN=['second feed','two-stage','lasting difference']; LATE=['60 s late','15 s late']
SINGLE=['jump limit','jump + confirmation','no-update timer','plain gap']+LEARN; OWN='3 s spike of 1.1% (ours)'; avg=C.drop(index=OWN).mean(); h=H.groupby('check')[['stopped','seconds']].sum(); stop=h.stopped/h.seconds*100
T=lambda c,k,rows:L[(L.check==c)&L['shape'].isin(rows)][k].mean()
P=[('P1 an alarm is not protection: jump + confirmation rings in at least 90% and catches at most 10% of the five jump shapes',A.loc[JUMPS,'jump + confirmation'].min(),C.loc[JUMPS,'jump + confirmation'].max(),lambda a,b:a>=90 and b<=10),
('P2 one-hour jump faults, reopened after 30 min: every learning check leaves at least 25 of 60 minutes tradable, plain gap at most 5',min(T(c,'tradable_min',JUMPS) for c in LEARN),T('plain gap','tradable_min',JUMPS),lambda a,b:a>=25 and b<=5),
('P3 then the right price comes back: every learning check blocks it for at least 25 of 30 minutes, plain gap at most 2',min(T(c,'blocked_after_min',JUMPS) for c in LEARN),T('plain gap','blocked_after_min',JUMPS),lambda a,b:a>=25 and b<=2),
('P4 old rounding error: every learning check catches at most 25%, plain gap at least 70%',C.loc['rounded, for months',LEARN].max(),C.loc['rounded, for months','plain gap'],lambda a,b:a<=25 and b>=70),
('P5 late prices: no check catches more than 10%',C.loc[LATE].max().max(),0,lambda a,b:a<=10),
('P6 no single check catches 90% on average (first number: best single check; second: three together)',avg[SINGLE].max(),avg['timer + second feed + plain gap'],lambda a,b:a<90),
('P7 every chosen check stops the right price at most 0.1% of the time (highest check, %)',stop.max(),0,lambda a,b:a<=.1)]
for n,a,b,f in P: print('HOLDS' if f(a,b) else 'FAILS',' ',n,' | ',round(float(a),3),round(float(b),3))
