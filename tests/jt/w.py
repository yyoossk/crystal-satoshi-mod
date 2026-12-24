import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN, pt as P, honest as H, bot as _b
mode=sys.argv[1]
make_test_rom(SC+'/build/p138.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/jt/'+mode); b.fs=[]; b.tag='jt'+mode
b.bank1(); print('badges before', bin(b.peek(0xD84B)[0]), 'ev34C', b.flag(0x34C) if hasattr(b,'flag') else '?')
b.g.poke(0xD84B, 0x01 if mode=='A' else 0x11); b.wait(5)
b.strong(150,100)
if mode=='B':
    b.givepoke(131,60); b.giveitem(0xF5); b.wait(30)
    H.honest_hms(b, cut=False, surf=True)
HN.warp_to(b,'Route22',8,6); print('start', b.where(), flush=True)
for t in ['VictoryRoadGate','Route26','Route27','TohjoFalls','NewBarkTown']:
    try: r=P.tour(b,t,visit=False)
    except Exception as e: r='ERR %s'%e
    print('->',t,r,b.where(),flush=True); b.shot(t)
    if r is not True: break
b.bank1(); print('ev34C', b.flag(0x34C) if hasattr(b,'flag') else '?', 'events', b.log[-5:] if hasattr(b,'log') else '')
b.shot('end')
