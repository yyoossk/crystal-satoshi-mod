import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import *
import mapdb_jp
rom=bytearray(open(sys.argv[1],'rb').read())
G=US.get().groups()
for g in range(1,27):
  for m in range(1,60):
    try:
        h=mapdb_jp.header(rom,g,m)
        if rom[h+1] not in (34,36): continue
        a=attrs(rom,h)
        if a['w']==0 or a['w']>60: continue
        bo=fo(a['blkbank'],a['blk'])
        blks=set(rom[bo:bo+a['w']*a['h']])
        hit=[b for b in (0x24,0x7C,0x7D,0x1D,0x1E) if b in blks]
        if hit: print(g,m,'ts',rom[h+1],'blocks',[hex(b) for b in hit])
    except Exception as e: break
