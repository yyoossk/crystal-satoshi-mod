import sys, numpy as np
from PIL import Image, ImageDraw
FS=160*144*3; m=np.memmap(sys.argv[1],np.uint8,'r'); n=len(m)//FS
x0,y0,x1,y1=[int(v) for v in sys.argv[3].split(',')]
prev=None; keep=[]
for i in range(n):
    f=m[i*FS:(i+1)*FS].reshape(144,160,3)[y0:y1,x0:x1]
    if prev is None or (f!=prev).any(): keep.append(i); prev=f.copy()
lo=int(sys.argv[4]) if len(sys.argv)>4 else 0; keep=[k for k in keep if k>=lo][:int(sys.argv[5]) if len(sys.argv)>5 else 80]
W,H=x1-x0,y1-y0; cols=10; S=2
im=Image.new('RGB',(cols*W*S,((len(keep)+cols-1)//cols)*(H*S+10)),'white'); d=ImageDraw.Draw(im)
for j,k in enumerate(keep):
    f=Image.fromarray(np.array(m[k*FS:(k+1)*FS]).reshape(144,160,3)[y0:y1,x0:x1]).resize((W*S,H*S),Image.NEAREST)
    X=(j%cols)*W*S; Y=(j//cols)*(H*S+10); im.paste(f,(X,Y+10)); d.text((X,Y),str(k),fill='red')
im.save(sys.argv[2]); print(len(keep), keep[:5], keep[-3:])
