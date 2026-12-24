import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot
rom=sys.argv[1]; tag=sys.argv[2]; sav=sys.argv[3]
b=bot.Bot(sav=sav, out='/tmp/f135/'+tag, rom=rom); b.fs=[]
for i in range(30):
    b.wait(60)
    if b.has('つづきから'): break
    b.press('A',30)
b.press('A',90); b.press('A',200); b.wait(60); b.shot('in')
print(b.where())
b.face('U'); b.press('A',30)
for i in range(4): b.wait(20); b.shot('t')
for i in range(2): b.press('A',40); b.shot('a')
from PIL import Image; import glob
fs=sorted(glob.glob('/tmp/f135/'+tag+'/*_*.png')); im=Image.new('RGB',(160*4,144*2))
for i,f in enumerate(fs[:8]): im.paste(Image.open(f),(160*(i%4),144*(i//4)))
im.save('/tmp/f135/'+tag+'.png')
