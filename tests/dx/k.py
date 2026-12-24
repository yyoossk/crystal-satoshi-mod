import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]; mode=sys.argv[3]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
print('before', b.g.wpeek(2,0xDF00,8), b.g.peek(0xFFCF,2), b.g.peek(0xD183,2))
if mode=='sign':
    b.press('A',150)
    for i in range(4): b.press('A',60)
    b.press('B',60); b.wait(90)
else:
    b.g.press('S',4,40)
    for i in range(8): b.g.press('U',4,15)
    b.g.press('A',4,120); b.g.press('A',4,120)
    for i in range(3): b.g.press('B',4,90)
print('after ', b.g.wpeek(2,0xDF00,8), b.g.peek(0xFFCF,2), b.g.peek(0xD183,2))
import pickle
d={'c':bytes(b.g.peek(0xC000,0x1000)),'d1':bytes(b.g.wpeek(1,0xD000,0x1000)),'d2':bytes(b.g.wpeek(2,0xD000,0x1000)),'d5':bytes(b.g.wpeek(5,0xD000,0x1000)),'h':bytes(b.g.peek(0xFF80,0x7F))}
pickle.dump(d,open('/tmp/dx/%s.pkl'%tag,'wb'))
