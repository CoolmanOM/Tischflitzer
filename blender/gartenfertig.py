# Packt eine Gartenstrecke fürs Spiel: Licht entrauschen, Bodenmaske, Netze, Pflanzen, Lichtstrahlen
import numpy as np, cv2, json, os, sys, gzip, base64; sys.path.insert(0,'/home/claude/kart/bl'); from pack import Pack; from pyoidn import denoise
ID=sys.argv[1]; G='/home/claude/kart/bl/garten/'; I=G+ID+'_'; A='/home/claude/tischflitzer/assets/'; O=A+ID+'/'; Q=A+'garten/'; os.makedirs(O,exist_ok=True); os.makedirs(Q,exist_ok=True); SAND=ID=='sandburg'
D=json.load(open(G+ID+'.json')); RAW=open(G+ID+'.bin','rb').read(); S=D['S']; F32=lambda q:np.frombuffer(RAW,np.float32,q[1],q[0]); L=S['land']; nx,nz,c=L['nx'],L['nz'],L['c']; H=F32(L['H']).reshape(nz,nx); near=F32(L['near']).reshape(nz,nx); x0,z0=L['x0'],L['z0']; WX=(nx-1)*c; WZ=(nz-1)*c; inf=json.load(open(I+'info.json')); PF=np.load(I+'pflanzen.npz')
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055); SKALA=2.4
def out(n,lin,q): im=np.clip(srgb(np.clip(lin/SKALA,0,1))*255+.5,0,255).astype(np.uint8); cv2.imwrite(O+n+'.webp',cv2.cvtColor(im,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,q]); print(n,im.shape,os.path.getsize(O+n+'.webp')//1024,'KB max %.2f'%np.percentile(lin[::5,::5],99.8))
dn=lambda n:denoise(np.ascontiguousarray(np.clip(np.nan_to_num(np.load(I+n+'.npy').astype(np.float32)),0,30)),filter_type='RTLightmap')[::-1]      # Zeile 0 = oben (v=1)
b=dn('boden_licht'); 
# Schwarze Löcher unter Stämmen und Fahrbahn aus der Nachbarschaft füllen
def fuell(a,g=.02):
    m=(a.max(2)>g).astype(np.float32); s=2
    for _ in range(6): w=cv2.GaussianBlur(m,(0,0),s); f=cv2.GaussianBlur(a*m[...,None],(0,0),s)/np.maximum(w,1e-4)[...,None]; n=(m<.5)&(w>.02); a=np.where(n[...,None],f,a); m=np.maximum(m,n.astype(np.float32)); s*=1.6
    return a
b=fuell(b); out('boden',b,86); st=fuell(dn('strasse_licht')); out('strasse',st,92); cv2.imwrite(O+'umgebung.webp',cv2.imread(I+'umgebung.png'),[cv2.IMWRITE_WEBP_QUALITY,90])
def bil(A_,x,z): u=np.clip((np.asarray(x)-x0)/c,0,nx-1.001); v=np.clip((np.asarray(z)-z0)/c,0,nz-1.001); i=u.astype(int); j=v.astype(int); a=u-i; e=v-j; return (A_[j,i]*(1-a)+A_[j,i+1]*a)*(1-e)+(A_[j+1,i]*(1-a)+A_[j+1,i+1]*a)*e
# Maske: Laub unter Bäumen, Erde am Weg und an Böschungen, Fels oder Sand
MW=1536; MH=int(MW*WZ/WX); X,Z=np.meshgrid(x0+(np.arange(MW)+.5)/MW*WX,z0+(np.arange(MH)+.5)/MH*WZ); n=bil(near,X,Z); sl=bil(np.hypot(np.gradient(H,c,axis=0),np.gradient(H,c,axis=1)),X,Z); g=np.random.default_rng(3)
def rausch(s): q=cv2.GaussianBlur(g.normal(size=(MH,MW)).astype(np.float32),(0,0),s*MW/WX); return q/q.std()
r1,r2,r3=rausch(9),rausch(3),rausch(1.1); r=r1*.5+r2*.35+r3*.25; laub=np.zeros_like(X)
kr=np.vstack([PF['KR'][:,:4],PF['FE'][:,:4]]); 
for q in S['baeume']: laub=np.maximum(laub,1.25-np.hypot(X-q['x'],Z-q['z'])/30)
for q in PF['FE']: 
    i0=int((q[0]-x0)/WX*MW); j0=int((q[2]-z0)/WZ*MH); k=int(30/WX*MW); s_=np.s_[max(0,j0-k):max(0,j0+k),max(0,i0-k):max(0,i0+k)]; laub[s_]=np.maximum(laub[s_],1.0-np.hypot(X[s_]-q[0],Z[s_]-q[2])/30)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); laub=sm(.25,.75,laub+r*.22); erde=sm(1.0,0,(n-1.0)/3.0+r*.8)*.95; erde=np.maximum(erde,sm(.62,.95,sl+r*.10)*(0 if ID=='gartenteich' else .9)); te=next((q for q in S['deko'] if q['typ']=='teich'),None); ha=next((q[1:] for q in S['ddeko'] if q[0]=='haus'),None); d3=np.zeros_like(X)
if ID=='gartenteich': d3=sm(.60,.90,sl+r*.08); erde=np.maximum(erde*(1-d3),sm(.6,-.4,bil(H,X,Z)+r*.3))
if SAND: e=(np.abs(X)/(S['T'][0]-6))**3*0+np.hypot(X/(S['T'][0]-6),Z/(S['T'][1]-6))**3+np.maximum(np.abs(X)/(S['T'][0]-8),np.abs(Z)/(S['T'][1]-8))**8*.6; d3=sm(1.85,1.45,e+r*.16); erde=erde*(1-d3); laub=laub*(1-d3)
if ha: h_=sm(3,0,np.maximum(np.abs(X-ha[0])-ha[2],np.abs(Z-ha[1])-ha[3])); erde=np.maximum(erde,h_)
laub=laub*(1-erde*.55)*(1-d3); cv2.imwrite(O+'maske.webp',np.clip(np.stack([d3,erde,laub],2)*255,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
# ---- Netze ----
P=Pack(); teile=[]; bilder=set(); KT=['gras','laub','erde','fels','blaetter']+(['sandb'] if SAND else [])
def kachel(n):
    if n in bilder: return
    bilder.add(n); f={'sandb':'sand'}.get(n,n); im=cv2.imread(G+f+'.png',-1 if n=='blaetter' else 1)
    if n=='sand': im=np.clip(cv2.imread(G+'sand.png').astype(np.float32)*np.array([.60,.83,1.0]),0,255).astype(np.uint8)
    if n=='blaetter':
        a=im[:,:,3].astype(np.float32)/255; k=im[:,:,:3].astype(np.float32); w=a.copy(); f_=k*a[...,None]
        for s in(2,5,12,30): ww=cv2.GaussianBlur(a,(0,0),s); ff=cv2.GaussianBlur(k*a[...,None],(0,0),s)/np.maximum(ww,1e-4)[...,None]; m=(w<.02)&(ww>.004); k[m]=ff[m]; w=np.maximum(w,m*1.)
        im=np.dstack([np.clip(k,0,255),im[:,:,3]]).astype(np.uint8)
    elif n=='sandb': im=np.clip(im.astype(np.float32)*np.array([.72,.93,1.03]),0,255).astype(np.uint8)
    elif im.shape[0]>1024: im=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)
    cv2.imwrite(Q+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,90 if n=='blaetter' else 84])
[kachel(n) for n in KT]
def netz(name,arr):      # arr: Liste (Daten, Art); Ecken zusammenfassen
    by=[a.view(np.uint8).reshape(len(a),-1) for a in arr]; key=np.ascontiguousarray(np.hstack(by)); kv=key.view(np.dtype((np.void,key.shape[1]))).ravel(); _,ix,inv=np.unique(kv,return_index=True,return_inverse=True); od=np.argsort(np.argsort(ix)); ix=np.sort(ix); inv=od[inv.ravel()]; return dict(n=len(ix),a=[P.put(np.ascontiguousarray(a[ix])) for a in arr],idx=P.put(inv.astype(np.uint32)),ni=len(inv))
def lage(p): lo=p.min(0); ex=np.maximum(np.ptp(p,axis=0),1e-3); return np.hstack([np.round((p-lo)/ex*65535),np.zeros((len(p),1))]).astype(np.uint16),lo.tolist(),ex.tolist()
spiel=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1); i8=lambda n:np.hstack([np.round(np.clip(n,-1,1)*127),np.zeros((len(n),1))]).astype(np.int8); u8=lambda x:np.hstack([np.clip(x*255+.5,0,255),np.zeros((len(x),1))]).astype(np.uint8)
FE={}; tot=0
for f in sorted(os.listdir(G)):
    if f.startswith(ID+'_fest_'):
        k=f[len(ID)+6:-4]; v=np.load(G+f); v=np.nan_to_num(v); p,lo,ex=lage(spiel(v[:,:3])); uv=v[:,6:8].copy(); t=uv.reshape(-1,3,2); t-=np.floor(t.min(1,keepdims=True)); uv=t.reshape(-1,2); l=v[:,11:14]
        # Licht je Ort und Normale glätten
        e=netz('f_'+k,[p,i8(spiel(v[:,3:6])),np.round(uv*512).astype(np.int16),u8(srgb(np.clip(v[:,8:11]/1.6,0,1))),u8(np.sqrt(np.clip(l/SKALA,0,1)))]); e.update(lo=lo,ext=ex); FE[k]=e; tot+=e['ni']//3
        if k[0]=='k' and k[1:].isdigit(): im=cv2.imdecode(np.frombuffer(base64.b64decode(D['karten'][int(k[1:])]['u'].split(',')[1]),np.uint8),1); cv2.imwrite(O+k+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,90]); e['bild']=k
        else: kachel(k); e['bild']='../garten/'+k
ST={}
for f in sorted(os.listdir(G)):
    if f.startswith(ID+'_road_'): k=f[len(ID)+6:-4]; v=np.load(G+f); p,lo,ex=lage(spiel(v[:,:3])); art=k[2:].replace('_w',''); kachel(art); e=netz(k,[p,i8(spiel(v[:,3:6])),np.round(np.clip(v[:,6:8],0,1)*65535).astype(np.uint16),v[:,8:10].astype(np.float32),v[:,10:11].astype(np.float32)]); e.update(lo=lo,ext=ex,art=art,weg=k.endswith('_w')); ST[k]=e; tot+=e['ni']//3
print('Dreiecke',tot,{k:e['ni']//3 for k,e in FE.items()})
f4=lambda a:P.put(np.ascontiguousarray(a.astype(np.float32))); pfl={k:[f4(PF[k]),len(PF[k])] for k in('KR','FE','BU','FARN','LAUB','LAMPE')}
# ---- Sonnenflecken auf der Bahn: Tabelle fürs Kart und Ansatzpunkte der Lichtstrahlen ----
lum=st@np.array([.3,.6,.1],np.float32); h,w=lum.shape; l2=cv2.GaussianBlur(lum,(0,0),3); RL,RE=inf['rl'],inf['reihen']
def hell(k,i,u): s=inf['ver'][k]+i; r_=s//RL; return l2[min(h-1,int((1-(r_+.04+.92*u)/RE)*h)),min(w-1,int((s-r_*RL+4)/(RL+9)*w))]
ke=[S['P']]+[q['p'] for q in S['W']]; tabs=[np.array([hell(k,i,(s+.5)/5) for i in range(0,len(K),2) for s in range(5)]) for k,K in enumerate(ke)]; al=np.concatenate(tabs); hi,lo=np.percentile(al,92),np.percentile(al,8); print('Licht %.2f..%.2f, im Schatten'%(lo,hi),(al<(lo+hi)/2).mean().round(2)); sk=lambda t:[int(x) for x in np.clip((t-lo)/(hi-lo)*99,0,99)]
bl=cv2.GaussianBlur(b@np.array([.3,.6,.1],np.float32),(0,0),2.5); bh,bw=bl.shape; bm=cv2.GaussianBlur(bl,(0,0),22); sv=np.array([inf['sonne'][0],inf['sonne'][2],-inf['sonne'][1]]); ku=[]
T0=S['T']; cand=[]
for j in range(4,bh-4,3):
    for i in range(4,bw-4,3):
        v=bl[j,i]; x=x0+(i+.5)/bw*WX; z=z0+(j+.5)/bh*WZ
        if v>.62*hi and bm[j,i]<.93*hi and abs(x)<T0[0]+20 and abs(z)<T0[1]+20: cand.append(((v-bm[j,i])*(.4+.6*np.random.default_rng(j*4001+i).random()),x,z))
cand.sort(reverse=True)
for d_,x,z in cand:
    if len(ku)>=(90 if not SAND else 34): break
    nn=float(bil(near,x,z)); 
    if nn>38 or any(np.hypot(q[0]-x,q[2]-z)<17 for q in ku): continue
    y=float(bil(H,x,z)); ku.append([x,y,z,float(2.2+3.2*np.random.default_rng(len(ku)).random()),float(46+30*((x*.13)%1)),float(min(1,.45+d_/hi))])
print('Strahlen',len(ku),'von',len(cand)); pfl['STRAHL']=[f4(np.array(ku)),len(ku)]
bn=[('../garten/'+q) for q in sorted(bilder)]+[e['bild'] for e in FE.values() if e['bild'][0]=='k']
P.save(O,dict(garten=dict(fest=FE,strasse=ST,pfl=pfl,skala=SKALA),bilder=bn,thema=dict(sonne=inf['sonne'],licht=inf['licht']),sonne=sk(tabs[0]),wege=[sk(t) for t in tabs[1:]])); print(ID,sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'KB, gemeinsam',sum(os.path.getsize(Q+f) for f in os.listdir(Q))//1024,'KB')
