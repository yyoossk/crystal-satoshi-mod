import sys,numpy as np
from PIL import Image
FS=160*144*3
f,a,b,st,y0,y1,x0,x1,o=sys.argv[1:10]; a,b,st,y0,y1,x0,x1=map(int,(a,b,st,y0,y1,x0,x1))
m=np.memmap(f,np.uint8,'r'); idx=list(range(a,b,st)); w=(x1-x0)*2; h=(y1-y0)*2
W=Image.new('RGB',(6*w,((len(idx)+5)//6)*h),'gray')
for k,i in enumerate(idx):
    a_=np.array(m[i*FS:(i+1)*FS]).reshape(144,160,3)[y0:y1,x0:x1]
    W.paste(Image.fromarray(a_).resize((w,h),0),((k%6)*w,(k//6)*h))
W.save(o)
