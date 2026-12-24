import sys,numpy as np
from PIL import Image
FS=160*144*3
f,a,b,st,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
m=np.memmap(f,np.uint8,'r'); idx=range(a,b,st)
W=Image.new('RGB',(5*160,((len(idx)+4)//5)*80))
for k,i in enumerate(idx): W.paste(Image.fromarray(np.array(m[i*FS:i*FS+160*80*3]).reshape(80,160,3)),((k%5)*160,(k//5)*80))
W.save(o)
