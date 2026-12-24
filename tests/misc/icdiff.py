import sys,csv; sys.path.insert(0,'/home/claude/w/tools')
from p137_icons import unpack
from PIL import Image
K='/home/claude/w/kitfx/クリスタル追加機能キット（全機能・60fps・バグ修正）/gfxdata/follow/'
rows=list(csv.reader(open(K+'一覧.csv',encoding='utf-8-sig')))[1:]
byno={r[0]:r[1] for r in rows}
rom=open(sys.argv[1],'rb').read(); sps=[int(x) for x in sys.argv[3].split(',')]
col={0:(255,0,255),1:(220,200,90),2:(200,60,40),3:(0,0,0)}
im=Image.new('RGB',(18*8,18*len(sps)),(80,80,80))
for r,sp in enumerate(sps):
    A=open(K+byno['%03d'%sp]+'.2bpp','rb').read()
    idx=sp-1
    for j,f in enumerate((2,5)):
        orig=unpack(A[f*64:f*64+64])
        o=(0x80+idx//42)*0x4000+(idx%42)*384+f*64; m=(0x87+idx//42)*0x4000+(idx%42)*384+f*64
        px=unpack(rom[o:o+64]); mk=unpack(rom[m:m+64])
        for y in range(16):
            for x in range(16):
                im.putpixel((j*36+x,r*18+y),col[orig[y][x]])
                c=col[px[y][x]]
                if px[y][x]==0 and mk[y][x]: c=(255,255,255)
                im.putpixel((j*36+18+x,r*18+y),c)
im.resize((im.width*6,im.height*6),Image.NEAREST).save(sys.argv[2])
