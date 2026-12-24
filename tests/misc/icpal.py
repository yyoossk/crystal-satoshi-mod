import sys,csv; sys.path.insert(0,'/home/claude/w/tools')
from p137_icons import unpack
from PIL import Image
rom=open(sys.argv[1],'rb').read(); sps=[int(x) for x in sys.argv[3].split(',')]
def c15(v): return ((v&31)*8,((v>>5)&31)*8,((v>>10)&31)*8)
im=Image.new('RGB',(18*8,18*len(sps)),(80,160,80))
for r,sp in enumerate(sps):
    p=0x93*0x4000+sp*8; light=c15(rom[p]|rom[p+1]<<8); dark=c15(rom[p+2]|rom[p+3]<<8)
    col={0:(80,160,80),1:light,2:dark,3:(0,0,0)}
    idx=sp-1
    for f in range(6):
        o=(0x80+idx//42)*0x4000+(idx%42)*384+f*64; m=(0x87+idx//42)*0x4000+(idx%42)*384+f*64
        px=unpack(rom[o:o+64]); mk=unpack(rom[m:m+64])
        for y in range(16):
            for x in range(16):
                c=col[px[y][x]]
                if px[y][x]==0 and mk[y][x]: c=(255,255,255)
                im.putpixel((f*18+x,r*18+y),c)
im.resize((im.width*6,im.height*6),Image.NEAREST).save(sys.argv[2])
