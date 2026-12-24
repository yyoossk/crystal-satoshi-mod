import os, sys
sys.path.insert(0,'/home/claude/w/play')
os.environ['PTROM']='p131'
import bot; bot.TEST='/tmp/m7/test_chk.gbc'
import hon as Hn
from pt import *
make_test_rom(SC+'/build/p131.gbc')
b = bot.Bot(state=SC+'/play/ng_p131.st', out='/tmp/m7/chk'); b.fs=[]
b.bank1(); print(b.peek(0xDC90,0x30))
b.givepoke(129,20); b.bank1(); print(b.peek(0xDC90,0x30))
b.givepoke(7,20); b.bank1(); print(b.peek(0xDC90,0x30))
