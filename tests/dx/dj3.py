import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,(25,3),4,2); b.wait(60); b.face('U'); b.wait(20)
b.press('A',150)
for i in range(3): b.press('A',60)
b.press('B',60); b.wait(60)
for i in range(4):
    b.g.down('R'); b.wait(20); b.g.up('R'); b.wait(20); print(b.where(), b.textbox(), b.g.peek(0xFFD4,1), b.g.pc())
b.shot('x')
