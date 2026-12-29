import numpy as np, cv2, json, os, sys, glob, re
sys.path.insert(0,'bl'); from pack import Pack
ID=sys.argv[1]; SRV=ID=='server'
from pyoidn import denoise
I='bl/out/'+ID+'/'; A='/home/claude/tischflitzer/assets/'; O=A+ID+'/'; BO=A+'buero/'; os.makedirs(O,exist_ok=True); os.makedirs(BO,exist_ok=True)
L=lambda n:np.load(I+n+'.npy').astype(np.float32)
dn=lambda n:denoise(np.ascontiguousarray(np.clip(L(n),0,60)),filter_type='RTLightmap')
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055)
SC={}
def out(n,lin,q,mx=None):
    s=SC[n]=round(float(np.clip(np.percentile(lin[::5,::5],99.8)*1.08,.5,mx or 3)),3); im=np.clip(srgb(np.clip(lin/s,0,1))*255+.5,0,255).astype(np.uint8)[::-1]; cv2.imwrite(O+n+'.webp',cv2.cvtColor(im,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,q]); print(n,im.shape,os.path.getsize(O+n+'.webp')//1024,'KB Skala',s,'Median %.2f'%np.median(lin[lin>.01]))
up=lambda a,n:cv2.resize(a,(n,n),interpolation=cv2.INTER_LINEAR)
c=L('atlas_farbe'); out('atlas',c*up(dn('atlas_licht'),c.shape[0]),85); c=L('raum_farbe'); out('raum',c*up(dn('raum_licht'),c.shape[0]),80); del c
out('tisch',dn('tisch_licht'),88,4); s=dn('strasse_licht'); out('strasse',s,90,4)
if os.path.exists(I+'rand_licht.npy'): out('randlicht',dn('rand_licht'),88,4); cv2.imwrite(O+'rand.webp',cv2.imread(f'bl/s_{ID}.png'),[cv2.IMWRITE_WEBP_QUALITY,92])
elif os.path.exists(O+'rand.webp'): os.remove(O+'rand.webp')
cv2.imwrite(O+'umgebung.webp',cv2.imread(I+'umgebung.png'),[cv2.IMWRITE_WEBP_QUALITY,90])
TH=json.load(open(I+'thema.json')); P=Pack(); teile=[]; bilder=set()
def hol(n,f,q=88):
    if n not in bilder: im=cv2.imread('bl/'+f); cv2.imwrite(BO+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q]); bilder.add(n)
if not SRV: hol('g_buero','g_buero.png',80)
else: hol('b_platine_licht','b_platine_licht.png',92)
for n in('atlas','raum','glas','led','aussen','rand'):
    if os.path.exists(I+n+'_netz.npy'): print(n,P.netz(n,np.load(I+n+'_netz.npy'),n in('led','aussen','rand')),'Dreiecke')
for n in TH['belaege']: b='b_'+re.sub(r'_\d+$','',n); hol(b,b+'.png',86); P.netz('s_'+n,np.load(I+'s_'+n+'_netz.npy'),True); teile.append(['s_'+n,b,'strasse'])
for n in TH['tische']: b='b_stoff' if n=='sitz' else 't_'+ID; hol(b,b+'.png',84); P.netz('t_'+n,np.load(I+'t_'+n+'_netz.npy'),True); teile.append(['t_'+n,b,'tisch'])
D=json.load(open(f'bl/{ID}.json')); N=D['N']; lum=s@np.array([.3,.6,.1],np.float32); h,w=lum.shape; lum=cv2.GaussianBlur(lum,(0,0),w/2048*5); R=TH['rows']; tab=[]
for i in range(0,N,2):
    r=min(R-1,i*R//N); a0=N*r//R; a1=N*(r+1)//R; u=.004+.992*(i-a0)/(a1-a0)
    for k in range(5): sv=(k+.5)/5; tab.append(float(lum[min(h-1,int((r+.03+.94*sv)/TH['reihen']*h)),min(w-1,int(u*w))]))
tab=np.array(tab); hi=np.percentile(tab,90); lo=np.percentile(tab,3); print('Licht',lo,hi)
P.save(O,dict(scale=SC,thema=TH,teile=teile,bilder=['../buero/'+b for b in sorted(bilder)],sonne=[int(x) for x in np.clip((tab-lo)/(hi-lo)*99,0,99)])); print(ID,'fertig',sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'KB')
