import numpy as np, sys
from PIL import Image
f=sys.argv[1]; frames=[int(x) for x in sys.argv[2].split(',')]; out=sys.argv[3]
a=np.fromfile(f,dtype=np.uint8); n=len(a)//(160*144*3); a=a[:n*160*144*3].reshape(n,144,160,3)
ims=[]
for i in frames:
    row=np.concatenate([a[i-1],np.full((144,4,3),255,np.uint8),a[i],np.full((144,4,3),255,np.uint8),a[i+1]],axis=1)
    ims.append(row); ims.append(np.full((4,row.shape[1],3),128,np.uint8))
im=np.concatenate(ims,axis=0)
Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2),Image.NEAREST).save(out)
