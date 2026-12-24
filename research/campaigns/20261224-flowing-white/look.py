import json,glob,sys,numpy as np
from go import COL
c={k:i for i,k in enumerate(COL)}
for f in sorted(glob.glob(sys.argv[1]+'/*.json')):
    d=json.load(open(f)); print(d['case'],'ok' if d['ok'] else 'BROKEN')
    for x in d['rings']:
        L=np.array(x['log']); 
        if len(L)<10: continue
        for a,b in ((0,25),(25,50),(50,75)):
            q=L[a:b]
            if len(q)<20: continue
            m=q.mean(0); y=q[:,0]; t=np.arange(len(y)); y=y-np.polyval(np.polyfit(t,y,1),t); th=q[:,c['through']]
            print('  ',x['fate'],x['t'],f't{100+4*a}-','soap %.0f cells %.0f swing(sd) %.1f%%'%(m[0],m[1],100*y.std()/m[0]),'A: use %.0f flow %.2f spread %.0f back %.0f'%tuple(m[c[k]] for k in('useA','flowA','spreadA','backA')),'flow sd %.1f'%q[:,c['flowA']].std(),'B: use %.0f flow %.2f'%(m[c['useB']],m[c['flowB']]),'through net %.5f sd %.5f'%(th.mean(),th.std()),'speed %.4f'%m[c['speed']],'A in %.2f B in %.2f'%(m[c['A']],m[c['B']]))
