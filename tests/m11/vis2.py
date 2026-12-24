import numpy as np, sys, collections
f=sys.argv[1]; FS=160*144*3
mm=np.memmap(f,dtype=np.uint8,mode='r'); n=len(mm)//FS
n=min(n,int(sys.argv[2]) if len(sys.argv)>2 else n)
get=lambda i: np.asarray(mm[i*FS:(i+1)*FS]).reshape(144,160,3).astype(np.int16)
cnt=collections.Counter(); ev=[]
p=get(0); c=get(1)
for i in range(1,n-1):
    q=get(i+1)
    same_pq=(np.abs(p-q).sum(axis=(1,2))==0)
    d1=(np.abs(c-p).sum(axis=2)>0).sum(axis=1)
    lines=[L for L in range(144) if same_pq[L] and d1[L]>=4]
    if lines and len(lines)<=3:
        for L in lines: cnt[L]+=1
        ev.append((i,lines))
    p,c=c,q
print('frames',n,'blips',sum(cnt.values()),sorted(cnt.items())[:20]); print(ev[:10])
