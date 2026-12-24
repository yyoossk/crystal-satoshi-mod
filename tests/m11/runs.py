import sys
fr={}
for ln in open(sys.argv[1]):
    p=ln.split()
    if p[0]=='L' and p[2]=='60': fr[int(p[1])]=p[8]
runs=[];cur=None;n=0
for f in sorted(fr):
    v=fr[f]
    if v in('42','43'):
        if cur==v: n+=1
        else:
            if cur: runs.append((cur,n))
            cur=v;n=1
    else:
        if cur: runs.append((cur,n)); cur=None; n=0
if cur: runs.append((cur,n))
print(runs)
