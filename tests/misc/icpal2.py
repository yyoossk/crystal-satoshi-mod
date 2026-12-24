import sys; sys.path.insert(0,'/home/claude/w/tools')
from p137_icons import unpack
from PIL import Image
def c15(v): return ((v&31)*8,((v>>5)&31)*8,((v>>10)&31)*8)
roms=[open(r,'rb').read() for r in sys.argv[1].split(',')]; sps=[int(x) for x in sys.argv[3].split(',')]
im=Image.new('RGB',(18*6*len(roms)+10*len(roms),18*len(sps)),(90,170,90))
for ri,rom in enumerate(roms):
  for r,sp in enumerate(sps):
    idx=sp-1
    for f in range(6):
        tab=0x6000 if f in (0,3) else 0x67E0
        p=0x9B*0x4000+tab-0x4000+sp*8
        col={0:(90,170,90),1:c15(rom[p]|rom[p+1]<<8),2:c15(rom[p+2]|rom[p+3]<<8),3:(0,0,0)}
        o=(0x80+idx//42)*0x4000+(idx%42)*384+f*64; m=(0x87+idx//42)*0x4000+(idx%42)*384+f*64
        px=unpack(rom[o:o+64]); mk=unpack(rom[m:m+64])
        for y in range(16):
            for x in range(16):
                c=col[px[y][x]]
                if px[y][x]==0 and mk[y][x]: c=(255,255,255)
                im.putpixel((ri*(18*6+10)+f*18+x,r*18+y),c)
im.resize((im.width*4,im.height*4),Image.NEAREST).save(sys.argv[2])
