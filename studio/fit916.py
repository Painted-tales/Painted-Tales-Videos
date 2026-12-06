import sys
from PIL import Image
import numpy as np
src,dst=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)
s=a.std(axis=(1,2)); H=im.height; W=im.width
b=H
m=a.mean(axis=(1,2))
while b>H*0.6 and s[b-1]<20 and m[b-1]>200: b-=1
b=b-4 if b<H else H
w=min(W,round(b*9/16)); h=round(w*16/9) if w<W else b
h=min(h,b); x=(W-w)//2
im.crop((x,0,x+w,h)).save(dst,quality=95)
print(src,'->',dst,(w,h),'trimmed bottom' if b<H else 'no trim')
