import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]; x,y,d=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
b=bot.Bot(state='/home/claude/w/play/ng_p134.st', out='/tmp/f135/'+tag, rom=rom); b.fs=[]
print(hon.warp_to(b,(18,2),x,y)); b.wait(40); print(b.where())
b.face(d); b.wait(10); b.shot('pre'); b.press('A',30)
for i in range(6): b.wait(15); b.shot('t')
for i in range(3): b.press('A',40); b.shot('a')
b.wait(30); b.shot('end'); print(b.where())
from PIL import Image; import glob
fs=sorted(glob.glob('/tmp/f135/'+tag+'/*_*.png')); im=Image.new('RGB',(160*6,144*2))
for i,f in enumerate(fs[:12]): im.paste(Image.open(f),(160*(i%6),144*(i//6)))
im.save('/tmp/f135/'+tag+'.png')
