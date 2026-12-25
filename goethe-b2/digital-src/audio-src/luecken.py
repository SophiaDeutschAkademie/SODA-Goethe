"""Ungewöhnliches zwischen den Wörtern: lange Pausen mitten im Satz und Laute, zu denen kein Wort gehört (Lachen, Räuspern, Dehnung)."""
import json, sys, numpy as np
from hoer import lies, rahmen, SR, silben
S={s['id']:s for s in json.load(open('segmente.json'))}; M=json.load(open('messung.json'))
for k in (sys.argv[1:] or [i for i in S if i in M]):
    x=lies(f'roh/{k}.mp3'); e,_=rahmen(x,10); p95=np.percentile(e,95); leise=e<p95-34; q=M[k]; W=[w for w in q['woerter'] if w[1] is not None]; out=[]
    # lange Stille
    i=0; enden=[c for _,c,_ in q['satz']]+q['bis']
    while i<len(e):
        if leise[i]:
            j=i
            while j<len(e) and leise[j]: j+=1
            if j-i>=62 and i>5 and j<len(e)-5 and min(abs(i/100-t) for t in enden)>0.35: out.append(f'Pause {(j-i)/100:.2f} s bei {i/100:.1f}')
            i=j
        i+=1
    # Laut ohne Wort: vom Wortanfang bis zum nächsten Wortanfang deutlich länger, als die Silben brauchen
    for a,b in zip(W,W[1:]):
        d=b[1]-a[1]; n=silben(a[0]); seg=~leise[int(a[1]*100):int(b[1]*100)]; laut=seg.sum()/100
        if laut>0.34*n+0.62: out.append(f'„{a[0]}“ {laut:.2f} s laut ({n} Silben) bei {a[1]:.1f}')
    a0=(~leise[:int(max(0,W[0][1])*100)]).sum()/100
    if a0>0.35: out.append(f'{a0:.2f} s Laut vor dem ersten Wort')
    e0=(~leise[int((W[-1][1]+0.08)*100):]).sum()/100
    if e0>0.34*silben(W[-1][0])+0.55: out.append(f'{e0:.2f} s Laut nach dem letzten Wort „{W[-1][0]}“')
    if out: print(k,'·',' | '.join(out))
