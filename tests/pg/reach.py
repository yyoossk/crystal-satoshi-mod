import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import *
M=open(sys.argv[1],'rb').read()
G=0x94000
NG=26
def gp(g): return M[G+2*(g-1)]|M[G+2*(g-1)+1]<<8
def hdr(g,n): return fo(0x25,gp(g))+9*(n-1)
cnt={}
for g in range(1,NG+1):
    a=fo(0x25,gp(g)); b=fo(0x25,gp(g+1)) if g<NG else a+9*200
    cnt[g]=(b-a)//9 if b>a else 0
cnt[26]=min(cnt[26],250)
edges={}
for g in range(1,NG+1):
    for n in range(1,cnt[g]+1):
        try:
            a=attrs(M,hdr(g,n)); ev=parse_events(M,a['scbank'],a['events'])
        except Exception: continue
        e=set((w[3],w[4]) for _,w in ev['warps'])
        ao=a['attr_off']; c=a['conn']
        for k in range(bin(c&0xF).count('1')):
            q=ao+12+12*k; e.add((M[q],M[q+1]))
        edges[(g,n)]=e
start=[(14,2)]   # Pewter
seen=set(start); st=list(start)
while st:
    x=st.pop()
    for y in edges.get(x,()):
        if y not in seen and y[0]!=0xFF and y[0]>0: seen.add(y); st.append(y)
for nm in sys.argv[2:]:
    try: k=mapid(nm)
    except Exception: print(nm,'?'); continue
    print('%-26s %s %s'%(nm,k,'REACHED' if k in seen else '-- not reached'))
