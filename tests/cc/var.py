import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import *
from portlib import parse_events, attrs
import mapdb_jp as MJ
src,out,mode=sys.argv[1:4]
r=bytearray(open(src,'rb').read())
at=attrs(r,MJ.header(r,25,3)); ev=parse_events(r,at['scbank'],at['events'])
if mode=='noobj': r[ev['obj_count_off']]=0
if mode=='notrainer':
    for o,b in ev['objs']:
        if b[7]&0x0F==2: r[o+7]=b[7]&0xF0; r[o+8]=0
if mode=='nosight':
    for o,b in ev['objs']:
        if b[7]&0x0F==2: r[o+8]=0
if mode.startswith('n='): r[ev['obj_count_off']]=int(mode[2:])
if mode=='swap':
    o0=ev['objs'][1][0]; o3=ev['objs'][3][0]; o4=ev['objs'][4][0]
    a,b_=bytes(r[o0:o0+13]),bytes(r[o3:o3+13]); r[o0:o0+13]=b_; r[o3:o3+13]=a
    r[ev['obj_count_off']]=3
if mode=='face':
    for o,b in ev['objs']: r[o+3]=6
open(out,'wb').write(r)
