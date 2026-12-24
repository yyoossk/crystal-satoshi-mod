import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
from gbtools import unique_sheet
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dj7/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dj7/'+tag, rom=rom); b.fs=[]
b.setev(0x9d2)
hon.warp_to(b,(25,3),4,2); b.wait(60); b.face('U'); b.wait(20)
b.g.rec('/tmp/dj7/'+tag+'_a')
for i in range(6): b.press('A',60)
b.press('D',20); b.press('A',200)
for i in range(3): b.press('A',60)
b.g.stop(); unique_sheet('/tmp/dj7/'+tag+'_a.rgb','/tmp/dj7/'+tag+'_a.png')
print(b.where(), 'party', b.g.peek(0xDCD7,1), flush=True)
b.step('R'); b.wait(20); b.face('U'); b.wait(20)
b.g.rec('/tmp/dj7/'+tag+'_b')
for i in range(6): b.press('A',60)
b.press('D',20); b.press('A',200)
for i in range(3): b.press('A',60)
b.g.stop(); unique_sheet('/tmp/dj7/'+tag+'_b.rgb','/tmp/dj7/'+tag+'_b.png')
print(b.where(), 'party', b.g.peek(0xDCD7,1), flush=True)
b.step('L'); b.wait(20); b.face('U'); b.wait(20); b.press('A',80); b.shot('after')
