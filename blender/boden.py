# Natürlichere Bodenfarben aus Bodenbild und Bodenart; schreibt *_farbe2.png (fürs Backen) und die Bilder fürs Spiel
import cv2, numpy as np, sys, json, os
ID=sys.argv[1]; I=f'/home/claude/kart/bl/land/{ID}_'; f=cv2.imread(I+'farbe.png').astype(np.float32)/255; h,w=f.shape[:2]; m=cv2.resize(cv2.imread(I+'maske.png'),(w,h),interpolation=cv2.INTER_LINEAR).astype(np.float32)/255; D=json.load(open(I+'json'[:0]+'x')) if 0 else json.load(open(f'/home/claude/kart/bl/land/{ID}.json')); ppu=w/((D['nx']-1)*D['c'])
r=np.random.default_rng(4)
def rausch(gr,okt=4):        # Wolkenrauschen, Körnung gr in Welteinheiten, etwa -1..1
    s=np.zeros((h,w),np.float32); a=1.; t=0
    for o in range(okt):
        n=max(2,int(w/ppu/gr)); g=r.normal(size=(max(2,int(n*h/w))+1,n+1)).astype(np.float32); s+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); t+=a*a; a*=.6; gr/=2.1
        if gr*ppu<1.2: break
    return s/np.sqrt(t)
hexl=lambda c:np.array([int(c[i:i+2],16) for i in(5,3,1)],np.float32)/255
wx=rausch(5,3)*1.1*ppu; wz=rausch(5,3)*1.1*ppu; fest=np.clip(cv2.GaussianBlur(cv2.dilate(m[:,:,1],np.ones((9,9))),(0,0),4),0,1); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=(xx+wx*(1-fest)).astype(np.float32); Y=(yy+wz*(1-fest)).astype(np.float32); f=cv2.remap(f,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); m=cv2.remap(m,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
sand,asph,maeh=m[:,:,2],m[:,:,1],m[:,:,0]; gras=np.clip(1-sand-asph,0,1)
T={'spielberg':('#57893a','#7bab4b','#a6b45f','#4a7a3a'),'spa':('#43752f','#5f963e','#8aa450','#3a6633'),'zandvoort':('#6f8046','#979a5c','#cfbc86','#5d7340'),'portimao':('#8f8648','#b39f5c','#cdb67a','#6f7a40')}[ID]; t0,t1,t2,t3=map(hexl,T)
a=np.clip(rausch(38)*.36+.5,0,1)[:,:,None]; b=np.clip(rausch(60)*.8-.55,0,1)[:,:,None]; c=np.clip(rausch(24)*.8-.7,0,1)[:,:,None]; k=t0*(1-a)+t1*a; k=k*(1-b*.85)+t2*b*.85; k=k*(1-c*.7)+t3*c*.7; fein=rausch(2.2,3); k=k*(1+.075*fein[:,:,None]+.05*rausch(.7,2)[:,:,None])
# gemähte Wiesen: Streifen aus dem gemalten Bild behalten
mg=f*np.array([.80,.90,.86]); mg=mg*(1+.06*fein[:,:,None]); g=k*(1-maeh[:,:,None])+mg*maeh[:,:,None]
# Sand/Kies gekörnt, Asphalt mit Flicken
ks=f*(1+.05*rausch(8)[:,:,None]+.09*rausch(.6,2)[:,:,None]); bunt=f.max(2)-f.min(2); ka=f*(1+.05*rausch(14)[:,:,None]+.04*rausch(.6,2)[:,:,None])*np.where(bunt[:,:,None]>.2,.95,.82)
s=np.maximum(gras+sand+asph,1e-3)[:,:,None]; o=(g*gras[:,:,None]+ks*sand[:,:,None]+ka*asph[:,:,None])/s
# Festgefahrene Erde am Rand von Kies und Asphalt
rand=np.clip(cv2.GaussianBlur(np.clip(sand+asph,0,1),(0,0),1.6*ppu)*1.6,0,1)*gras*np.clip(.55+.4*rausch(3,3),0,1); e=hexl({'spielberg':'#9c8f5e','spa':'#80764c','zandvoort':'#cdb888','portimao':'#c3a86c'}[ID]); o=o*(1-.45*rand[:,:,None])+e*.45*rand[:,:,None]
o=np.clip(o,0,1); im=(o*255+.5).astype(np.uint8); cv2.imwrite(I+'farbe2.png',im); O=f'/home/claude/tischflitzer/assets/{ID}/'; os.makedirs(O,exist_ok=True); cv2.imwrite(O+'boden.webp',im,[cv2.IMWRITE_WEBP_QUALITY,80])
mm=cv2.resize(np.dstack([gras*0,np.clip(asph,0,1),np.clip(sand,0,1)]),(1024,int(1024*h/w)),interpolation=cv2.INTER_AREA); cv2.imwrite(O+'maske.webp',(mm*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); print(ID,os.path.getsize(O+'boden.webp')//1024,'KB',os.path.getsize(O+'maske.webp')//1024)
