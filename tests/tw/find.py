import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from bot import *
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/tw/f', rom='/tmp/tw/j11.gbc')
b.bank1(); m=bytes(b.peek(0xC000,0x2000))
import re; print([hex(0xC000+k.start()) for k in re.finditer(bytes([0x21,0x27]),m)][:20]); i=m.find(bytes([0x21,0x27]))
print(hex(0xC000+i), m[i-2:i+40].hex())
