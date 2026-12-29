# Rendert die Pflanzen einer Strecke aus acht Richtungen, dazu Zuschauer und Grasbüschel, auf ein Blatt (2048 x 2048)
import sys; sys.path.insert(0,'/home/claude/kart/bl'); from landlib import *
ID=sys.argv[1]; SPP=int(sys.argv[2]) if len(sys.argv)>2 else 48; sc=neu(); O=f'/home/claude/kart/bl/land/{ID}_teile/'; import os,time; os.makedirs(O,exist_ok=True); t0=time.time()
b=ARTEN[ID](); so=licht(sc,ID); w=sc.world.node_tree; tc=[n for n in w.nodes if n.type=='TEX_COORD'][0]
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; sc.render.film_transparent=True; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'
def bild(name,breit,hoch,px,py,mitte,az,hebung):
    cam.ortho_scale=max(breit,hoch); sc.render.resolution_x=px; sc.render.resolution_y=py; d=Vector((math.cos(az)*math.cos(hebung),math.sin(az)*math.cos(hebung),math.sin(hebung))); co.location=Vector(mitte)+d*20; co.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sc.render.filepath=O+name+'.exr'; bpy.ops.render.render(write_still=True)
MASS=[]
for i,o in enumerate(b):
    for q in b: q.hide_render=q is not o
    v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); r=float(np.percentile(np.hypot(v[:,0],v[:,1]),99.7)); h=float(v[:,2].max()); H=max(h*1.05,2*r*1.04*1.25); MASS.append([round(H*.8,3),round(H,3)])
    for k in range(8): bild(f'b{i}_{k}',H*.8,H,256,320,(0,0,H/2-.012*H),k*math.pi/4,.10)     # Blick aus Spielrichtung: Winkel k*45 Grad ab +x gegen -z
for q in b: q.hide_render=True
# Zuschauer
def farbmat(c,r=.8):
    n='m'+c
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*lin(c),1); p.inputs['Roughness'].default_value=r; return m
def form(kind,loc,sca,c,rot=(0,0,0)):
    (bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12) if kind=='k' else bpy.ops.mesh.primitive_cylinder_add(vertices=20)); o=bpy.context.object; o.location=loc; o.scale=sca; o.rotation_euler=rot; o.data.materials.append(farbmat(c)); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
R=random.Random(5); az=math.atan2(-LICHT[ID]['sonne'][2],LICHT[ID]['sonne'][0])+.7
for i in range(32):
    hemd=R.choice(['#e2412e','#ffcf4a','#f4efe4','#2f6fd0','#f0802a','#4faa6a','#8a4fc0','#59b8d9','#ff7fa8','#35424f']+(['#f0802a']*8 if ID=='zandvoort' else [])); haut=R.choice(['#f1c9a5','#d9a47c','#8d5a3c','#f3d3b5']); haar=R.choice(['#3a2a20','#7a4f2a','#d8b25a','#1f1a18','#a8a29a']); T=[]
    T+=[form('k',(0,0,.55),(.27,.2,.42),hemd),form('z',(0,0,.18),(.2,.16,.2),R.choice(['#35506f','#4b4038','#6f7680'])),form('k',(0,0,1.16),(.22,.21,.24),haut),form('k',(0,-.0,1.24),(.235,.225,.2),haar if i%3 else R.choice(['#e2412e','#f4efe4','#2f6fd0','#ffcf4a']))]
    ca,sa=math.cos(az),math.sin(az)
    T[-1].location=(-ca*.05,-sa*.05,1.27)
    for s in(-1,1): hoch=i%4==0 or (i%5==0 and s>0); q=(-sa*s*.3,ca*s*.3); T.append(form('z',(q[0],q[1],.98 if hoch else .56),(.055,.055,.24),haut if i%2 else hemd,(0,0,0))); T[-1].rotation_euler=(ca*s*(-.35 if hoch else .2),sa*s*(-.35 if hoch else .2),0)
    if i%7==2: T.append(form('z',(-sa*.36,ca*.36,1.5),(.012,.012,.4),'#f4efe4'))
    bild(f'm{i}',1.3,1.625,128,160,(0,0,.78),az,.12)
    for o in T: bpy.data.objects.remove(o)
# Grasbüschel
hd={'spielberg':('#4a8a2a','#a9d45a'),'spa':('#35752a','#8cc04e'),'zandvoort':('#7f8a48','#e3d38c'),'portimao':('#7d7a38','#d9c474')}[ID]
for i in range(8):
    r=np.random.default_rng(40+i); N=Netz(); n=150; x=r.normal(size=n)*.30; y=r.normal(size=n)*.12; h=(.35+.5*r.random(n))*np.exp(-(x/.55)**2)*(1.15 if i%2 else .85)+.08; dx=x*.55+r.normal(size=n)*.14; P=[];q0=np.stack([x,y,np.zeros(n)],1); s=np.array([1.,0,0])
    for k in range(4):
        t0_,t1=k/4,(k+1)/4; f=lambda t:q0+np.stack([dx*t**1.8,y*0,h*t*(1-.12*t)],1); w=lambda t:.016*(1-t)+.002; c0=mix(lin(hd[0]),lin(hd[1]),np.clip(np.full(n,(t0_+t1)/2)+r.normal(size=n)*.12,0,1)); a,e=f(t0_),f(t1); N.add(np.stack([a-s*w(t0_),a+s*w(t0_),e+s*w(t1),e-s*w(t1)],1),c0)
    if i>=6:
        k=22; c=np.array(lin({'spielberg':'#fff3e0','spa':'#ffe25a','zandvoort':'#e8c9e0','portimao':'#f2d14a'}[ID] if i==6 else {'spielberg':'#ffd84a','spa':'#ffffff','zandvoort':'#fff0c0','portimao':'#d9583a'}[ID])); p=np.stack([r.normal(size=k)*.28,-.2+0*r.random(k),.3+.4*r.random(k)],1)
        for a in range(5): u=np.full(k,a*1.2566); l=np.stack([np.cos(u),0*u,np.sin(u)],1); bq=np.stack([-np.sin(u),0*u,np.cos(u)],1); N.karte(p+l*.02,l,bq,np.full(k,.035),np.full(k,.03),np.repeat(c[None],k,0))
    o=N.objekt('gras',blattmat('gras',.45)); bild(f'g{i}',2,1,256,128,(0,0,.48),-math.pi/2,.12); bpy.data.objects.remove(o)
json.dump(MASS,open(O+'mass.json','w')); print(ID,MASS,round(time.time()-t0),'s',flush=True)
