import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
from PIL import Image
rom=sys.argv[1]; tag=sys.argv[2]; sps=[int(x) for x in sys.argv[3].split(',')]
make_test_rom(rom)
rows=[]
for sp in sps:
    b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/ic3/'+tag); b.fs=[]
    b.wait(30); b.g.poke(0xDC9E,sp); b.g.poke(0xDCA5,sp); b.wait(5)
    b.warp('ViridianCity',22,22); b.wait(200)
    ims=[]
    for d in 'DLURDR':
        for k in range(2): b.step(d); 
        b.wait(20); f=b.shot('s'); ims.append(Image.open(f).crop((48,40,112,104)))
    r=Image.new('RGB',(64*6,64))
    for k,im in enumerate(ims): r.paste(im,(64*k,0))
    rows.append(r); b.g.close()
o=Image.new('RGB',(64*6,64*len(rows)))
for k,r in enumerate(rows): o.paste(r,(0,64*k))
o.resize((o.width*3,o.height*3),Image.NEAREST).save('/tmp/ic3/'+tag+'.png')
