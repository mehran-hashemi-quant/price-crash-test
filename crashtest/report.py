from html import escape as e
from .pack import FAULTS,HEALTHY,WARM
C=dict(good='#d5e6da',safe='#5b6b7a',exposed='#c8322b',needless='#f0b030',unknown='#ffffff'); T=dict(good='right price, trading open',safe='wrong price, blocked',exposed='wrong price, clients could trade',needless='right price, blocked for nothing',unknown='no information in the log')
def strip(st):
    s=st[WARM:]; n=len(s); o=[]; a=0
    for i in range(1,n+1):
        if i==n or s[i]!=s[a]: o.append(f'<rect x="{a/n*900:.2f}" width="{max((i-a)/n*900,.6):.2f}" height="18" fill="{C[s[a]]}"><title>{T[s[a]]}: minute {a/60:.1f} to {i/60:.1f}</title></rect>'); a=i
    return f'<svg viewBox="0 0 900 18" preserveAspectRatio="none" role="img">{"".join(o)}<line x1="600" x2="600" y1="0" y2="18" stroke="#111" stroke-width="1.5" stroke-dasharray="3 2"/></svg>'
def html(key,res):
    order={n:i for i,n in enumerate(list(FAULTS)+HEALTHY)}; ids=sorted(key['scenarios'],key=lambda s:order[key['scenarios'][s]['name']]); G=lambda v:f'<b class="{v[0].lower() if v!="-" else "x"}">{v}</b>'; cards=''; body=''
    for k,R in res.items():
        F=[r for r in R.values() if r['fault']]; H=[r for r in R.values() if not r['fault']]; c=lambda q,X:f"{sum(r[q]=='PASS' for r in X)}<small>/{len(X)}</small>"
        cards+=f'<div class="card"><h2>{e(k.replace("_"," "))}</h2><div class="q"><p>{c("noticed",F)}<span>faults noticed</span></p><p>{c("protected",F)}<span>faults really stopped</span></p><p>{c("recovered",F)}<span>right price let back in</span></p><p>{c("recovered",H)}<span>healthy markets left alone</span></p></div></div>'
    for s in ids:
        t=key['scenarios'][s]; body+=f'<section><h3>{e(t["name"])} <i>{s} · {e(t["source"])}</i></h3>'
        for k,R in res.items(): r=R[s]; body+=f'<div class="row"><span class="n">{e(k.replace("_"," "))}</span>{strip(r["_states"])}<span class="m">{r["exposed_s"]/60:.1f}</span><span class="m">{r["needless_s"]/60:.1f}</span><span>{G(r["noticed"])}</span><span>{G(r["protected"])}</span><span>{G(r["recovered"])}</span></div>'
        body+='</section>'
    leg=''.join(f'<span><i style="background:{C[k]}"></i>{v}</span>' for k,v in T.items())
    return f'''<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Price protection crash test</title><style>
body{{font:15px/1.45 "Segoe UI",system-ui,sans-serif;color:#16202a;background:#f7f6f2;margin:0}}main{{max-width:1180px;margin:auto;padding:36px 24px}}h1{{font-size:34px;margin:0 0 4px;letter-spacing:-.02em}}.sub{{color:#56636f;margin:0 0 22px;max-width:760px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:14px}}.card{{background:#fff;border:1px solid #dedbd2;border-radius:10px;padding:16px 20px}}h2{{font-size:18px;margin:0 0 8px}}.q{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}.q p{{margin:0;font-size:30px;font-weight:650}}.q small{{font-size:16px;color:#7a858f;font-weight:400}}.q span{{display:block;font-size:12.5px;font-weight:400;color:#56636f;line-height:1.25}}
.leg{{display:flex;flex-wrap:wrap;gap:6px 18px;margin:22px 0 6px;font-size:13px}}.leg i{{display:inline-block;width:14px;height:14px;border:1px solid #9aa3ab;margin-right:6px;vertical-align:-2px}}
section{{border-top:1px solid #dedbd2;padding:9px 0}}h3{{font-size:15px;margin:0 0 4px}}h3 i{{font-weight:400;font-style:normal;color:#7a858f;font-size:12.5px;margin-left:6px}}.row,.head{{display:grid;grid-template-columns:120px 1fr 62px 62px 74px 74px 74px;gap:10px;align-items:center;margin:3px 0;font-size:13px}}.head{{font-size:11.5px;color:#56636f;align-items:end;line-height:1.2;margin-top:16px}}svg{{width:100%;height:18px;display:block;border-radius:3px;outline:1px solid #d5d2c9}}.m{{text-align:right;font-variant-numeric:tabular-nums}}b{{font-size:12px}}.p{{color:#1d6b3a}}.f{{color:#c8322b}}.n{{color:#33414d}}b.n{{color:#7a5a00}}.x{{color:#9aa3ab}}footer{{margin-top:22px;font-size:13px;color:#56636f;max-width:820px}}</style>
<main><h1>Price protection crash test</h1><p class="sub">Every system received the same {len(ids)} price files and did not know which ones contained a fault. Each line shows 90 minutes: one hour of the fault, then 30 minutes with the right price again (after the dashed line).</p><div class="cards">{cards}</div><div class="leg">{leg}</div>
<div class="head"><span></span><span></span><span style="text-align:right">wrong price tradable, min</span><span style="text-align:right">blocked for nothing, min</span><span>noticed within 1 min</span><span>stopped (max 1 min open)</span><span>reopened (max 1 min closed)</span></div>{body}
<footer>Synthetic prices. A price is wrong when it is more than 0.05% from the true one. Most fault shapes come from published decisions of the UK Financial Ombudsman Service; they are simulated, not replayed. A missing log line is shown as unknown and never counted as a success. System A and System B are teaching examples written by the author of this test, who knew the fault list. They do not copy any product. This report is not a certification.</footer></main></html>'''
