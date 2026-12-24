import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/tw/f', rom='/tmp/tw/j11.gbc')
b.bank1(); print(bytes(b.peek(0xDC98,0x40)).hex())
