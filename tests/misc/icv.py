import sys; sys.path.insert(0,'/home/claude/w/tools')
from p137_icons import unpack
from PIL import Image
rom=open(sys.argv[1],'rb').read(); sps=[int(x) for x in sys.argv[3].split(',')]
col={0:(255,0,255),1:(220,200,90),2:(200,60,40),3:(0,0,0)}
def fol(idx,f):
    o=(0x80+idx//42)*0x4000+(idx%42)*384+f*64
    m=(0x87+idx//42)*0x4000+(idx%42)*384+f*64
    return unpack(rom[o:o+64]),unpack(rom[m:m+64])
def mini(sp,fr):
    b=0x91+sp//128; o=b*0x4000+(sp%128)*128+fr*64
    return unpack(rom[o:o+64])
im=Image.new('RGB',(18*8,18*len(sps)),(80,80,80))
for r,sp in enumerate(sps):
    for k in range(2):
        px=mini(sp,k)
        for y in range(16):
            for x in range(16): im.putpixel((k*18+x,r*18+y),col[px[y][x]])
    for f in range(6):
        px,mk=fol(sp-1,f)
        for y in range(16):
            for x in range(16):
                c=col[px[y][x]]
                if px[y][x]==0 and mk[y][x]: c=(255,255,255)
                elif mk[y][x]: c=(0,255,255)
                im.putpixel((36+f*18+x,r*18+y),c)
im.resize((im.width*6,im.height*6),Image.NEAREST).save(sys.argv[2])
