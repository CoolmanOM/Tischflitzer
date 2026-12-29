# ===== Gartenstrecken: Geometrie aus dem Spiel übernehmen, Bäume und Steine neu bauen, Licht durchs Blätterdach berechnen =====
import sys,time,os,json,random; sys.path.insert(0,'/home/claude/kart/bl'); from landlib import *; import bmesh, cv2
from mathutils.bvhtree import BVHTree
ID=sys.argv[1]; MODUS=sys.argv[2] if len(sys.argv)>2 else 'voll'; G='/home/claude/kart/bl/garten/'; O=G+ID+'_'; t0=time.time(); log=lambda *a:print(round(time.time()-t0),*a,flush=True)
D=json.load(open(G+ID+'.json')); RAW=open(G+ID+'.bin','rb').read(); S=D['S']; HB=S['HALF']; TX,TZ=S['T']; rg=np.random.default_rng(7); random.seed(7)
F32=lambda q:np.frombuffer(RAW,np.float32,q[1],q[0]); U32=lambda q:np.frombuffer(RAW,np.uint32,q[1],q[0])
L=S['land']; nx,nz,c0=L['nx'],L['nz'],L['c']; H=F32(L['H']).reshape(nz,nx).copy(); near=F32(L['near']).reshape(nz,nx).copy(); x0,z0=L['x0'],L['z0']; WX=(nx-1)*c0; WZ=(nz-1)*c0; SAND=ID=='sandburg'
def bil(A,x,z,c=c0):
    u=np.clip((np.asarray(x)-x0)/c,0,A.shape[1]-1.001); v=np.clip((np.asarray(z)-z0)/c,0,A.shape[0]-1.001); i=u.astype(int); j=v.astype(int); a=u-i; b=v-j; return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
land=lambda x,z:float(bil(H,x,z)); ab=lambda x,z:float(bil(near,x,z)); BL3=lambda v:np.stack([v[...,0],-v[...,2],v[...,1]],-1)
SO=dict(sonne={'baumhaus':(-.62,.80,.50),'gartenteich':(-.60,.80,-.42),'laube':(.62,.80,.46),'sandburg':(-.62,.86,.42)}[ID],stark=6.0 if not SAND else 5.0,farbe=(1.,.875,.66),himmel=(.60,.74,.92),hs=1.25 if not SAND else .95,boden=(.22,.22,.10),winkel=1.1)
sv=np.array(SO['sonne']); sv=sv/np.linalg.norm(sv); teich=next((q for q in S['deko'] if q['typ']=='teich'),None); haus=next((q[1:] for q in S['ddeko'] if q[0]=='haus'),None)
sc=neu(); sc.cycles.use_adaptive_sampling=False
# ---- Sammler: Dreiecke je Oberfläche ----
class Teil:
    def __init__(s): s.P=[];s.N=[];s.U=[];s.C=[]
    def add(s,p,n,u,c): s.P.append(np.asarray(p,np.float32));s.N.append(np.asarray(n,np.float32));s.U.append(np.asarray(u,np.float32));s.C.append(np.broadcast_to(np.asarray(c,np.float32),(len(p),3)))
T={}; teil=lambda k:T.setdefault(k,Teil())
ZZ={}
def ausbm(o,key,farbe,uvf=None,maxl=7.,farbf=None):  # Blender-Objekt (Weltlage schon drin) in Dreiecke mit Normalen, UV und Farbe
    me=o.data; me.calc_loop_triangles(); nl=len(me.loops); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); no=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); nt=len(me.loop_triangles); tl=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',tl); p=co[vi[tl]]; n=no[tl]
    if uvf is not None: u=uvf(p,n)
    elif me.uv_layers: u=np.empty(nl*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,2)[tl]
    else: u=wuerfel(p,n)
    q_=(globals().get('nm') or '')+' '+str((globals().get('e') or {}).get('typ'))+' '+str((globals().get('e') or {}).get('n','')); ZZ[q_]=ZZ.get(q_,0)+len(p)//3
    teil(key).add(p,n,u,farbf(p,n) if farbf else farbe); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
def wuerfel(p,n,s=10.,lang=None):
    f=np.abs(np.cross(p.reshape(-1,3,3)[:,1]-p.reshape(-1,3,3)[:,0],p.reshape(-1,3,3)[:,2]-p.reshape(-1,3,3)[:,0])).repeat(3,0); a=f.argmax(1); u=np.empty((len(p),2),np.float32); lang=2 if lang is None else lang
    for k in range(3): i,j=[q for q in range(3) if q!=k]; i,j=(j,i) if j==lang else (i,j); m=a==k; u[m]=np.stack([p[m,i],p[m,j]],1)/s
    return u
def netz(v,f,name='n',glatt=None,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in v],[],[tuple(int(i) for i in q) for q in f]); me.update()
    if uv is not None: l=me.uv_layers.new(name='tile'); l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if glatt: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    return o
def feiner(o,maxl,kante=None,bev=0.,seg=2):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0012); bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if all(e.is_manifold for e in bm.edges) else None
    if bev: 
        e=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.6]
        if e: bmesh.ops.bevel(bm,geom=e,offset=bev,segments=seg,profile=.6,affect='EDGES',clamp_overlap=True)
    for _ in range(5):
        e=[e for e in bm.edges if e.calc_length()>maxl]
        if not e: break
        bmesh.ops.subdivide_edges(bm,edges=e,cuts=1,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    w=kante if kante is not None else .75
    for f in bm.faces: f.smooth=True
    for e in bm.edges: e.smooth=not(e.is_manifold and e.calc_face_angle(0)>w)
    bm.to_mesh(o.data); bm.free(); o.data.update()
holzton=lambda h:(lambda c:.45*c[0]>c[2]*1.02 and c[0]>c[1]>c[2] and c[0]<.75)(lin(h)); BRAUN={'#c98f56','#b97a48','#a5703c','#5a3a26','#7a5236','#e0b67c','#d29a5c','#c98a4b','#8a643a','#e0bd8a','#b98850','#6b4a2c','#b98f5e','#7d5a38','#a87c4a','#8a5a32','#c79a58','#c7883f','#8f7350','#7d6244','#f1d2a2','#8a6a3c'}
# ---- Neue Formen: Stamm, Stein ----
def stamm(b,seg,hoch,fein=1.):
    x,y,z,r,h,a=b; g=np.random.default_rng(int(abs(x*31+z*17))%99991); kw=g.integers(5,8); ph=g.random()*6.28; t=np.linspace(0,1,hoch+1)**1.7; w=np.arange(seg+1)/seg*6.2832; W_,T_=np.meshgrid(w,t); hy=T_*h; fuss=np.exp(-hy/(r*1.15)); rippe=np.maximum(0,np.cos(W_*kw+ph+.5*np.sin(W_*2+ph)))**1.5
    R=r*(1.02-.42*T_+fuss*(.42+1.15*rippe))*(1+.05*np.sin(W_*3+hy*.06+ph)+.035*np.sin(W_*7-hy*.11)+.02*np.sin(W_*13+hy*.5)); bx=np.sin(hy*.021+ph)*r*.45*np.minimum(1,hy/30); bz=np.cos(hy*.018+ph*2)*r*.4*np.minimum(1,hy/30); X=x+bx+np.cos(W_)*R; Z=z+bz+np.sin(W_)*R; B=np.array([[land(X[0,i],Z[0,i])-1.6 for i in range(seg+1)]]); Yy=y-1+hy; Yy=Yy*(1-fuss**2*.9)+B*fuss**2*.9
    v=np.stack([X,-Z,Yy],-1).reshape(-1,3); n=max(1,round(6.2832*r/11)); ui=np.stack([W_/6.2832*n,hy/13],-1).reshape(-1,2); i=np.arange((hoch+1)*(seg+1)).reshape(hoch+1,seg+1); f=np.stack([i[:-1,1:],i[:-1,:-1],i[1:,:-1],i[1:,1:]],-1).reshape(-1,4); P=v[f]; nn=np.cross(np.gradient(v.reshape(hoch+1,seg+1,3),axis=1),np.gradient(v.reshape(hoch+1,seg+1,3),axis=0)); nn[:,0]=nn[:,-1]=nn[:,0]+nn[:,-1]; nn=nn/np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-9); mitte=np.stack([x+bx,-(z+bz),Yy],-1); nn*=np.sign(np.sum(nn*(v.reshape(nn.shape)-mitte),-1,keepdims=True)+1e-9); nn=nn.reshape(-1,3); tri=f[:,[0,1,2,0,2,3]].reshape(-1); fa=np.array(lin(['#c9b69c','#d8c5a8','#bba68b'][int(g.integers(0,3))]))*1.35; mo=np.clip(1.1-hy/(r*2.4),0,1).reshape(-1)[tri]*.55; c=fa[None]*(1-mo[:,None])+np.array([.42,.60,.22])[None]*mo[:,None]; teil('rinde').add(v[tri],nn[tri],ui[tri],c)
STEINE=[]
for k in range(6):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3); o=bpy.context.object; g=np.random.default_rng(k+3); eb=[(norm(g.normal(size=(1,3)))[0],.62+.26*g.random()) for _ in range(9)]
    for v in o.data.vertices:
        p=np.array(v.co); 
        for q,d in eb: s=p@q; p=p-q*max(0,s-d)*.85
        v.co=p*(1+.03*math.sin(p[0]*7+k)*math.cos(p[1]*6))
    o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.data.update(); o.data.calc_loop_triangles(); co=np.array([v.co for v in o.data.vertices]); no=np.array([v.normal for v in o.data.vertices]); ti=np.array([t.vertices for t in o.data.loop_triangles]).reshape(-1); STEINE.append((co[ti],no[ti])); bpy.data.objects.remove(o)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2); o=bpy.context.object; o.data.calc_loop_triangles(); co=np.array([v.co for v in o.data.vertices]); ti=np.array([t.vertices for t in o.data.loop_triangles]).reshape(-1); GRSTEIN=(co[ti],co[ti]); bpy.data.objects.remove(o)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1); o=bpy.context.object; o.data.calc_loop_triangles(); co=np.array([v.co for v in o.data.vertices]); ti=np.array([t.vertices for t in o.data.loop_triangles]).reshape(-1); KLSTEIN=(co[ti],co[ti]); bpy.data.objects.remove(o)
def stein(M,c,k,klein=False):
    p,n=STEINE[k%6]; 
    if klein: p,n=KLSTEIN if np.linalg.norm(np.array(M)[:3,0])<2.3 else GRSTEIN; g=1-.14*np.sin(p[:,:1]*2.7+k)*np.cos(p[:,1:2]*3.1+k*2); p=p*g
    A=np.array(M)[:3,:3]; q=p@A.T+np.array(M)[:3,3]; m=norm(n@np.linalg.inv(A)); mo=np.clip(m[:,1]*1.5-.55+.3*np.sin(q[:,0]*.9+q[:,2]*.7),0,.8)[:,None]*(0 if SAND else 1); f=np.array(c)[None]*(1-mo)+np.array([.30,.42,.13])[None]*mo; b=BL3(q); teil('putz').add(b,BL3(m),wuerfel(b,b,6.),f)
# ---- Straße: Bahn und Nebenwege in Streifen fürs Licht ----
ketten=[(np.array(S['P']),None)]+[(np.array(w['p']),w) for w in S['W']]; ver=[];s_=0
for P_,w in ketten: ver.append(s_); s_+=len(P_)+6
RL=980; REIHEN=math.ceil(s_/RL); LW=3072; LH=int(math.ceil(REIHEN*64/64)*64+0); LH=REIHEN*96; log('Straße',s_,'Einheiten,',REIHEN,'Reihen, Licht',LW,LH)
def lichtuv(k,i,u): s=ver[k]+i; r=(s//RL); return np.stack([(s-r*RL+4)/(RL+9),(r+.04+.92*u)/REIHEN],-1),r
ROAD={}
def strasse(e):
    p=F32(e['p']).reshape(-1,6,3); uv=F32(e['uv']).reshape(-1,6,2); t=e['name'][2:].replace('_w',''); weg=e['name'].endswith('_w'); per=40 if t=='latten' else 20; i=np.round(uv[:,0,1]*per).astype(int); k=np.zeros(len(p),int)
    if weg:
        best=np.full(len(p),1e9)
        for q in range(1,len(ketten)): 
            K=ketten[q][0]; ok=i<len(K)-1; d=np.where(ok,np.hypot(K[np.minimum(i,len(K)-1),0]-p[:,[0,1,2]].mean(1)[:,0],K[np.minimum(i,len(K)-1),2]-p[:,[0,1,2]].mean(1)[:,2]),1e9); m=d<best; best[m]=d[m]; k[m]=q
    ii=np.stack([i,i+1,i+1,i,i+1,i],1); u=uv[:,:,0]; s=np.array(ver)[k]+i; r=s//RL; lu=np.stack([(np.array(ver)[k][:,None]+ii-r[:,None]*RL+4)/(RL+9),(r[:,None]+.04+.92*u)/REIHEN],-1); w=np.array([HB if ketten[q][1] is None else 0 for q in range(len(ketten))])[k][:,None]*np.ones((1,6)); 
    for q in range(1,len(ketten)): m=k==q; K=ketten[q][0]; w[m]=K[np.minimum(ii[m],len(K)-1),10]
    b=BL3(p).reshape(-1,3,3); n=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]); n=norm(n); um=n[:,2]<0; n[um]*=-1; Z6=lambda q:q.reshape(-1,3,q.shape[-1]); A=np.concatenate([b,n[:,None].repeat(3,1),Z6(lu),Z6(uv),Z6(w[:,:,None])],2); A[um]=A[um][:,[0,2,1]]; ROAD.setdefault(e['name'],[]).append(A.reshape(-1,11))
# ---- Durch den Export gehen ----
KRONE=[];FERN=[];BUSCH=[];BLUME=[];SCHILF=[];STAMM=[];KARTEN={}; rest={}; nach=False; aus_=[]
for e in D['netze']:
    nm=e['name']; M=np.array(e['m']).reshape(4,4).T
    if nm=='boden': nach=True; bf=F32(e['c']).reshape(-1,3); continue
    if nm.startswith('b_'): strasse(e); continue
    if nm in('schild','teich','fall','gras'): continue
    P_=F32(e['p']).reshape(-1,3); I_=U32(e['i']) if e['i'] else np.arange(len(P_)); MI=[M]
    if 'n' in e: MI=[M@q.reshape(4,4).T for q in F32(e['im']).reshape(-1,16)]; IC=F32(e['ic']).reshape(-1,3) if 'ic' in e else None
    m0=np.mean([(m@np.append(P_.mean(0),1))[:3] for m in MI[:50]],0)
    if not nach and ('n' in e or abs(m0[0])>TX+36 or abs(m0[2])>TZ+36 or np.ptp(P_[:,0])>400): aus_.append(nm or e['typ']+e['farbe']); continue
    if nm in('krone','klein','blume','schilf','stamm','blatt'):
        for j,m in enumerate(MI):
            s=np.linalg.norm(m[:3,0]); q=[*m[:3,3],s,j]
            if nm=='krone': KRONE.append(q)
            elif nm=='klein': (FERN if s>11 else BUSCH).append(q)
            elif nm=='blatt': BUSCH.append([q[0],q[1]-.1,q[2],s*.95,j])
            elif nm=='blume': BLUME.append(q)
            elif nm=='schilf': SCHILF.append(q)
            else: STAMM.append([m[0,3],m[1,3],m[2,3],s,np.linalg.norm(m[:3,1]),j])
        continue
    if nm in('stein','fels') or e['name']=='ding_rock':
        for j,m in enumerate(MI):
            if nm=='ding_rock': A=(P_@M[:3,:3].T+M[:3,3]); c=(A.max(0)+A.min(0))/2; d=(A.max(0)-A.min(0))/2; m=np.diag([d[0],d[1],d[2],1.]); m[:3,3]=c
            stein(m,(IC[j] if 'n' in e and IC is not None else lin(e['farbe']))*np.array([1.,.97,.92]),j+int(abs(m[0,3])),klein=nm=='stein')
        continue
    for j,m in enumerate(MI):
        fc=np.array(IC[j] if 'n' in e and IC is not None else lin(e['farbe'])); fc=np.clip(fc,.012,.92); v=P_@m[:3,:3].T+m[:3,3]; b=BL3(v); f=I_.reshape(-1,3); ar=np.linalg.norm(np.cross(b[f[:,1]]-b[f[:,0]],b[f[:,2]]-b[f[:,0]]),axis=1); f=f[ar>1e-6]
        if not len(f): continue
        if np.linalg.det(m[:3,:3])<0: f=f[:,::-1]
        if nm=='unten':      # Kanten der Naturwege weglassen, die fransen aus
            q=v.reshape(-1,6,3); weg_=(np.abs(q[:,0,1]-q[:,5,1]-1.4)<.012)&(np.hypot(q[:,0,0]-q[:,5,0],q[:,0,2]-q[:,5,2])<.01); q=q[~weg_]
            if not len(q): continue
            v=q.reshape(-1,3); b=BL3(v); f=np.arange(len(v)).reshape(-1,3)
        if nm=='haut':
            q=np.arange(len(P_)//6); st=q//9; mm=q%9; uu=np.stack([np.stack([mm/9*3,st/13.],1),np.stack([mm/9*3,(st+1)/13.],1),np.stack([(mm+1)/9*3,(st+1)/13.],1),np.stack([mm/9*3,st/13.],1),np.stack([(mm+1)/9*3,(st+1)/13.],1),np.stack([(mm+1)/9*3,st/13.],1)],1).reshape(-1,2); o=netz(b,np.arange(len(b)).reshape(-1,3),uv=uu); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.002); [setattr(q,'smooth',True) for q in bm.faces]; bm.to_mesh(o.data); bm.free(); ausbm(o,'rinde',np.array([.86,.72,.55])); continue
        if e['karte']>=0 and nm!='riesenstamm' :
            K=e['karte']; r_=D['karten'][K]['r']; uv=F32(e['uv']).reshape(-1,2)*np.array(r_); n_=np.cross(b[f[:,1]]-b[f[:,0]],b[f[:,2]]-b[f[:,0]]); o=netz(b,f,uv=uv[f.ravel()]); feiner(o,9.,.75) if e['typ']!='PlaneGeometry' or np.ptp(b,0).max()>40 else None; ausbm(o,'k%d'%K,fc); continue
        o=netz(b,f); box=e['typ']=='BoxGeometry'; gr=np.sort(np.ptp(v,0)); d=np.ptp(b,0)
        if nm=='riesenstamm':
            cx,_,cz=[q for q in S['ddeko'] if q[0]=='baum'][0][1:4] if 0 else (v[:,0].mean(),0,v[:,2].mean()); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.01); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=1,use_grid_fill=True)
            for q in bm.verts: a=math.atan2(q.co.y+cz,q.co.x-cx); k=1+.035*math.sin(a*17+q.co.z*.05)+.02*math.sin(a*31-q.co.z*.12)+.02*math.sin(q.co.z*.3+a*5); q.co.x=cx+(q.co.x-cx)*k; q.co.y=-cz+(q.co.y+cz)*k
            [setattr(q,'smooth',True) for q in bm.faces]; bm.to_mesh(o.data); bm.free(); RI=(cx,cz)
            def uvr(p,n): a=np.arctan2(p[:,1]+cz,p[:,0]-cx).reshape(-1,3); a=np.where(a-a[:,:1]>3.14,a-6.2832,np.where(a-a[:,:1]<-3.14,a+6.2832,a)); return np.stack([a.ravel()/6.2832*16,p[:,2]/16],1)
            def fr(p,n): mo=np.clip(1-p[:,2]/34,0,1)[:,None]*.6; return np.array([1.05,.88,.68])*(1-mo)+np.array([.42,.60,.22])*mo
            ausbm(o,'rinde',None,uvr,farbf=fr); continue
        if nm=='ast': feiner(o,14.); ausbm(o,'rinde',np.array([1.05,.88,.68]),lambda p,n:wuerfel(p,n,12.)); continue
        key='holz' if e['farbe'] in BRAUN or (box and holzton(e['farbe'])) or (not nm and ID=='laube' and e['typ'] in('BufferGeometry','CylinderGeometry','BoxGeometry')) else 'putz'
        if e['farbe']=='#8fc95a' or nm in('ding_ball','ding_gnome','ding_ladybug','ding_can','ding_pot','ding_mushroom','ding_snail'): key='putz'
        if ID=='baumhaus' and e['typ']=='BufferGeometry' and nm!='unten': key='rinde'; fc=np.array([1.15,.92,.68])
        if 'n' in e and ID=='sandburg' and box: key='holz'; fc=np.minimum(1,fc*1.05)
        if nm=='unten': key='holz' if ID!='baumhaus' else 'putz'
        if key=='holz': fc=np.minimum(1,fc*1.25)
        duenn='n' in e and e['typ']=='CylinderGeometry'; dk=0 if duenn else min(gr[0]*.22,.45) if box or e['typ']=='ExtrudeGeometry' else (min(.35,gr[0]*.1) if e['typ']=='CylinderGeometry' and gr[0]>1.2 else 0); feiner(o,22. if duenn else 8. if d.max()>30 else 5.,.75,dk,2 if d.max()>8 else 1)
        if SAND and e['farbe'] in('#ecd090','#dcbb78'): ausbm(o,'sandb',np.array([.98,.95,.9]) if e['farbe']=='#ecd090' else np.array([.88,.82,.74]),lambda p,n:wuerfel(p,n,12.)); continue
        ausbm(o,key,fc,lambda p,n:wuerfel(p,n,11. if key=='holz' else 9.,lang=int(np.argmax(d)) if key=='holz' else None))
log(sorted(ZZ.items(),key=lambda q:-q[1])[:12]); sys.exit() if MODUS=='zahl' else 0; log('Weggelassen',sorted(set(aus_))[:30]); log('Kronen',len(KRONE),'Wald',len(FERN),'Büsche',len(BUSCH),'Stämme',len(STAMM))
gross={(round(b['x'],1),round(b['z'],1)) for b in S['baeume']}
for b in STAMM: g=(round(b[0],1),round(b[2],1)) in gross; stamm(b,34 if g else 11,22 if g else 7)
# Rasch noch mehr Bodenleben: Farne und Blumen an schattigen Stellen, einzelne Blätter auf Weg und Wiese
RK=np.vstack([np.hstack([q[0][:,:3],(q[0][:,10:11] if q[1] else np.full((len(q[0]),1),HB))]) for q in ketten])
def frei(x,z,r): 
    if ab(x,z)<r or teich and math.hypot((x-teich['x'])/teich['rx'],(z-teich['z'])/teich['rz'])<1.04 or haus and abs(x-haus[0])<haus[2]+3 and abs(z-haus[1])<haus[3]+3: return False
    return all(math.hypot(p[1]-x,p[2]-z)>p[3]+1 for p in S['props'])
FARN=[]; v=0
while len(FARN)<(0 if SAND else 620) and v<20000:
    v+=1; x=rg.uniform(-TX-20,TX+20); z=rg.uniform(-TZ-20,TZ+20); q=min((math.hypot(x-b['x'],z-b['z'])-b['r'] for b in S['baeume']),default=99); s=rg.uniform(2.6,5.6)
    if frei(x,z,s*.55+.6) and rg.random()<(.95 if 1.5<q<16 else .28): FARN.append([x,land(x,z)-.15,z,s,int(rg.integers(0,2))+6])
v=0; NB=len(FARN)
while len(FARN)-NB<(60 if SAND else 330) and v<9000:
    v+=1; x=rg.uniform(-TX,TX); z=rg.uniform(-TZ,TZ); g=math.sin(x*.05+math.sin(z*.04)*2)+math.cos(z*.06-x*.02)
    if frei(x,z,1.6) and ab(x,z)<45 and g>.25: FARN.append([x,land(x,z)-.1,z,rg.uniform(2.2,3.6),12+int(3*((x*.013+z*.017)%1))])
FARN+=[[q[0],q[1]-.1,q[2],q[3]*2.2,11] for q in SCHILF]
LAUB=[]; ns=350 if SAND else 1700
while len(LAUB)<ns:
    if rg.random()<.45: q=RK[rg.integers(0,len(RK))]; e=rg.choice([-1,1])*q[3]*(1-rg.random()**2.2*.9); a=rg.random()*6.28; x=q[0]+math.cos(a)*e; z=q[2]+math.sin(a)*e; 
    else: x=rg.uniform(-TX,TX); z=rg.uniform(-TZ,TZ)
    if teich and math.hypot((x-teich['x'])/teich['rx'],(z-teich['z'])/teich['rz'])<1.0 and ab(x,z)>0: continue
    d=np.hypot(RK[:,0]-x,RK[:,2]-z); j=np.argmin(d+np.abs(RK[:,1]-land(x,z))*.2); y=land(x,z)
    if d[j]<RK[j,3]+1 and RK[j,1]>y+1.4: continue
    LAUB.append([x,y+.24,z,rg.uniform(.55,1.15),rg.random()*6.28,int(rg.integers(0,4))])
# ---- Blender-Szene fürs Licht ----
def farbmat(name,rough=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=0; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='f'; nt.links.new(a.outputs[0],b.inputs[0]); return m
mv=farbmat('v'); GF={'rinde':(.30,.21,.14),'holz':(.80,.76,.70),'putz':(.85,.85,.85),'sandb':(.80,.62,.34)}
def dreiecke(P,C,name,N=None,uv=None):
    n=len(P); me=bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(n); me.loops.foreach_set('vertex_index',np.arange(n,dtype=np.int32)); me.polygons.add(n//3); me.polygons.foreach_set('loop_start',np.arange(n//3,dtype=np.int32)*3); me.update(calc_edges=True)
    a=me.color_attributes.new('f','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.hstack([C,np.ones((n,1))]).astype(np.float32).ravel())
    if uv is not None: l=me.uv_layers.new(name='licht'); l.data.foreach_set('uv',uv.astype(np.float32).ravel())
    if N is not None: me.polygons.foreach_set('use_smooth',np.ones(n//3,bool)); me.normals_split_custom_set([tuple(q) for q in N])
    me.materials.append(mv); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
FEST={}
for k,t in T.items():
    P=np.concatenate(t.P);N=norm(np.concatenate(t.N));U=np.concatenate(t.U);C=np.concatenate(t.C); f=np.array(GF.get(k,(.6,.6,.6))); FEST[k]=[P,N,U,C,dreiecke(P,np.clip(C*f,0,1),k,N)]; log(k,len(P)//3,'Dreiecke')
xs=x0+np.arange(nx)*c0; zs=z0+np.arange(nz)*c0; X,Z=np.meshgrid(xs,zs); vv=np.stack([X,-Z,H],2).reshape(-1,3); i=np.arange(nx*nz).reshape(nz,nx); f=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[1:,:-1],i[:-1,1:],i[:-1,:-1]],2).reshape(-1); uv=np.stack([(vv[:,0]-x0)/WX,1-(-vv[:,1]-z0)/WZ],1)[f]
gx=np.gradient(H,c0,axis=1); gz=np.gradient(H,c0,axis=0); bn=norm(np.stack([-gx,gz,np.ones_like(H)],2).reshape(-1,3)); boden=dreiecke(vv[f],bf[f],'boden',bn[f],uv)
ST=np.concatenate([np.concatenate(q) for q in ROAD.values()]); so_=np.array({'baumhaus':(.36,.22,.12),'gartenteich':(.46,.32,.19),'laube':(.52,.36,.2),'sandburg':(.72,.53,.28)}[ID]); road=dreiecke(ST[:,:3],np.tile(so_,(len(ST),1)),'strasse',ST[:,3:6],ST[:,6:8])
# Laubkugeln aus echten Blättern; der ferne Wald wirft keinen Schatten, damit die Sonne schräg hereinfällt
def laubkugel(n,gr,name,d,h):
    N=Netz(); p=norm(rg.normal(size=(n,3)))*(.55+.42*rg.random((n,1))**.6); l=norm(rg.normal(size=(n,3))); b=norm(np.cross(l,p+rg.normal(size=(n,3))*.6)); N.karte(p*np.array([1,1,.9]),l,b,np.full(n,gr)*rg.uniform(.7,1.3,n),np.full(n,gr*.6),mix(lin(d),lin(h),np.clip(.4+.4*p[:,2]+rg.normal(size=n)*.15,0,1))); o=N.objekt(name,blattmat('laub',.45)); o.hide_render=True; o.location=(0,0,-900); return o.data
DI={'baumhaus':95,'gartenteich':105,'laube':105,'sandburg':150}[ID]; LK=[laubkugel(DI,.36,'lk%d'%k,'#5d8f35','#a3c856') for k in range(3)]; LG=laubkugel(62,.30,'lg','#5d8f35','#a3c856'); LB=laubkugel(260,.34,'lb','#4f8231','#93bd4c')
def inst(me,q,s=None,schatten=True): o=bpy.data.objects.new('i',me); o.location=(q[0],-q[2],q[1]); g=s or q[3]; o.scale=(g,g,g*.92); o.rotation_euler=(0,0,q[4]*1.3); o.visible_shadow=schatten; sc.collection.objects.link(o); return o
nk=sum(1 for e in D['netze'] if e['name']=='krone' and e.get('n',0)>74) and next(e['n'] for e in D['netze'] if e['name']=='krone')
for j,q in enumerate(KRONE): inst(LK[int(q[4])%3] if j<nk else LG,q)
for q in FERN: inst(LK[int(q[4])%3],q,None,False)
for q in BUSCH:
    if q[3]>1.6: inst(LB,q)
if teich:
    bpy.ops.mesh.primitive_circle_add(vertices=64,radius=1,fill_type='NGON',location=(teich['x'],-teich['z'],-.4)); o=bpy.context.object; o.scale=(teich['rx']*1.03,teich['rz']*1.03,1); m=bpy.data.materials.new('w'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.08,.25,.28,1); o.data.materials.append(m); o.visible_shadow=False
LICHT['g']=SO; sonne=licht(sc,'g'); sonne.data.angle=math.radians(1.1)
# Lichterkette, wo die Bahn überdacht ist
LAMPEN=[]; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); hid=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('i')]
for o in hid: o.hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); letzt=-99
for i,q in enumerate(S['P']):
    if i-letzt<17 or q[7]: continue
    oben=[]
    for e in(-.72,0,.72):
        h=sc.ray_cast(dg,Vector((q[0]+math.cos(q[3])*e*HB,-(q[2]-math.sin(q[3])*e*HB),q[1]+e*HB*q[4]+2.5)),Vector((0,0,1)),distance=34); oben.append(h[1].z if h[0] else None)
    if sum(x is not None for x in oben)<2: continue
    e=.72 if len(LAMPEN)%2 else -.72; z=oben[2 if e>0 else 0]
    if z is None: e=-e; z=oben[2 if e>0 else 0]
    if z is None or z-q[1]<6.5: continue
    letzt=i; LAMPEN.append([q[0]+math.cos(q[3])*e*HB,min(z-1.1,q[1]+15),q[2]-math.sin(q[3])*e*HB,z])
for o in hid: o.hide_viewport=False
for x,y,z,_ in LAMPEN: pl_=bpy.data.lights.new('l','POINT'); pl_.energy=1500; pl_.color=(1.,.66,.30); pl_.shadow_soft_size=.7; o=bpy.data.objects.new('lampe',pl_); o.location=(x,-z,y); sc.collection.objects.link(o)
log('Lampen',len(LAMPEN))
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); s3=Vector((sv[0],-sv[2],sv[1]))
def sonnig(x,y,z,r,n=5):
    k=0
    for j in range(n): a=j*2.4; p=Vector((x+math.cos(a)*r*.45,-z+math.sin(a)*r*.45,y))+s3*r*1.05; k+=0 if sc.ray_cast(dg,p,s3,distance=260)[0] else 1
    return k/n
KR=np.array([[*q[:4],q[4],sonnig(*q[:4])] for q in KRONE]).reshape(-1,6); FE=np.array([[*q[:4],q[4],.65+.35*(((q[0]*.37+q[2]*.61)%1))] for q in FERN]).reshape(-1,6); BU=np.array([[*q[:4],q[4],sonnig(*q[:4],3)] for q in BUSCH]).reshape(-1,6); log('Kronen in der Sonne %.2f'%KR[:,5].mean() if len(KR) else '')
def kam(p,ziel,w=1.2,name='t',px=(1200,556),spp=24):
    cam=bpy.data.cameras.get('c') or bpy.data.cameras.new('c'); co=bpy.data.objects.get('c') or bpy.data.objects.new('c',cam); 
    if not co.users_collection: sc.collection.objects.link(co)
    sc.camera=co; cam.clip_end=6000; cam.angle=w; co.location=p; co.rotation_euler=(Vector(p)-Vector(ziel)).to_track_quat('Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=px; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.3; sc.render.filepath=f'/tmp/{name}.png'; bpy.ops.render.render(write_still=True)
if MODUS=='schau':
    P_=S['P']; N_=S['N']; kam((0,330,300),(0,-10,0),1.35,'g_luft')
    for n,fr_ in enumerate((.02,.33)): q=P_[int(S['START']+fr_*N_)%N_]; kam((q[0]-math.sin(q[3])*9,-(q[2]-math.cos(q[3])*9),q[1]+5),(q[0]+math.sin(q[3])*20,-(q[2]+math.cos(q[3])*20),q[1]+2),1.4,'g_%d'%n)
    log('Bilder'); sys.exit()
# ---- Backen ----
Qk=.35 if MODUS=='probe' else 1; BB={'DIRECT','INDIRECT'}
def backe(o,name,w,h,spp,m):
    im=bpy.data.images.new(name,w,h,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'; nt=mv.node_tree; n=nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); n.name='ziel'; n.image=im; [setattr(x,'select',False) for x in nt.nodes]; n.select=True; nt.nodes.active=n
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; sc.cycles.samples=spp; bpy.ops.object.bake(type='DIFFUSE',pass_filter=BB,margin=m); a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); np.save(O+name+'.npy',a.reshape(h,w,4)[:,:,:3].astype(np.float16)); bpy.data.images.remove(im); log(name,w,h)
def ecken(o,spp):
    me=o.data; a=me.color_attributes.new('l','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=a; me.attributes.active_color=a; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; sc.cycles.samples=spp; bpy.ops.object.bake(type='DIFFUSE',pass_filter=BB,target='VERTEX_COLORS'); a=me.color_attributes['l']; c=np.empty(len(me.loops)*4,np.float32); a.data.foreach_get('color',c); return c.reshape(-1,4)[:,:3]
road.visible_shadow=False; road.visible_diffuse=False
for k,(P,N,U,C,o) in FEST.items(): l=ecken(o,max(8,int(48*Qk))); np.save(O+'fest_'+k+'.npy',np.hstack([P,N,U,C,l]).astype(np.float32)); log('Licht',k)
g=lambda n:int(n*(1 if Qk==1 else .5)); backe(road,'strasse_licht',g(LW),g(LH),max(4,int(18*Qk)),3); lw=g(3072); backe(boden,'boden_licht',lw,int(lw*WZ/WX),max(4,int(14*Qk)),4)
for f_ in os.listdir(G):
    if f_.startswith(ID+'_road_'): os.remove(G+f_)
for k,q in ROAD.items(): np.save(O+'road_'+k+'.npy',np.concatenate(q).astype(np.float32))
np.savez(O+'pflanzen.npz',KR=KR,FE=FE,BU=BU,FARN=np.array(FARN),LAUB=np.array(LAUB),LAMPE=np.array(LAMPEN).reshape(-1,4)); json.dump(dict(sonne=[float(sv[0]),float(-sv[2]),float(sv[1])],licht=SO['farbe'],reihen=REIHEN,rl=RL,ver=ver,LW=LW,LH=LH),open(O+'info.json','w'))
kopf=S['P'][int(S['START'])]; cam=bpy.data.cameras.new('p'); cam.type='PANO'
try: cam.panorama_type='EQUIRECTANGULAR'
except Exception: cam.cycles.panorama_type='EQUIRECTANGULAR'
cam.clip_end=6000; co=bpy.data.objects.new('p',cam); co.location=(kopf[0],-kopf[2],kopf[1]+9); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=512; sc.render.resolution_y=256; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.5; sc.render.filepath=O+'umgebung.png'; bpy.ops.render.render(write_still=True); log('fertig')
