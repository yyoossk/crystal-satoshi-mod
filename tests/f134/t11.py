import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
from PIL import Image
import numpy as np
sp=[int(x) for x in sys.argv[1].split(',')]
for s in sp:
    b=bot.Bot(state='/home/claude/w/play/ng_p132.st', out='/tmp/f134/r11', rom='/tmp/f134/t133.gbc'); b.fs=[]
    b.givepoke(s,30)
    hon.warp_to(b,(18,2),10,64); b.wait(30); b.step('U'); b.wait(40)
    f0=b.shot('s%d_0'%s); b.face('U'); b.press('A',30)
    for i in range(6): b.wait(20)
    f1=b.shot('s%d_1'%s)
    for i in range(3): b.press('A',40)
    f2=b.shot('s%d_2'%s)
    a=[np.array(Image.open(f))[40:64,64:96] for f in (f0,f1,f2)]
    print(s, int(np.abs(a[0].astype(int)-a[1]).sum()), int(np.abs(a[0].astype(int)-a[2]).sum()), flush=True)
    b.g.close()
