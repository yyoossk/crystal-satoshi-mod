import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/tools')
from bot import grid_of, WALK
from lib import *
import mapdb_jp as MJ
from portlib import parse_events, attrs as at2
rom=open('/tmp/pg/t145.gbc','rb').read()
for spec in sys.argv[1:]:
    g,n=map(int,spec.split(':')); h=MJ.header(rom,g,n); G=grid_of(rom,h)
    a=at2(rom,h); ev=parse_events(rom,a['scbank'],a['events'])
    mark={}
    for _,w in ev['warps']: mark[(w[1],w[0])]='W'
    for _,o in ev['objs']: mark[(o[2]-4,o[1]-4)]='O'
    for _,b in ev['bgs']: mark[(b[1],b[0])]='B'
    print('==',spec,len(G[0]),'x',len(G))
    print('   '+''.join(str(x%10) for x in range(len(G[0]))))
    for y,row in enumerate(G):
        print('%2d '%y+''.join(mark.get((x,y),'.' if c in WALK else '#') for x,c in enumerate(row)))
