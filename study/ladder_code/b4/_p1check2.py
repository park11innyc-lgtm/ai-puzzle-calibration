import importlib.util,mpmath as mp
spec=importlib.util.spec_from_file_location("w","2021-06-robot-weightlifting.py");w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
mp.mp.dps=30
def H(m,M): return m/(1-(1-m)**2*(1-M))
def Mi(m,M): return (1-m)*M/(1-(1-m)*(1-M)**2)
def L(m,M): return (1-m)*(1-M)
for a in ['0.28680','0.28683','0.286834','0.28684','0.28686','0.2869']:
    a=mp.mpf(a)
    y1=mp.findroot(lambda y: Mi(a,y)-L(a,y), mp.mpf('0.436'))
    y2=mp.findroot(lambda y: H(a,y)-Mi(a,y), mp.mpf('0.436'))
    y3=mp.findroot(lambda y: H(a,y)-L(a,y), mp.mpf('0.436'))
    print(mp.nstr(a,7),'y1',mp.nstr(y1,10),'H at y1-L',mp.nstr(H(a,y1)-L(a,y1),5),'| y2',mp.nstr(y2,10),'L at y2 - H',mp.nstr(L(a,y2)-H(a,y2),5),'| y3',mp.nstr(y3,10),'Mi-H at y3',mp.nstr(Mi(a,y3)-H(a,y3),5))
    print('   v1=(1-a)y1',mp.nstr((1-a)*y1,10),' v2 H-branch',mp.nstr((1-a)**2*y2/(1-(1-a)**2*(1-y2)),10),' v3 L at y3',mp.nstr((1-a)*y3,10),' v3H', mp.nstr((1-a)**2*y3/(1-(1-a)**2*(1-y3)),10))
    b=w.best_p2(float(a),20000); print('   numeric best',b)
