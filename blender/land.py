# Baut eine Rennstrecke auf, berechnet Licht für Boden und Bauten, sammelt Pflanzen und Umland
import sys,time; sys.path.insert(0,'/home/claude/kart/bl'); from landlib import *; from bauten import *
from mathutils.bvhtree import BVHTree
ID=sys.argv[1]; Q=float(sys.argv[2]) if len(sys.argv)>2 else 1; t0=time.time(); log=lambda *a:print(round(time.time()-t0),*a,flush=True); D=json.load(open(f'/home/claude/kart/bl/land/{ID}.json')); O=f'/home/claude/kart/bl/land/{ID}_'; sc=neu()
nx,nz,c0=D['nx'],D['nz'],D['c']; W=(nx-1)*c0; T=(nz-1)*c0; x0,z0=D['x0'],D['z0']; fx,fz,fc=D['fx'],D['fz'],D['fc']; B=np.array(D['B'],np.float32).reshape(fz,fx); near=np.array(D['near']).reshape(nz,nx); H=np.array(D['H']).reshape(nz,nx); HALF=D['HALF']; P=np.array(D['pts'])
def biline(A,c,x,z):
    u=np.clip((np.asarray(x)-x0)/c,0,A.shape[1]-1.001); v=np.clip((np.asarray(z)-z0)/c,0,A.shape[0]-1.001); i=u.astype(int); j=v.astype(int); a=u-i; b=v-j; return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
land=lambda x,z:float(biline(H,c0,x,z))
S=Bau(ID); S.boden=lambda x,y:land(x,-y)
def setz(x,z,th,h): S.T=Matrix.Translation((x,-z,h))@Matrix.Rotation(th,4,'Z')
LEN=dict(tribuene=15,haupttribuene=20,boxen=13,haupthaus=17,lkw=6.5,autos=4.4,camper=9)
for b in D['bauten']:
    ab=LEN.get(b['typ'],1e9); n=max(1,round(b['l']/ab)); l=b['l']/n
    for i in range(n):
        o=(i-(n-1)/2)*l; x=b['x']+math.cos(b['h'])*o; z=b['z']-math.sin(b['h'])*o; y=max(land(x+math.cos(b['h'])*e*l,z-math.sin(b['h'])*e*l) for e in((-.5,0,.5) if n>1 else (0,))); setz(x,z,b['h'],y); f=getattr(S,b['typ']); f(l,i,n,b['tief']) if b['typ']=='camper' else f(l,i,n)
for p in D['PROPS']:
    k=np.argmin((P[:,0]-p[1])**2+(P[:,2]-p[2])**2); th=math.atan2(-(p[1]-P[k,0])*-1,-(p[2]-P[k,2])*-1); th=math.atan2(P[k,0]-p[1],P[k,2]-p[2]); setz(p[1],p[2],th,land(p[1],p[2])); dict(tyres=S.reifen,billboard=S.werbung,flag=S.posten)[p[0]](p[3])
q=P[D['START']%D['N']]; setz(q[0],q[2],q[3],q[1]); S.startbruecke(HALF,q[4]); bauten=S.fertig('bauten'); bauten.data.calc_loop_triangles(); log('Bauten',len(bauten.data.loop_triangles),'Dreiecke, Zuschauer',len(S.leute))
# Boden
xs=x0+np.arange(fx)*fc; zs=z0+np.arange(fz)*fc; X,Z=np.meshgrid(xs,zs); v=np.stack([X,-Z,B],2).reshape(-1,3); i=np.arange(fx*fz).reshape(fz,fx); f=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],2).reshape(-1,4)
me=bpy.data.meshes.new('boden'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*4); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); u=me.uv_layers.new(name='licht'); uv=np.stack([(v[:,0]-x0)/W,1-(-v[:,1]-z0)/T],1)[f.ravel()]; u.data.foreach_set('uv',uv.astype(np.float32).ravel()); boden=bpy.data.objects.new('boden',me); sc.collection.objects.link(boden)
m=bpy.data.materials.new('boden'); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'/home/claude/kart/bl/land/{ID}_farbe2.png'); nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; nt.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; me.materials.append(m)
# Pflanzen: Art und Höhe je Baum, dazu Unterholz am Waldrand
r=np.random.default_rng(11); PF=[]
def art(i,s):
    k=i*7919%100
    if ID=='spielberg': return (2,12.5*s) if k<17 else ((0,20*s) if k<60 else (1,18*s))
    if ID=='spa': return (2,14*s) if k<12 else ((0,21*s) if k<58 else (1,19*s))
    if ID=='zandvoort': return (2,9*s) if k<10 else ((0,4.4*s) if k<45 else ((1,3.6*s) if k<78 else (3,3.*s)))
    return (0,11.5*s) if k<40 else ((1,10.5*s) if k<72 else ((2,9.5*s) if k<88 else (3,3.4*s)))
hin=np.array([[b['x'],b['z']] for b in D['baeume']])
frei=lambda x,z,ab:biline(near,c0,x,z)>HALF+ab and all(math.hypot(x-b['x'],z-b['z'])>max(b['l'],b['tief'])*.62+3 or abs((x-b['x'])*math.sin(b['h'])+(z-b['z'])*math.cos(b['h']))>b['tief']*.5+4 for b in D['bauten']) and all(((x-q['x'])/q['rx'])**2+((z-q['z'])/q['rz'])**2>1.7 for q in D['seen'])
mask=bpy.data.images.load(f'/home/claude/kart/bl/land/{ID}_maske.png'); mw,mh=mask.size; ma=np.empty(mw*mh*4,np.float32); mask.pixels.foreach_get(ma); ma=ma.reshape(mh,mw,4)[::-1]
sorte=lambda x,z:ma[min(mh-1,max(0,int((z-z0)/T*mh))),min(mw-1,max(0,int((x-x0)/W*mw)))]
for i,b in enumerate(D['baeume']):
    k,h=art(i,b['s']); PF.append([b['x'],land(b['x'],b['z'])-.15,b['z'],k,h])
    if r.random()<(.45 if ID!='zandvoort' else .35):
        a=r.random()*6.283; e=4+r.random()*6; x=b['x']+math.cos(a)*e; z=b['z']+math.sin(a)*e
        if x0+5<x<x0+W-5 and z0+5<z<z0+T-5 and frei(x,z,13) and sorte(x,z)[:3].max()<.4: PF.append([x,land(x,z)-.1,z,3,(2.2+2.2*r.random())*(1 if ID!='zandvoort' else .7)])
innen=len(PF)
arten=ARTEN[ID](); 
for k,o in enumerate(arten):
    o.location=(0,0,-500); o.hide_render=True
for p in PF[:innen]:
    o=bpy.data.objects.new('p',arten[p[3]].data); o.location=(p[0],-p[2],p[1]); o.scale=(p[4],)*3; sc.collection.objects.link(o)
so=licht(sc,ID); sonne=(so.matrix_world if 0 else so.rotation_euler.to_matrix())@Vector((0,0,1)); log('Pflanzen',innen)
# Umland als Ring: Höhen und Farben
cx,cz=x0+W/2,z0+T/2; mean=D['mean']
def rau(x,z,f,sd):
    g=np.random.default_rng(sd); s=np.zeros_like(x); a=1
    for o in range(4):
        for _ in range(3): w=g.random()*6.283; s=s+a*np.sin((x*math.cos(w)+z*math.sin(w))*f*(.8+.5*g.random())+g.random()*6.283)/3
        f*=2.05; a*=.5
    return s
def hoch(x,z):
    dx=np.maximum(np.abs(x-cx)-W/2,0); dz=np.maximum(np.abs(z-cz)-T/2,0); d=np.hypot(dx,dz); t=np.clip(d/420,0,1); t=t*t*(3-2*t); n=rau(x,z,.0052,3); m2=rau(x,z,.011,4)
    nord=np.clip(-(z-cz)/np.hypot(x-cx,z-cz),0,1); west=np.clip(-(x-cx)/np.hypot(x-cx,z-cz),0,1)
    if ID=='spielberg': h=t*(38+22*n+7*m2)+np.clip((d-120)/900,0,1)*(40+300*nord**1.3+60*np.abs(n))
    elif ID=='spa': h=t*(42+30*n+8*m2)+np.clip((d-150)/900,0,1)*(75+40*n)
    elif ID=='zandvoort': h=t*(9+9*n+4*m2)*(1-west**.8*.0); u=np.clip((-(x-cx)-W/2-25)/110,0,1); h=h*(1-u)-u*(6+mean*.55)
    else: h=t*(26+24*n+7*m2)+np.clip((d-150)/900,0,1)*(70+55*n)*(1-west); u=np.clip((-(x-cx)-W/2-160)/500,0,1); h=h*(1-u)-u*30
    return mean+h
na,nr=288,34; w=np.arange(na+1)/na*4; ek=[]
for a in w: s=int(a)%4; e=a-int(a); ek.append([(-1+2*e,-1),(1,-1+2*e),(1-2*e,1),(-1,1-2*e)][s])
ek=np.array(ek); fak=np.concatenate([[1.],1+np.linspace(.012,1,nr-1)**1.7*2.6]); RX=cx+ek[:,0][None]*W/2*fak[:,None]; RZ=cz+ek[:,1][None]*T/2*fak[:,None]; ab=np.maximum(fak-1,0)*max(W,T)/2; RX=cx+ek[:,0][None]*(W/2+ab[:,None]); RZ=cz+ek[:,1][None]*(T/2+ab[:,None]); RH=hoch(RX,RZ); RH[0]=mean
Pn=np.stack([RX,RH,RZ],2); du=np.gradient(Pn,axis=0); dv=np.gradient(Pn,axis=1); no=np.cross(du,dv); no/=np.linalg.norm(no,axis=2,keepdims=True)+1e-9; no*=np.sign(no[:,:,1:2]+1e-9); L=LICHT[ID]; sv=np.array(L['sonne']); sv=sv/np.linalg.norm(sv); nl=np.clip(no@sv,0,1)
E=nl[:,:,None]*np.array(L['farbe'])*L['stark']/math.pi+np.array(L['himmel'])*L['hs']*.95      # Bestrahlung/pi
fa=np.array(bpy.data.images[t.image.name].pixels[:4*64*1]) if 0 else None
gr={'spielberg':('#86bd4c','#6fa83f','#c3cf6a'),'spa':('#5f9a41','#4c8838','#8dbb52'),'zandvoort':('#98a566','#7f9353','#d9c78f'),'portimao':('#b09d58','#8f9050','#c9b06a')}[ID]; g1,g2,g3=(np.array(lin(c)) for c in gr); a=np.clip(rau(RX,RZ,.02,7)*.7+.5,0,1)[:,:,None]; b=(np.clip(rau(RX,RZ,.009,8)*2-.5,0,1))[:,:,None]; col=(g1*(1-a)+g2*a)*(1-b)+g3*b
wm=np.clip((rau(RX,RZ,.0085,9)-{'spielberg':-.35,'spa':-.45,'zandvoort':9,'portimao':.1}[ID])*2.2,0,1)*np.clip((fak[:,None]-1.02)*9,0,1); wm=wm*(np.where(RZ<cz-T/2,1,.55) if ID=='spielberg' else 1); wd=np.array(lin({'spielberg':'#3f6b32','spa':'#335c2c','portimao':'#66703a'}.get(ID,'#777'))) if ID!='zandvoort' else np.zeros(3); col=col*(1-wm[:,:,None]*.8)+wd*wm[:,:,None]*.8
if ID=='zandvoort': s=np.clip((-(RX-cx)-W/2-30)/40,0,1)[:,:,None]; col=col*(1-s)+np.array(lin('#e6d2a0'))*s
if ID=='portimao': s=np.clip((-(RX-cx)-W/2-420)/90,0,1)[:,:,None]; col=col*(1-s)+np.array(lin('#d9b980'))*s
RC=col*E; np.savez(O+'ring.npz',p=Pn.astype(np.float32),n=no.astype(np.float32),c=RC.astype(np.float32),col=col.astype(np.float32))
# Pflanzen draußen
ziel={'spielberg':8500,'spa':9500,'zandvoort':3600,'portimao':4200}[ID]; v=0
while len(PF)-innen<ziel and v<90000:
    v+=1; a=r.random()*6.283; e=r.random()**.75; R0=1450; x=cx+math.cos(a)*(W/2+e*R0)*1.15; z=cz+math.sin(a)*(T/2+e*R0)*1.15
    if abs(x-cx)<W/2+4 and abs(z-cz)<T/2+4: continue
    X_=np.array([x]);Z_=np.array([z]); h=float(hoch(X_,Z_)[0]); f=float(rau(X_,Z_,.0085,9)[0]); d=max(abs(x-cx)-W/2,abs(z-cz)-T/2)
    if ID=='zandvoort' and (x<cx-W/2-22 or f<-.35): continue
    if ID=='portimao' and (h<mean-14 or f<-.12): continue
    if ID=='spielberg' and f<(-.45 if z<cz-T/2 else .12): continue
    if ID=='spa' and f<-.5: continue
    k,hh=art(len(PF)*3+1,.8+.5*r.random()); PF.append([x,h-.6,z,k,hh*(1+min(1.4,d/700)) if k!=3 or ID=='zandvoort' else hh])
# Schatten auf Pflanzen und Zuschauern
VV=[];FF=[]
def zu(vs,fs): n=len(VV); VV.extend(vs); FF.extend([tuple(n+i for i in f) for f in fs])
me=bauten.data; zu([tuple(v.co) for v in me.vertices],[tuple(p.vertices) for p in me.polygons]); s=4; vv=np.stack([X[::s,::s],-Z[::s,::s],B[::s,::s]-.3],2); n1,n2=vv.shape[:2]; zu([tuple(q) for q in vv.reshape(-1,3)],[(a*n2+b,a*n2+b+1,(a+1)*n2+b+1,(a+1)*n2+b) for a in range(n1-1) for b in range(n2-1)])
BR={'spielberg':(.22,.27,.4,.8),'spa':(.2,.25,.4,.8),'zandvoort':(.8,.85,.4,.7),'portimao':(.42,.42,.38,.8)}[ID]
for p in PF[:innen]:
    x,y,z,k,h=p; b=BR[k]*h*.8; st=.0 if h<6 or ID in('spa','spielberg') and k<2 else .35*h; kr=[(x+math.cos(a)*b,-z+math.sin(a)*b,y+st) for a in np.arange(6)*1.0472]; top=(x,-z,y+h*.97); zu(kr+[top],[(i,(i+1)%6,6) for i in range(6)])
bv=BVHTree.FromPolygons(VV,FF); sv3=Vector((sv[0],-sv[2],sv[1])); 
def frei_(x,y,z,w=.0): return 0. if bv.ray_cast(Vector((x,-z,y))+sv3*.4+Vector((0,0,.05)),sv3,400)[0] else 1.
PS=[]
for j,p in enumerate(PF):
    x,y,z,k,h=p
    if j<innen:
        b=BR[k]*h*1.05; q=[]
        for hh in(.3,.85): q.append(sum(frei_(x+sv[0]*b*1.0+e*sv[2]*b*.6,y+h*hh,z+sv[2]*b*1.0-e*sv[0]*b*.6) for e in(-1,0,1))/3)
    else: q=[.75+.25*r.random(),1.]
    PS.append([*p,*q])
LS=[[q[0],q[2],-q[1],r.integers(0,32),frei_(q[0],q[2]+1.1,-q[1])] for q in S.leute]; np.save(O+'pflanzen.npy',np.array(PS,np.float32)); np.save(O+'leute.npy',np.array(LS,np.float32)); log('Umland',len(PF)-innen,'Zuschauer in der Sonne',round(np.mean([l[4] for l in LS]),2),'Bäume',np.array(PS)[:innen,5:].mean(0).round(2))
if len(sys.argv)>3 and sys.argv[3]=='schau':
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=5000; cam.angle=1.2; k=(D['START']-14)%D['N']; q=P[k]; co.location=(q[0]-math.sin(q[3])*10,-(q[2]-math.cos(q[3])*10),q[1]+6); ri=Vector((math.sin(q[3]),-math.cos(q[3]),-.05)); co.rotation_euler=(-ri).to_track_quat('Z','Y').to_euler(); sc.render.resolution_x=1200; sc.render.resolution_y=560; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.4; sc.render.filepath=f'/tmp/schau_{ID}.png'; bpy.ops.render.render(write_still=True); log('Bild'); sys.exit()
# ---- Backen ----
def backe(o,name,w,h,spp,flt):
    im=bpy.data.images.new(name,w,h,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'; o.data.uv_layers.active=o.data.uv_layers['licht']
    for m in o.data.materials: nt=m.node_tree; n=nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); n.name='ziel'; n.image=im; nt.nodes.active=n; [setattr(x,'select',False) for x in nt.nodes]; n.select=True; nt.nodes.active=n
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; sc.cycles.samples=spp; bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt,margin=6)
    a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); np.save(O+name+'.npy',a.reshape(h,w,4)[:,:,:3].astype(np.float16)); bpy.data.images.remove(im); log(name,w,h)
bpy.ops.object.select_all(action='DESELECT'); bauten.select_set(True); bpy.context.view_layer.objects.active=bauten; bauten.data.uv_layers.new(name='licht'); bauten.data.uv_layers.active=bauten.data.uv_layers['licht']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0008,area_weight=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); log('Aufgeklappt')
me=bauten.data; me.calc_loop_triangles(); nl=len(me.loops); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); no=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); u=np.empty(nl*2,np.float32); me.uv_layers['licht'].data.foreach_get('uv',u); u=u.reshape(-1,2); n3=len(me.loop_triangles); tl=np.empty(n3*3,np.int32); me.loop_triangles.foreach_get('loops',tl); mi=np.empty(n3,np.int32); me.loop_triangles.foreach_get('material_index',mi); rr=np.array([.08 if 'GLAS' in x.name else .75 for x in me.materials],np.float32)[mi].repeat(3); p=co[vi[tl]]; n=no[tl]; b2=np.empty(nl*2,np.float32); me.uv_layers['bild'].data.foreach_get('uv',b2); b2=b2.reshape(-1,2); AL=np.hstack([p[:,[0,2]],-p[:,[1]],n[:,[0,2]],-n[:,[1]],u[tl],b2[tl],rr[:,None]]); ta=np.array(['TAFEL' in x.name for x in me.materials])[mi].repeat(3); np.save(O+'netz.npy',AL[~ta]); np.save(O+'tafeln.npy',AL[ta])
if len(sys.argv)>3 and sys.argv[3]=='netz': log('nur Netz'); sys.exit()
g=lambda v:int(v*(1 if Q>=1 else .5)); BB={'DIRECT','INDIRECT'}
backe(bauten,'bauten_farbe',g(4096),g(4096),4,{'COLOR'}); backe(bauten,'bauten_licht',g(2560),g(2560),max(4,int(16*Q)),BB); lw=g(3072); backe(boden,'licht',lw,int(lw*T/W),max(4,int(16*Q)),BB); log('fertig')
