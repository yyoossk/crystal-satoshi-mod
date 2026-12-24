import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]; keys=sys.argv[3]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/m9/'+tag); b.fs=[]
b.giveitem(0x38); b.wait(30)
(b.script([0x5C,0x10,5,0x5E],30), b.wait(60)) if len(sys.argv)>4 else None
for i,k in enumerate(keys):
    (b.wait(60) if k=='.' else b.g.press(k,4,30)); b.shot('k%02d'%i)
for i in range(6):
    b.wait(30); print(i,'music',b.peek(0xC101,2),flush=True); b.shot('w%d'%i)
