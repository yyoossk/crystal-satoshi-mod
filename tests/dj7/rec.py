import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
from gbtools import unique_sheet
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dj7/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dj7/'+tag, rom=rom); b.fs=[]
for f in sys.argv[3:]: b.setev(int(f,16))
x,y=map(int,os.environ.get('XY','4,2').split(','))
hon.warp_to(b,(25,3),x,y); b.wait(60); b.face(os.environ.get('F','U')); b.wait(20)
b.g.rec('/tmp/dj7/'+tag+'_r')
for i in range(int(os.environ.get('NA','6'))): b.press('A',60)
b.g.stop()
unique_sheet('/tmp/dj7/'+tag+'_r.rgb','/tmp/dj7/'+tag+'_sheet.png')
print(b.where())
