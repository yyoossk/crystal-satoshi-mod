import sys; sys.path.insert(0,'play')
from bot import *
make_test_rom('/tmp/e143.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/ev/f')
b.wait(60); b.bank1()
m=b.peek(0xD000,0x1000)
for a in range(0xD000,0xDFF0):
    n=m[a-0xD000]
    if 1<=n<=6 and m[a-0xD000+1+n]==0xFF and all(1<=m[a-0xD000+1+i]<=251 for i in range(n)):
        print(hex(a), n, m[a-0xD000+1:a-0xD000+2+n])
