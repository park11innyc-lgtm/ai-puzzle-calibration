import numpy as np, mpmath as mp
mp.mp.dps=40
def solve2x2(M):
    # zero-sum, row=pitcher minimizes, col=batter maximizes. M[i][j], i in {ball,strike}, j in {wait,swing}
    # check pure saddle
    best=None
    for i in range(2):
        for j in range(2):
            if M[i][j]==max(M[i]) and M[i][j]==min(M[0][j],M[1][j]): return M[i][j], (1 if i==0 else 0), (1 if j==1 else 0), True
    a,b,c,d=M[0][0],M[0][1],M[1][0],M[1][1]
    den=a-b-c+d
    x=(d-c)/den          # P(ball): batter indifferent
    y=(a-c)/den          # P(swing): pitcher indifferent  ((1-y)a+yb=(1-y)c+yd)
    v=(a*d-b*c)/den
    return v,x,y,False
def game(p):
    V={}; S={}
    for b in range(4,-1,-1):
        for s in range(3,-1,-1):
            if b==4: V[(b,s)]=mp.mpf(1); continue
            if s==3: V[(b,s)]=mp.mpf(0); continue
            A=V[(b+1,s)]; B=V[(b,s+1)]
            M=[[A,B],[B,4*p+(1-p)*B]]
            v,x,y,pure=solve2x2(M); V[(b,s)]=v; S[(b,s)]=(x,y,pure)
    return V,S
def reach(p):
    V,S=game(p); P={(0,0):mp.mpf(1)}
    for b in range(4):
        for s in range(3):
            pr=P.get((b,s),0)
            if (b,s)==(3,2): return pr,S
            x,y,_=S[(b,s)]
            pb=x*(1-y)                     # ball & wait
            ps=1-pb-(1-x)*y*p             # strike increment (HR excluded)
            if b+1<4: P[(b+1,s)]=P.get((b+1,s),0)+pr*pb
            if s+1<3: P[(b,s+1)]=P.get((b,s+1),0)+pr*ps
# scan
ps=np.linspace(0.01,0.99,99); qs=[float(reach(mp.mpf(p))[0]) for p in ps]
i=int(np.argmax(qs)); print("scan max near p",ps[i],qs[i])
_,S=reach(mp.mpf(ps[i])); print("any pure states:",[k for k,v in S.items() if v[2]])
f=lambda p: -reach(p)[0]
popt=mp.findroot(lambda p: mp.diff(lambda t: reach(t)[0],p), mp.mpf(ps[i]))
q=reach(popt)[0]
print("EXACT p*=",mp.nstr(popt,20)," q*=",mp.nstr(q,20))
print("cand 0.2959679934 ; diff",float(q-mp.mpf('0.2959679934')))
# Rung 1 MC at p*, equilibrium strategies
V,S=game(popt); pf=float(popt)
rng=np.random.default_rng(2025); T=10_000_000
b=np.zeros(T,int); s=np.zeros(T,int); alive=np.ones(T,bool); hit32=np.zeros(T,bool)
X=np.zeros((4,3)); Y=np.zeros((4,3))
for (bb,ss),(x,y,_) in S.items(): X[bb,ss]=float(x); Y[bb,ss]=float(y)
while alive.any():
    idx=np.nonzero(alive)[0]
    hit32[idx[(b[idx]==3)&(s[idx]==2)]]=True
    bi,si=b[idx],s[idx]
    ball=rng.random(idx.size)<X[bi,si]; swing=rng.random(idx.size)<Y[bi,si]
    hr=(~ball)&swing&(rng.random(idx.size)<pf)
    bi2=bi+(ball&~swing); si2=si+((~hr)&~(ball&~swing))
    b[idx]=bi2; s[idx]=si2
    done=hr|(bi2==4)|(si2==3); alive[idx[done]]=False
qm=hit32.mean(); print("MC q",qm,"+-",np.sqrt(qm*(1-qm)/T))
