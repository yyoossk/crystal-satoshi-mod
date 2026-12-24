import sys, re; sys.path.insert(0,'.')
from lib import *
import mapdb_jp as MJ
rom=bytearray(open(sys.argv[1],'rb').read())
ITEM=load_consts(PC+'/constants/item_constants.asm'); INV={v:k for k,v in ITEM.items()}
tmn=0; hmn=0
for l in open(PC+'/constants/item_constants.asm'):
    mm=re.match(r'\s*add_tm\s+(\w+)\s*;\s*([0-9a-f]+)',l)
    if mm: tmn+=1; INV[int(mm.group(2),16)]='TM%02d_%s'%(tmn,mm.group(1))
    mm=re.match(r'\s*add_hm\s+(\w+)\s*;\s*([0-9a-f]+)',l)
    if mm: hmn+=1; INV[int(mm.group(2),16)]='HM%02d_%s'%(hmn,mm.group(1))
# names: US constants per group
import re
names={}; g=0; m=0
for l in open(PC+'/constants/map_constants.asm'):
    if 'newgroup' in l: g+=1; m=0
    mm=re.match(r'\s*map_const (\w+),',l)
    if mm: m+=1; names[(g,m)]=mm.group(1)
out=[]
r=rom
G=[r[0x94000+2*i]|r[0x94001+2*i]<<8 for i in range(26)]
sys.path.insert(0,'../play')
from mapdb import crystal_names
CN=crystal_names()
for g in range(1,27):
  n=(G[g]-G[g-1])//9 if g<26 else 200
  for m in range(1,n+1):
    try:
      h=MJ.header(rom,g,m); at=attrs(rom,h)
      ev=parse_events(rom,at['scbank'],at['events'])
    except Exception as e: continue
    names[(g,m)]=CN.get((g,m),names.get((g,m),'?'))
    for p,o in ev['objs']:
      if o[7]&0x0F==1:
        so=fo(at['scbank'],o[9]|o[10]<<8)
        if so>=len(rom): continue
        it=rom[so]
        n=INV.get(it,hex(it))
        if n.startswith('TM') or n.startswith('HM'):
          print('obj',g,m,names.get((g,m),'?'),(o[2]-4,o[1]-4),n,'flag %X'%(o[11]|o[12]<<8), 'scr %02X:%04X'%(at['scbank'],o[9]|o[10]<<8))
    for p,b in ev['bgs']:
      if b[2]==7:
        so=fo(at['scbank'],b[3]|b[4]<<8); it=rom[so+2]
        n=INV.get(it,hex(it))
        if n.startswith('TM'): print('hid',g,m,names.get((g,m),'?'),(b[1],b[0]),n)
