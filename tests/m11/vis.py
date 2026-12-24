import numpy as np, sys, collections
f=sys.argv[1]
a=np.fromfile(f,dtype=np.uint8); n=len(a)//(160*144*3); a=a[:n*160*144*3].reshape(n,144,160,3).astype(np.int16)
cnt=collections.Counter(); frames=[]
for i in range(1,n-1):
    p,c,q=a[i-1],a[i],a[i+1]
    same_pq=(np.abs(p-q).sum(axis=(1,2))==0)
    d1=(np.abs(c-p).sum(axis=2)>0).sum(axis=1)   # pixels per line differing
    lines=[L for L in range(144) if same_pq[L] and d1[L]>=4]
    # isolated: the neighbouring lines are not changed (a single-line blip) 
    iso=[L for L in lines if (L-1<0 or d1[L-1]==0) or (L+1>143 or d1[L+1]==0)]
    if lines and len(lines)<=3:
        for L in lines: cnt[L]+=1
        frames.append((i,lines))
print('frames',n,'one-frame line blips',sum(cnt.values()),sorted(cnt.items()))
print(frames[:15])
