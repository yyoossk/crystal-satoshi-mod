import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
from gbtools import unique_sheet
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/p142/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p142/'+tag, rom=rom); b.fs=[]
b.givepoke(150,100)  # Mewtwo
hon.warp_to(b,(25,3),5,4); b.wait(60); b.face('U'); b.wait(20)
b.g.rec('/tmp/p142/'+tag)
b.press('A',150)
for i in range(120):
    b.press('A',40)
    if i>30 and not b.in_battle() and b.where()[0]==(25,3): pass
b.g.stop()
print('at', b.where(), 'battle', b.in_battle())
b.g.close()
unique_sheet('/tmp/p142/'+tag+'.rgb','/tmp/p142/'+tag+'.png',cols=10)
