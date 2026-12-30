import sys; sys.path.insert(0,'/home/claude/w/tools')
src=open('/tmp/pg/reach2.py').read().split("for nm in sys.argv[2:]")[0]
sys.argv=[sys.argv[0],'/tmp/pg/t145.gbc']; exec(src)
GL=[('Daisy',0x1F,0x7980),('GC coins',0x1A,0x6FC7),('Bill grandpa',0x1C,0x691E),('Roof Curse',0x1A,0x6BBA),('PowerPlant mgr',0x1C,0x64A2),('PowerPlant trade',0x1C,0x6578),
('Route2 Nugget',0x1E,0x727E),('CleanseTag',0x16,0x7EDA),('Silph UpGrade',0x16,0x774A),('Verm HPUp',0x27,0x6EC7),('Verm Snorlax',0x27,0x6EA3),
('Virid DreamEater',0x27,0x5F75),('Virid gramps',0x27,0x5F61),('PewterPC Chris',0x26,0x7E3C),('Route14 Kim',0x28,0x64A1),('Fan chairman',0x1D,0x59BA),('Fan doll',0x1D,0x59F5),('Fan receptionist',0x1D,0x59F2),('Route25 Nugget',0x26,0x75D6),('Cafe',0x1A,0x7AC1)]
objs={}
for (g,n) in edges:
    a=attrs(M,hdr(g,n)); sb=a['scbank']
    try: ev=parse_events(M,sb,a['events'])
    except Exception: continue
    for i,(_,o) in enumerate(ev['objs']):
        p=o[9]|o[10]<<8; objs.setdefault((sb,p),[]).append(((g,n),i+1,(o[2]-4,o[1]-4),(g,n) in seen))
        so=fo(sb,p) if 0x4000<=p<0x8000 else None
        if so and M[so]==0x04: objs.setdefault((M[so+1],M[so+2]|M[so+3]<<8),[]).append(((g,n),i+1,'via farsjump',(g,n) in seen))
for nm,b,p in GL: print('%-18s %02X:%04X'%(nm,b,p), objs.get((b,p),'NONE'))
print([ (k,v) for k,v in objs.items() if k[1] in (0x64A1,0x64A2)])
