import numpy as np
def run_process(bids, rng):
    """bids: (T,R,N). Greedy: highest bid among unfilled races / unwon robots wins; uniform random tie-break. Returns won mask (T,R)."""
    T,R,N=bids.shape
    key=bids + rng.random((T,R,N))*1e-9
    won=np.zeros((T,R),bool); filled=np.zeros((T,N),bool)
    idx=np.arange(T)
    for _ in range(N):
        k=np.where(won[:,:,None]|filled[:,None,:], -np.inf, key).reshape(T,R*N)
        a=k.argmax(axis=1); r=a//N; c=a%N
        won[idx,r]=True; filled[idx,c]=True
    return won
