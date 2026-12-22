"""Exact stationary state of the fuel lattice (3x3 periodic, 2 macromolecules: all 314,928 states) against the
two compiled engines.   python exact_check.py   (solves the master equation again, then runs 24 seeds each)"""
import csv, itertools, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import scipy.sparse as sp
HERE = Path(__file__).resolve().parent
N, V, M, z = 3, 9, 2, 4
P = dict(eps=-1.2, df=.4, passive=.05, eta=2., DB=.1, DI=1., DF=2., DW=2., kex=1.5, mu=3., zt=.8, b0=.5)
KEYS = ('B', 'F', 'W', 'pairs', 'work')
EXACT = dict(B=0.233685, F=2.818367, W=0.292744, pairs=0.016439, work=0.217796)  # what solve() returns
ENGINES = ('local_kmc', 'local_kmc_sparse')


def solve():
    nbr=[[ (x//3)*3+(x%3+1)%3,(x//3)*3+(x%3-1)%3,((x//3+1)%3)*3+x%3,((x//3-1)%3)*3+x%3] for x in range(9)]
    pw=5**np.arange(9)
    al=np.array(list(itertools.product(range(5),repeat=9)),np.int8);al=al[((al==1)|(al==2)).sum(1)==M]
    code=al@pw;o=np.argsort(code);al=al[o];code=code[o];n=len(code);I=np.arange(n)
    nb=np.stack([sum((al[:,y]==2).astype(int) for y in nbr[x]) for x in range(9)],1)
    R,Cc,W=[],[],[];work=np.zeros(n)
    def add(mask,changes,rate,w=0.):
        i=I[mask];c=code[mask].copy()
        for x,t in changes:c+=(t-al[mask,x].astype(int))*pw[x]
        j=np.searchsorted(code,c);assert (code[j]==c).all()
        r=np.broadcast_to(rate,n)[mask];R.append(j);Cc.append(i);W.append(r);work[i]+=r*w
    zF=P['zt']/(1+np.exp(-P['mu']));zW=P['zt']/(1+np.exp(P['mu']));k=P['kex']/N
    for x in range(9):
        a=al[:,x];b=nb[:,x]
        add(a==0,[(x,3)],k*zF,np.log(zF));add(a==0,[(x,4)],k*zW,np.log(zW))
        add(a==3,[(x,0)],k,-np.log(zF));add(a==4,[(x,0)],k,-np.log(zW))
        add(a==1,[(x,2)],P['passive']);add(a==2,[(x,1)],P['passive']*np.exp(P['df']+P['eps']*b))
        for y in nbr[x]:
            e=al[:,y]
            for t,D in ((1,P['DI']),(2,P['DB']*np.exp(P['eps']*b)),(3,P['DF']),(4,P['DW'])):add((a==t)&(e==0),[(x,0),(y,t)],D/z)
            add((a==2)&(e==3),[(x,1),(y,4)],P['eta']*np.exp(P['df']+.5*P['eps']*b)/z)
            add((a==1)&(e==4),[(x,2),(y,3)],P['eta']*np.exp(-.5*P['eps']*b)/z)
    G=sp.csr_matrix((np.concatenate(W),(np.concatenate(R),np.concatenate(Cc))),(n,n));out=np.asarray(G.sum(0)).ravel()
    T=(G+sp.diags(out.max()*1.02-out))/(out.max()*1.02);p=np.full(n,1/n)
    for it in range(20000):
        q=T@p
        if it%50==0 and abs(q-p).sum()<1e-13:break
        p=q
    p/=p.sum();B=(al==2).sum(1);pairs=(nb*(al==2)).sum(1)/2
    ex=dict(B=p@B,F=p@(al==3).sum(1),W=p@(al==4).sum(1),pairs=p@pairs,work=p@work);return ex


def simulate(engine, seeds, T, folder):
    """mean and standard error of the five numbers over the seeds"""
    exe = Path(folder) / engine
    subprocess.run(['g++', '-O3', '-std=c++17', str(HERE / (engine + '.cpp')), '-o', str(exe)], check=True)

    def one(seed):
        with tempfile.TemporaryDirectory(dir=folder) as d:
            subprocess.run([str(exe), '3', '2', str(M), str(T), str(seed)] + [str(P[k]) for k in ('eps', 'df', 'passive', 'eta', 'DB', 'DI', 'DF', 'DW', 'kex')]
                           + ['uniform'] + [str(P[k]) for k in ('mu', 'zt', 'b0')] + [d], check=True, stdout=subprocess.DEVNULL)
            q = list(csv.DictReader(open(d + '/series.csv')))
        q = q[len(q) // 50:]
        rate = (float(q[-1]['work']) - float(q[0]['work'])) / (float(q[-1]['time']) - float(q[0]['time']))
        return [np.mean([float(x[c]) for x in q]) for c in KEYS[:4]] + [rate]
    with ThreadPoolExecutor(4) as ex:
        a = np.array(list(ex.map(one, seeds)))
    return a.mean(0), a.std(0, ddof=1) / len(a) ** .5


if __name__ == '__main__':
    print('exact', solve())
    with tempfile.TemporaryDirectory() as d:
        for e in ENGINES:
            m, s = simulate(e, range(11, 35), 200000, d)
            print(e, dict(zip(KEYS, m.round(5))), 'standard error', s.round(5))
