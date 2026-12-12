import importlib.util,sys,numpy as np
spec=importlib.util.spec_from_file_location("w","2021-06-robot-weightlifting.py");w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
for a in [0.2868,0.2869]:
    b=w.best_p2(a,20000); y=b[2]
    print(a,b, w.p1vals(a,y), w.p1vals(a,y-1e-7), w.p1vals(a,y+1e-7))
