import numpy as np, cv2, json, os
from pyoidn import denoise
I='bl/out/'; O='/home/claude/tischflitzer/assets/kueche/'; os.makedirs(O,exist_ok=True)
def L(n): return np.load(I+n+'.npy').astype(np.float32)
def dn(n):
    a=L(n); return denoise(np.ascontiguousarray(np.clip(a,0,60)),filter_type='RTLightmap')
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055)
def out(n,lin,sc,q):
    im=np.clip(srgb(np.clip(lin/sc,0,1))*255+.5,0,255).astype(np.uint8)[::-1]; cv2.imwrite(O+n+'.webp',cv2.cvtColor(im,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,q]); print(n,im.shape,os.path.getsize(O+n+'.webp')//1024,'KB','max%.2f p99.5 %.2f'%(lin.max(),np.percentile(lin[::7,::7],99.5)))
SC={'atlas':2.3,'raum':2.5,'licht':2.6}
def up(a,n): return cv2.resize(a,(n,n),interpolation=cv2.INTER_LINEAR)
c=L('atlas_farbe'); out('atlas',c*up(dn('atlas_licht'),c.shape[0]),SC['atlas'],86)
c=L('raum_farbe'); r=c*up(dn('raum_licht'),c.shape[0]); out('raum',cv2.resize(r,(3072,3072),interpolation=cv2.INTER_AREA) if r.shape[0]>3072 else r,SC['raum'],82)
t=dn('tisch_licht'); out('tisch',t,SC['licht'],90); s=dn('strasse_licht'); out('strasse',s,SC['licht'],90)
for n,q in(('cloth',86),('road',86),('garden',80)): cv2.imwrite(O+n+'.webp',cv2.imread('bl/'+n+'.png'),[cv2.IMWRITE_WEBP_QUALITY,q])
cv2.imwrite(O+'umgebung.webp',cv2.imread(I+'umgebung.png'),[cv2.IMWRITE_WEBP_QUALITY,90])
# Netze: doppelte Ecken zusammenfassen und platzsparend ablegen
head={'scale':SC,'netze':{}}; blob=bytearray()
def put(a):
    while len(blob)%4: blob.append(0)
    o=len(blob); blob.extend(a.tobytes()); return o
for n in('atlas','raum','glas','strasse','tisch','aussen'):
    v=np.load(I+n+'_netz.npy'); p=v[:,:3]; lo=p.min(0); hi=p.max(0); ext=np.maximum(hi-lo,1e-3)
    q=np.round((p-lo)/ext*65535).astype(np.uint16); nn=v[:,3:6]/np.maximum(np.linalg.norm(v[:,3:6],axis=1,keepdims=True),1e-6); nq=np.round(nn*127).astype(np.int8); uq=np.round(np.clip(v[:,6:8],0,1)*65535).astype(np.uint16); tq=v[:,8:10].astype(np.float32); rq=np.round(v[:,10]*255).astype(np.uint8)
    key=np.hstack([q.view(np.uint8).reshape(len(q),-1),nq.view(np.uint8),uq.view(np.uint8).reshape(len(q),-1),tq.view(np.uint8).reshape(len(q),-1) if n in('strasse','tisch','aussen') else np.zeros((len(q),1),np.uint8),rq[:,None]]); key=np.ascontiguousarray(key); kv=key.view(np.dtype((np.void,key.shape[1]))).ravel()
    _,ix,inv=np.unique(kv,return_index=True,return_inverse=True); order=np.argsort(np.argsort(ix)); ix=np.sort(ix); inv=order[inv.ravel()]
    pad=lambda a,d:np.hstack([a,np.zeros((len(a),1),d)])
    e={'n':len(ix),'lo':lo.tolist(),'ext':ext.tolist(),'pos':put(pad(q[ix],np.uint16)),'nor':put(pad(nq[ix],np.int8)),'uv':put(uq[ix]),'ro':put(np.hstack([rq[ix][:,None]]*4)),'idx':put(inv.astype(np.uint32)),'ni':len(inv)}
    if n in('strasse','tisch','aussen'): e['tile']=put(tq[ix])
    head['netze'][n]=e; print(n,len(ix),'Ecken',len(inv)//3,'Dreiecke')
import gzip; open(O+'netze.bin.gz','wb').write(gzip.compress(bytes(blob),9))
# Wie viel Sonne liegt an jeder Stelle der Strecke? Damit das Kart im Schatten dunkler wird
D=json.load(open('bl/kueche.json')); N=D['N']; lum=s@np.array([.3,.6,.1],np.float32); h,w=lum.shape; lum=cv2.GaussianBlur(lum,(0,0),w/2048*5); R=8; tab=[]
for i in range(0,N,2):
    r=min(R-1,i*R//N); a0=N*r//R; a1=N*(r+1)//R; u=.004+.992*(i-a0)/(a1-a0)
    for k in range(5): sv=(k+.5)/5; tab.append(float(lum[min(h-1,int((r+.03+.94*sv)/R*h)),min(w-1,int(u*w))]))
tab=np.array(tab); hi=np.percentile(tab,90); lo=np.percentile(tab,3); print('Licht',lo,hi); head['sonne']=[int(x) for x in np.clip((tab-lo)/(hi-lo)*99,0,99)]
json.dump(head,open(O+'netze.json','w'),separators=(',',':')); print('Netze',len(blob)//1024,'KB')
