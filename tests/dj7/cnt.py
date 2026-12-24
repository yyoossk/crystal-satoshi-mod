import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
from gbtools import unique_sheet
rom=sys.argv[1]; tag=sys.argv[2]; master=sys.argv[3]=='1'
bot.TEST='/tmp/dj7/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dj7/'+tag, rom=rom); b.fs=[]
def cnt():
    c=b.g.wpeek(1,0xDE2D,32); s=b.g.wpeek(1,0xDE4D,32)
    return sum(bin(v).count('1') for v in c), sum(bin(v).count('1') for v in s), (c[105//8]>>(105%8))&1
if master: b.setev(0x9d2)
hon.warp_to(b,(25,3),4,2); b.wait(60); b.face('U'); b.wait(20)
print('start caught/seen/leeCaught', cnt(), flush=True)
b.g.rec('/tmp/dj7/'+tag+'_r')
b.g.press('A',4,100); b.shot('dex1'); print('during dex', cnt(), flush=True)
b.g.press('A',4,80); b.shot('dex2')
b.g.press('A',4,240); b.shot('yn')
b.g.press('D',4,20); b.g.press('A',4,120); b.shot('no')
print('after declining', cnt(), flush=True)
b.g.stop(); unique_sheet('/tmp/dj7/'+tag+'_r.rgb','/tmp/dj7/'+tag+'_sheet.png')
if master:
    b.g.press('A',4,100); b.g.press('A',4,80); b.g.press('A',4,240); b.shot('yn2')
    b.g.press('A',4,240); b.shot('nick'); b.g.press('D',4,20); b.g.press('A',4,150); b.shot('got')
    print('after taking', cnt(), flush=True)
