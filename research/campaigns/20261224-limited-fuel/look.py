"""look.py DIR : per ring: soap swing, food per soap, timing of intake and waste (phase at the ring's own main period), hole side"""
import json,glob,sys,numpy as np
for f in sorted(glob.glob(sys.argv[1]+'/*.json')):
    d=json.load(open(f))
    for x in d['rings']:
        L=np.array(x['log'])
        if len(L)<20: print(d['case'],x['fate'],x['t'],'short');continue
        s=L[:,0]; n=len(s); t=np.arange(n); w=np.hanning(n); F=lambda y:np.fft.rfft((y-np.polyval(np.polyfit(t,y,1),t))*w,8*n); fr=np.fft.rfftfreq(8*n,4); ok=(fr>1/80)&(fr<1/16); k=np.where(ok)[0][abs(F(L[:,4]))[ok].argmax()]; ph=lambda y:np.angle(F(y)[k]); amp=lambda y:2*abs(F(y)[k])/w.sum()/y.mean(); lag=lambda y,z:((ph(z)-ph(y)+np.pi)%(2*np.pi)-np.pi)/(2*np.pi)
        print(d['case'],x['fate'],x['t'],'period %.0f'%(1/fr[k]),'swing%% %.2f'%(100*amp(s)),'per soap A %.3f B %.3f W %.3f'%tuple(L[:,3:6].mean(0)/s.mean()),'swing A %.2f B %.2f W %.2f'%tuple(amp(L[:,j]) for j in (3,4,5)),'phase W-B %.2f W-A %.2f soap-B %.2f'%(lag(L[:,4],L[:,5]),lag(L[:,3],L[:,5]),lag(L[:,4],s)),'hole cells %.2f'%L[:,2].mean(),'share A B W',L[:,6:9].mean(0).round(3),'place A-W',np.round(np.linalg.norm((L[:,9:12]-L[:,15:18]).mean(0)),2))
