import sys; ID='kueche'; BL='/home/claude/kart/bl/'; exec(open(BL+'basis.py').read()); exec(open(BL+'dinge.py').read())
import numpy as np, os; sys.path.insert(0,BL); from pack import Pack
METALL={'chrom','messingk'}
tin=M('tin','#d0331f','#dd4430',2,.26); chrom=M('chrom','#c9ced2','#dde1e4',3,.24); messk=M('messingk','#c9973a','#e2b75c',3,.25); innen=M('innen','#7a1d14','#8f281c',2,.7); gummi=M('gummi','#26272a','#313338',5,.82); etik=M('etik','#fbf0d8','#fff8e8',3,.45); tk=M('tk','#23211f',rough=.4); korkk=M('korkk','#a8733f','#dfae78',6.5,.92,lo=.36,hi=.62,detail=8); helm=M('helm','#f7bd24','#ffcb3d',2,.2); gurt=M('gurt','#4a2d1b','#60402a',6,.7); linse=M('linse','#2b6f86','#5fb3c6',2.2,.06); weissk=M('weissk','#fdfbf6',rough=.18); schalm=M('schalm','#2f6f9d','#3b80b0',5,.85); wange=M('wange','#e58a72',rough=.9); hand=M('hand','#fbf6ea','#fffdf6',6,.7); kap=M('kap','#f0b020','#fcc744',3,.28)
TEILE={}; PIV={}
def teil_(n,piv=(0,0,0)):
    global cur; cur=n; G[n]=[]; TEILE[n]=G[n]; PIV[n]=Vector(piv)
# Maße: x = rechts/links, -y = vorne, z = oben
def rr(w,l,r,n=9):   # abgerundetes Rechteck
    o=[]
    for cx,cy,a0 in((w/2-r,l/2-r,0),(-w/2+r,l/2-r,90),(-w/2+r,-l/2+r,180),(w/2-r,-l/2+r,270)):
        for k in range(n): a=math.radians(a0+90*k/(n-1)); o.append((cx+math.cos(a)*r,cy+math.sin(a)*r))
    return o
def loft(prof,mat,w=1.72,l=2.95,r=.55,deckel=False):
    bm=bmesh.new(); rows=[[bm.verts.new((x,y,z)) for x,y in rr(w+2*d,l+2*d,max(.05,r+d))] for d,z in prof]
    for a,b in zip(rows,rows[1:]):
        for k in range(len(a)): bm.faces.new((a[k],a[(k+1)%len(a)],b[(k+1)%len(a)],b[k]))
    if deckel: bm.faces.new(rows[-1])
    return bm2(bm,mat,True)
teil_('karosse')
loft([(-.5,.34),(-.12,.33),(-.04,.36),(0,.42),(0,.50),(.022,.53),(.022,.57),(0,.60),(0,.84),(.022,.87),(.022,.91),(0,.94),(0,1.0)],tin); loft([(-.045,1.02),(-.06,.98),(-.07,.62)],innen); loft([(-.07,.62),(-.5,.62),(-.8,.62)],innen,deckel=True)
tube([(x,y,1.03) for x,y in rr(1.74,2.97,.56,10)],.062,chrom,None,12,True)
# Deckel: vorne geschlossen, nach hinten aufgerollt
bm=bmesh.new(); vor=[p for p in rr(1.62,2.84,.5,10) if p[1]<=-.35]; vor=sorted(vor,key=lambda p:math.atan2(p[0],-(p[1]+.35))); vs=[bm.verts.new((x,y,1.055+.035*(1-(x/.81)**2))) for x,y in vor]; c=bm.verts.new((0,-.75,1.115)); vs2=[bm.verts.new((x,-.35,1.055+.035*(1-(x/.81)**2))) for x in(.81,.4,0,-.4,-.81)]; ring=vs+vs2
for a,b in zip(ring,ring[1:]+ring[:1]): 
    if (a.co-b.co).length>1e-5: bm.faces.new((a,b,c))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=bm2(bm,etik,True)
if o.data.polygons[0].normal.z<0: o.data.flip_normals()
o.modifiers.new('s','SOLIDIFY').thickness=.03
lathe([(0,.0),(.30,.0),(.30,.02),(0,.03)],tin,T(0,-.86,1.105),36); text('7',.46,etik,T(0,-.86,1.15),.012); torus(.36,.02,tin,T(0,-.86,1.108),40,6)
rol=[]; n=46
for k in range(n): a=k/n*6.28*2.3; q=.25-.15*k/n; rol.append((1.30+math.cos(a+2.4)*q,1.42+math.sin(a+2.4)*q))
def strip3(rows,m):
    bm=bmesh.new(); vv=[[bm.verts.new(v) for v in r] for r in rows]
    for pr,ro in zip(vv,vv[1:]):
        for a,b,d,e in zip(pr,pr[1:],ro[1:],ro): bm.faces.new((a,b,d,e))
    return bm2(bm,m,True)
for x0,x1,m in((-.74,-.60,etik),(-.60,-.47,tin),(-.47,.47,etik),(.47,.60,tin),(.60,.74,etik)): o=strip3([[Vector((x0+(x1-x0)*t,y,z)) for t in(0,.5,1)] for y,z in rol],m); o.modifiers.new('s','SOLIDIFY').thickness=.028
text('KORKI',.27,tin,T(0,1.565,1.45,rx=math.pi/2-.12,rz=math.pi),.012)
o=strip3([[Vector((x,y,z)) for x in(-.70,0,.70)] for y,z in curve([(1.40,1.05),(1.47,1.12),(1.50,1.25),(1.53,1.36)],4)],etik); o.modifiers.new('s','SOLIDIFY').thickness=.028
for s in(-1,1):   # Seiten: Banderole mit Fisch
    y0=T(s*.885,.1,.72,rx=math.pi/2,rz=s*math.pi/2); box(1.75,.27,.02,etik,y0,.008,1); f=y0@T(-.55,0,.012); sph(.17,schalm,f@T(s=(1.25,.52,.06)),20,10); 
    bm=bmesh.new(); v=[bm.verts.new(q) for q in((.16,0,.004),(.31,.09,.004),(.27,0,.004),(.31,-.09,.004))]; bm.faces.new(v[::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=bm2(bm,schalm,False,f); o.modifiers.new('s','SOLIDIFY').thickness=.012; sph(.018,etik,f@T(-.12,.02,.012),8,6); text('SARDINEN',.17,tin,y0@T(.28,-.005,.014),.004)
    sph(.15,messk,T(s*.5,-1.5,.72,s=(1,.7,1)),20,12); sph(.115,weissk,T(s*.5,-1.57,.72,s=(1,.62,1)),18,10); torus(.135,.024,chrom,T(s*.5,-1.55,.72,rx=math.pi/2),24,8)
    tube(curve([(s*.36,1.2,.5),(s*.36,1.5,.5),(s*.38,1.66,.6),(s*.38,1.86,.78)],5),[.085]*11+[.09,.095,.1,.105,.115],chrom,None,14); lathe([(0,0),(.085,0)],tk,T(s*.38,1.845,.765,rx=-.86),14)
tube(curve([(-.62,-1.42,.5),(-.55,-1.66,.5),(0,-1.75,.5),(.55,-1.66,.5),(.62,-1.42,.5)],6),.06,chrom,seg=10)
for y in(-.95,.95): tube([(-.92,y,.46),(.92,y,.46)],.07,chrom,seg=8)
box(.92,.5,.34,gurt,T(0,.72,.86),.1,4); box(.96,.2,.62,gurt,T(0,.98,1.05,rx=-.16),.09,4); tube([(0,-.5,1.0),(0,-.2,1.34)],.045,tk,seg=8)
teil_('rad',(1.04,-.95,.46)); W=T(1.04,-.95,.46,ry=math.pi/2)
lathe(curve([(.27,-.17),(.38,-.19),(.45,-.14),(.468,-.05),(.468,.05),(.45,.14),(.38,.19),(.27,.17)],4),gummi,W,40)
for k in range(20): a=k*math.pi/10; [box(.035,.062,.13,gummi,W@T(math.cos(a+s*.07)*.468,math.sin(a+s*.07)*.468,s*.085,rz=a+s*.07)@T(rx=s*.35),.012,1) for s in(-1,1)]
lathe([(.0,-.12),(.28,-.12),(.28,.10)],chrom,W,28); lathe(curve([(.325,.165),(.31,.21),(.27,.235),(.19,.24),(0,.24)],3),kap,W,84,.03,21); torus(.13,.018,tin,W@T(0,0,.242),24,6)
bm=bmesh.new(); st=[bm.verts.new((math.cos(k*math.pi/5+.3)*(.098 if k%2 else .045),math.sin(k*math.pi/5+.3)*(.098 if k%2 else .045),.25)) for k in range(10)]; bm.faces.new(st); bm2(bm,tin,False,W).modifiers.new('s','SOLIDIFY').thickness=.012
teil_('lenkrad',(0,-.2,1.36)); L=T(0,-.2,1.36,rx=.88); torus(.27,.045,gurt,L,30,10); [tube([(0,0,-.02),(math.cos(a)*.25,math.sin(a)*.25,0)],.026,chrom,L,8) for a in(1.57,3.67,5.76)]; sph(.075,messk,L@T(s=(1,1,.6)),16,10)
teil_('schluessel',(.92,1.30,1.42)); K=T(.92,1.30,1.42); tube([(-.24,0,0),(.12,0,0)],.04,chrom,K,8); torus(.15,.035,chrom,K@T(.26,0,0,rx=math.pi/2),24,8); lathe([(0,0),(.065,0),(.065,.05),(0,.05)],chrom,K@T(.07,0,0,ry=math.pi/2),14)
fz=.98; teil_('fahrer',(0,.32,fz)); F0=T(0,.32,fz)
o=lathe(curve([(0,.0),(.40,.0),(.455,.05),(.455,.3),(.445,.7),(.45,1.12),(.40,1.2),(0,1.22)],7),korkk,F0,56)
for v in o.data.vertices: 
    n=noise.noise(v.co*9)*.5+noise.noise(v.co*21)*.5; c=Vector((v.co.x,v.co.y-.32,0)); 
    if c.length>.3: v.co+=c.normalized()*min(0,n)*.05
lathe(curve([(.475,.93),(.512,1.0),(.515,1.12),(.47,1.36),(.33,1.53),(.14,1.60),(0,1.61)],6),helm,F0,48); lathe(curve([(.47,.90),(.53,.92),(.54,.97),(.50,1.0)],4),tk,F0,48)
pr=[p for p in curve([(.515,1.12),(.47,1.36),(.33,1.53),(.14,1.60),(0,1.61)],6) if p[1]>1.215]; strip3([[F0@Vector((x,sd*(p[0]*1.0+.012),p[1]+.012)) for x in(.09,0,-.09)] for sd,l in((-1,pr),(1,pr[-2::-1])) for p in l],etik).modifiers.new('s','SOLIDIFY').thickness=.012
lathe([(.52,1.10),(.535,1.115),(.533,1.185),(.512,1.2)],gurt,F0,48)
for s in(-1,1):
    B=F0@T(s*.17,-.485,1.19,rx=1.35,rz=s*.28); torus(.125,.032,messk,B,26,9); sph(.118,linse,B@T(0,0,.01,s=(1,1,.42)),20,10)
    sph(.15,weissk,F0@T(s*.165,-.372,.70,s=(.95,.75,1.2)),24,16); sph(.082,tk,F0@T(s*.155,-.465,.70,s=(.9,.55,1.12)),18,12); sph(.026,weissk,F0@T(s*.155+.03,-.508,.745),10,7)
    sph(.075,wange,F0@T(s*.285,-.335,.50,rz=s*.7,s=(1,.3,.7)),14,8)
tube(curve([(-.13,-.445,.50),(-.07,-.463,.455),(0,-.468,.44),(.07,-.463,.455),(.13,-.445,.50)],4),.021,tk,F0,8); sph(.05,korkk,F0@T(0,-.475,.585,s=(1.1,.9,.9)),14,9)
tube([(math.cos(a)*.475,math.sin(a)*.475,.27+.02*math.sin(a*3)) for a in[k/40*6.2832 for k in range(40)]],.098,schalm,F0,12,True); [tube([(math.cos(a+d)*(.475+.1*math.cos(b)),math.sin(a+d)*(.475+.1*math.cos(b)),.27+.1*math.sin(b)) for b in[j/12*6.2832 for j in range(12)]],.012,etik,F0,5,True) for a in[k*.785 for k in range(8)] for d in(0,)]
sph(.12,schalm,F0@T(.12,.53,.28,s=(1,.8,.9)),16,10); tube([(.03,-.465,.13),(.03,-.468,.16)],.02,tk,F0,6)
teil_('lider',(0,.32-.372,fz+.70)); [sph(.158,korkk,F0@T(s*.165,-.372,.70,s=(.97,.79,1.2)),22,14) for s in(-1,1)]
teil_('brauen',(0,.32-.40,fz+.90)); [tube(curve([(s*.07,-.505,.865),(s*.16,-.505,.905),(s*.26,-.455,.885)],4),.026,gurt,F0,8) for s in(-1,1)]
for s,nm in((-1,'arm_r'),(1,'arm_l')):
    teil_(nm,(s*.42,.24,1.42)); tube(curve([(s*.40,.24,1.42),(s*.60,.10,1.36),(s*.50,-.09,1.36),(s*.29,-.19,1.42)],6),.06,korkk,None,10); lathe(curve([(.07,-.05),(.095,-.03),(.095,.03),(.07,.05)],3),etik,T(s*.40,-.145,1.385,ry=s*-1.0,rx=.3),16); sph(.118,hand,T(s*.27,-.21,1.43,s=(1,.95,1)),18,12); sph(.05,hand,T(s*.22,-.16,1.53,s=(.8,.9,1.2)),10,8)
teil_('schal',(.12,.90,fz+.27)); box(.25,.40,.075,schalm,T(.12,1.09,fz+.27),.03,3); [box(.254,.05,.08,etik,T(.12,1.09+d,fz+.27),.012,1) for d in(-.06,.06)]
cur='rest'; G['rest']=[]
# weitere Räder nur für die Schattenberechnung
dg=bpy.context.evaluated_depsgraph_get(); names=[n for n in TEILE]
for n in names:
    for o in TEILE[n]:
        if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
for n in names:
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in TEILE[n]]; bpy.context.view_layer.objects.active=TEILE[n][0]
    if len(TEILE[n])>1: bpy.ops.object.join()
    TEILE[n]=[bpy.context.view_layer.objects.active]
rest=[]
for sx,sy in((-1,1),(1,-1),(-1,-1)):
    o=TEILE['rad'][0].copy(); o.data=o.data.copy(); o.data.transform(Matrix.Diagonal((sx,sy,1,1))); sc.collection.objects.link(o); rest.append(o)
obs=[TEILE[n][0] for n in names]; bpy.ops.object.select_all(action='DESELECT')
for o in obs:
    o.select_set(True); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o.data.uv_layers.new(name='licht')
bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0016); bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine='CYCLES'; w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=1.1
def bake(typ,n,spp,**k):
    im=bpy.data.images.new(typ,n,n,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'; sc.cycles.samples=spp
    for i,o in enumerate(obs):
        for m in o.data.materials: nt=m.node_tree; t=nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); t.name='ziel'; t.image=im; nt.nodes.active=t
    for i,o in enumerate(obs): 
        hid=[p for p in obs if p is not o and (('lider' in (p.name,)) )]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; TEILE['lider'][0].hide_render=o is not TEILE['lider'][0]; bpy.ops.object.bake(type=typ,margin=5,use_clear=i==0,**k)
    a=np.empty(n*n*4,np.float32); im.pixels.foreach_get(a); return a.reshape(n,n,4)[:,:,:3]
NN=2048; col=bake('DIFFUSE',NN,6,pass_filter={'COLOR'}); ao=bake('AO',NN,40)
import cv2; ao=cv2.bilateralFilter(ao[:,:,:1].repeat(3,2).copy(),5,.12,2); f=(.30+.70*ao)*np.array([1,1,1],np.float32); f=np.stack([f[:,:,0]**.92,f[:,:,1],f[:,:,2]**1.06],2); lin=np.clip(col*f,0,1); im=np.where(lin<=.0031308,lin*12.92,1.055*np.power(np.maximum(lin,1e-6),1/2.4)-.055)
O='/home/claude/tischflitzer/assets/kart/'; os.makedirs(O,exist_ok=True); cv2.imwrite(O+'kart.webp',cv2.cvtColor((np.clip(im,0,1)*255+.5).astype(np.uint8)[::-1],cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,90])
P=Pack(); ges=0
for n in names:
    me=TEILE[n][0].data; me.calc_loop_triangles(); nl=len(me.loops); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)-np.array(PIV[n]); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); no=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); u=np.empty(nl*2,np.float32); me.uv_layers['licht'].data.foreach_get('uv',u); u=u.reshape(-1,2)
    nt=len(me.loop_triangles); tl=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',tl); mi=np.empty(nt,np.int32); me.loop_triangles.foreach_get('material_index',mi); rr_=np.array([ROUGH.get(m.name,.6) for m in me.materials],np.float32)[mi].repeat(3); mm=np.array([1. if m.name in METALL else 0. for m in me.materials],np.float32)[mi].repeat(3); p=co[vi[tl]]; q=no[tl]
    ges+=P.netz(n,np.hstack([p[:,[0,2]],-p[:,[1]],q[:,[0,2]],-q[:,[1]],u[tl],u[tl]*0,rr_[:,None],mm[:,None]]),False)
P.save(O,{'pivot':{n:[PIV[n].x,PIV[n].z,-PIV[n].y] for n in names}}); print('KART',ges,'Dreiecke',names)
# Probebild
TEILE['lider'][0].hide_render=True
for m in bpy.data.materials: pass
l=bpy.data.lights.new('s','SUN'); l.energy=4; l.color=(1,.85,.65); l.angle=.1; so=bpy.data.objects.new('s',l); so.rotation_euler=(.7,-.5,.4); sc.collection.objects.link(so); w.use_nodes=True; next(n for n in w.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.8,.75,.7,1)
cam=bpy.data.cameras.new('c'); cam.lens=52; co_=bpy.data.objects.new('c',cam); sc.collection.objects.link(co_); sc.camera=co_; sc.render.resolution_x=640; sc.render.resolution_y=560; sc.cycles.samples=16; sc.cycles.use_denoising=True
a=[]
for i,pp in enumerate(((3.6,-5.2,2.9),(-2.2,5.6,3.2))): co_.location=pp; co_.rotation_euler=(Vector((0,0,1.05))-Vector(pp)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/home/claude/kart/shots/k{i}.png'; bpy.ops.render.render(write_still=True); a.append(cv2.imread(f'/home/claude/kart/shots/k{i}.png'))
cv2.imwrite('/home/claude/kart/shots/K.png',np.hstack(a))
