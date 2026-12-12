import mpmath as mp, numpy as np
mp.mp.dps=30
t=(mp.sqrt(5)-1)/2                      # Nash threshold: t^2 = t/2+(1-t)^2/2
assert abs(t**2-(t/2+(1-t)**2/2))<1e-25
# Java (Nash) conditional final CDF given first throw x in [lo,hi]
def J(z,lo,hi):
    L=hi-lo; rethrow=max(0,min(hi,t)-lo); keep=max(0,min(hi,z)-max(lo,t))
    return (rethrow*z+keep)/L
def Jint(lo,hi): return mp.quad(lambda z:J(z,lo,hi),[0,t,lo,hi,1] if lo<hi else [0,1])
def best_s(lo,hi):
    c=Jint(lo,hi)
    f=lambda s:J(s,lo,hi)-c
    a,b=mp.mpf(0),mp.mpf(1)
    if f(a)>=0: return a
    if f(b)<=0: return b
    for _ in range(120):
        m=(a+b)/2
        if f(m)<0: a=m
        else: b=m
    return (a+b)/2
def spears_val_branch(lo,hi,s):   # P(Spears win | x in [lo,hi]) with threshold s
    return s*Jint(lo,hi)+mp.quad(lambda y:J(y,lo,hi),sorted(set([s,t,lo,hi,1]))) - 0 if False else s*Jint(lo,hi)+mp.quad(lambda y:J(y,lo,hi),[s]+[q for q in sorted([t,lo,hi]) if q>s]+[1])
def spears(d):
    s0=best_s(0,d) if d>0 else mp.mpf(0); s1=best_s(d,1)
    v=(d*spears_val_branch(0,d,s0) if d>0 else 0)+(1-d)*spears_val_branch(d,1,s1)
    return v,s0,s1
# coarse grid then golden refine on d
grid=[mp.mpf(i)/200 for i in range(1,200)]
vals=[spears(d)[0] for d in grid]
i=int(np.argmax([float(v) for v in vals])); print('coarse best d',grid[i],vals[i])
a,b=grid[max(i-1,0)],grid[min(i+1,198)]
gr=(mp.sqrt(5)-1)/2
for _ in range(90):
    c=b-gr*(b-a); e=a+gr*(b-a)
    if spears(c)[0]>spears(e)[0]: b=e
    else: a=c
d=(a+b)/2; v,s0,s1=spears(d)
print('d*=',d,' Spears win vs Nash Java=',v,' s0=',s0,' s1=',s1)
# Java best response
H=lambda s,x: s*x+max(0,x-s)
cH=lambda s: s/2+(1-s)**2/2
def javaval(d,s0,s1):
    g0=lambda x:max(H(s0,x),cH(s0)); g1=lambda x:max(H(s1,x),cH(s1))
    # crossing points for breakpoints
    def cross(s): 
        return mp.findroot(lambda x:H(s,x)-cH(s),0.6) 
    bp=lambda lo,hi,qs:[lo]+sorted(q for q in qs if lo<q<hi)+[hi]
    return mp.quad(g0,bp(0,d,[s0,cross(s0)]))+mp.quad(g1,bp(d,1,[s1,cross(s1)])), cross(s0), cross(s1)
jv,k0,k1=javaval(d,s0,s1)
cand=(229-60*mp.sqrt(5))/192
print('EXACT Java BR win=',mp.nstr(jv,15),' keep thresholds',mp.nstr(k0,10),mp.nstr(k1,10),' cand=',mp.nstr(cand,15))
# sensitivity: Java value over range of near-optimal d
for dd in [d-mp.mpf('1e-3'),d+mp.mpf('1e-3')]:
    vv,a0,a1=spears(dd); print(' d',mp.nstr(dd,6),'spears',mp.nstr(vv,12),'java BR',mp.nstr(javaval(dd,a0,a1)[0],12))
# MC: Java best response vs Spears (d,s0,s1)
rng=np.random.default_rng(99); N=20_000_000
D,S0,S1,K0,K1=map(float,(d,s0,s1,k0,k1))
x=rng.random(N); x2=rng.random(N); jf=np.where(x>=np.where(x>D,K1,K0),x,x2)
bit=x>D; S=np.where(bit,S1,S0); y=rng.random(N); y2=rng.random(N); sf=np.where(y>=S,y,y2)
w=(jf>sf).mean(); print('MC Java win',w,'+-',np.sqrt(w*(1-w)/N))
# MC also Spears vs Nash Java
jn=np.where(x>=float(t),x,x2); w2=(sf>jn).mean(); print('MC Spears vs Nash',w2,'+-',np.sqrt(w2*(1-w2)/N))
# --- exact at d=t (optimizer converges to the kink at t). Hand-closed form: s0=1/2, s1=1-t/2, Java keeps x>=7/12 below t, always above t
# total = 7/32 + 21/576 + 5t^2/8 = 49/192 + 5(3-sqrt5)/16 = (229-60 sqrt5)/192
sv=spears(t); jt=javaval(t,sv[1],sv[2])[0]
closed=mp.mpf(49)/192+5*t**2/8
print('at d=t: Spears',mp.nstr(sv[0],20),'s0',mp.nstr(sv[2-1],12),'s1',mp.nstr(sv[2],12),'(1-t/2=',mp.nstr(1-t/2,12),')')
print('EXACT Java BR at d=t numeric',mp.nstr(jt,20),' closed',mp.nstr(closed,20),' cand',mp.nstr(cand,20))
