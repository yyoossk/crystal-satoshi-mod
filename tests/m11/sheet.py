import sys,numpy as np
from PIL import Image
FS=160*144*3
f,a,b,st,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
m=np.memmap(f,np.uint8,'r'); n=len(m)//FS
idx=list(range(a,min(b,n),st)); cols=10
W=Image.new('RGB',(cols*80,((len(idx)+cols-1)//cols)*80),'white')
from PIL import ImageDraw
d=ImageDraw.Draw(W)
for k,i in enumerate(idx):
    im=Image.fromarray(np.array(m[i*FS:(i+1)*FS]).reshape(144,160,3)).resize((80,72))
    W.paste(im,((k%cols)*80,(k//cols)*80)); d.text(((k%cols)*80,(k//cols)*80+71-10),str(i),fill='red')
W.save(out); print(n)
