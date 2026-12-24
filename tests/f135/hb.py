import sys; sys.path.insert(0,'/home/claude/w/play')
from pt import *
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
b=bot.Bot(state='/home/claude/w/play/ng_p134.st', out='/tmp/f135/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,(26,125),1,4); b.wait(40); print(b.where()); b.face('L'); b.wait(10); b.shot('p')
b.press('A',30); b.wait(30); b.shot('t'); b.press('A',40); b.shot('t2'); b.press('A',40); b.wait(30); b.shot('e'); b.press('A',40); b.wait(30); b.shot('e2')
from PIL import Image; import glob
fs=sorted(glob.glob('/tmp/f135/'+tag+'/*_*.png')); im=Image.new('RGB',(160*5,144))
for i,f in enumerate(fs[:5]): im.paste(Image.open(f).crop((0,0,160,144)),(160*i,0))
im.resize((im.width*2,im.height*2),Image.NEAREST).save('/tmp/f135/'+tag+'.png')
