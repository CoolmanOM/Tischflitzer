# Setzt die Einzelbilder zu einem Blatt zusammen; Farben laufen in die durchsichtigen Ränder aus
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'; import cv2, numpy as np, sys
ID=sys.argv[1]; I=f'/home/claude/kart/bl/land/{ID}_teile/'; SC=float(sys.argv[2]) if len(sys.argv)>2 else 1.5
A=np.zeros((2048,2048,4),np.float32)
import bpy
def l(n):
    im=bpy.data.images.load(I+n+'.exr'); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[::-1][:,:,[2,1,0,3]]
for i in range(4):
    for k in range(8): A[i*320:(i+1)*320,k*256:(k+1)*256]=l(f'b{i}_{k}')
for i in range(4): A[(i+1)*320-10:(i+1)*320]=0; A[i*320:i*320+3]=0
for i in range(32): A[1280+i//16*160:1440+i//16*160,i%16*128:(i%16+1)*128]=l(f'm{i}')
for i in range(8): A[1600:1728,i*256:(i+1)*256]=l(f'g{i}')
for i in(1440,1600): A[i-4:i]=0
a=np.clip(A[:,:,3:],0,1); c=A[:,:,:3].copy()                 # vormultipliziert
B=c.copy(); W=a.copy(); F=np.where(a>.02,c/np.maximum(a,.02),0); g=(a>.02).astype(np.float32); P=[(F*g,g)]
while P[-1][0].shape[0]>4: x,y=P[-1]; n=(x.shape[1]//2,x.shape[0]//2); P.append((cv2.resize(x,n,interpolation=cv2.INTER_AREA),cv2.resize(y,n,interpolation=cv2.INTER_AREA).reshape(n[1],n[0],1)))
U=P[-1][0]/np.maximum(P[-1][1],1e-6)
for x,y in P[-2::-1]: s=(x.shape[1],x.shape[0]); U=cv2.resize(U,s,interpolation=cv2.INTER_LINEAR); t=np.minimum(1,y*4); U=np.where(y>1e-4,x/np.maximum(y,1e-4),0)*t+U*(1-t)
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055); print(ID,'p99.9',np.percentile(U[g[:,:,0]>0],99.9))
im=np.dstack([srgb(np.clip(U/SC,0,1)),a])*255; im=(im+.5).astype(np.uint8); O=f'/home/claude/tischflitzer/assets/{ID}/'; os.makedirs(O,exist_ok=True); cv2.imwrite(O+'bilder.webp',im,[cv2.IMWRITE_WEBP_QUALITY,88]); print(os.path.getsize(O+'bilder.webp')//1024,'KB')
v=np.full((2048,2048,3),(200,170,120),np.float32); al=im[:,:,3:]/255.; cv2.imwrite(f'/tmp/blatt_{ID}.png',(im[:,:,:3]*al+v*(1-al))[:1728].astype(np.uint8))
