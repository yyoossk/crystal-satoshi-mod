import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
b=bot.Bot(state='/home/claude/w/play/ng_p134.st', out='/tmp/f135/'+tag, rom=rom); b.fs=[]
print(hon.warp_to(b,(26,125),4,6)); b.wait(40); print(b.where()); b.shot('in')
for (x,y,d) in [(2,5,'U'),(7,4,'R'),(3,2,'U')]:
    hon.warp_to(b,(26,125),x,y); b.wait(30); b.face(d); b.wait(10); b.shot('p'); b.press('A',30); b.wait(30); b.shot('t'); b.press('A',40); b.press('A',40); b.wait(30)
from PIL import Image; import glob
fs=sorted(glob.glob('/tmp/f135/'+tag+'/*_*.png')); im=Image.new('RGB',(160*4,144*2))
for i,f in enumerate(fs[:8]): im.paste(Image.open(f),(160*(i%4),144*(i//4)))
im.save('/tmp/f135/'+tag+'.png')
