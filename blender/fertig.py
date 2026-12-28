import numpy as np, cv2, json, os, sys
sys.path.insert(0,'bl'); from pack import Pack
ID=sys.argv[1]
from pyoidn import denoise
I='bl/out/'+ID+'/'; O='/home/claude/tischflitzer/assets/'+ID+'/'; os.makedirs(O,exist_ok=True)
def L(n): return np.load(I+n+'.npy').astype(np.float32)
def dn(n):
    a=L(n); return denoise(np.ascontiguousarray(np.clip(a,0,60)),filter_type='RTLightmap')
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055)
def out(n,lin,sc,q):
    im=np.clip(srgb(np.clip(lin/sc,0,1))*255+.5,0,255).astype(np.uint8)[::-1]; cv2.imwrite(O+n+'.webp',cv2.cvtColor(im,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,q]); print(n,im.shape,os.path.getsize(O+n+'.webp')//1024,'KB','max%.2f p99.5 %.2f'%(lin.max(),np.percentile(lin[::7,::7],99.5)))
SC={'licht':2.6}
def hell(n,a): SC[n]=round(float(np.clip(np.percentile(a[::5,::5],99.8)*1.1,1.5,3)),2); return a
def up(a,n): return cv2.resize(a,(n,n),interpolation=cv2.INTER_LINEAR)
c=L('atlas_farbe'); a=hell('atlas',c*up(dn('atlas_licht'),c.shape[0])); out('atlas',a,SC['atlas'],86); del a,c
c=L('raum_farbe'); r=c*up(dn('raum_licht'),c.shape[0]); r=hell('raum',cv2.resize(r,(3072,3072),interpolation=cv2.INTER_AREA) if r.shape[0]>3072 else r); out('raum',r,SC['raum'],82); del r,c
t=dn('tisch_licht'); out('tisch',t,SC['licht'],90); s=dn('strasse_licht'); out('strasse',s,SC['licht'],90)
if os.path.exists(I+'rand_licht.npy'):
    out('randlicht',dn('rand_licht'),SC['licht'],88); cv2.imwrite(O+'rand.webp',cv2.imread(f'bl/s_{ID}.png'),[cv2.IMWRITE_WEBP_QUALITY,92])
for n,f,q in(('cloth','t',84),('road','r',86),('garden','g',80)): cv2.imwrite(O+n+'.webp',cv2.imread(f'bl/{f}_{ID}.png'),[cv2.IMWRITE_WEBP_QUALITY,q])
cv2.imwrite(O+'umgebung.webp',cv2.imread(I+'umgebung.png'),[cv2.IMWRITE_WEBP_QUALITY,90])
P=Pack(); head={'scale':SC}
for n in('atlas','raum','glas','strasse','tisch','aussen','rand'):
    if os.path.exists(I+n+'_netz.npy'): print(n,P.netz(n,np.load(I+n+'_netz.npy'),n in('strasse','tisch','aussen','rand')),'Dreiecke')
TH=json.load(open(I+'thema.json')); head['thema']=TH
# Wie viel Sonne liegt an jeder Stelle der Strecke? Damit das Kart im Schatten dunkler wird
D=json.load(open(f'bl/{ID}.json')); N=D['N']; lum=s@np.array([.3,.6,.1],np.float32); h,w=lum.shape; lum=cv2.GaussianBlur(lum,(0,0),w/2048*5); R=TH['rows']; tab=[]
for i in range(0,N,2):
    r=min(R-1,i*R//N); a0=N*r//R; a1=N*(r+1)//R; u=.004+.992*(i-a0)/(a1-a0)
    for k in range(5): sv=(k+.5)/5; tab.append(float(lum[min(h-1,int((r+.03+.94*sv)/R*h)),min(w-1,int(u*w))]))
tab=np.array(tab); hi=np.percentile(tab,90); lo=np.percentile(tab,3); print('Licht',lo,hi); head['sonne']=[int(x) for x in np.clip((tab-lo)/(hi-lo)*99,0,99)]
P.save(O,head); print(ID,'fertig',sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'KB')
