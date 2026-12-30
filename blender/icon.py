import sys; WAS=sys.argv[1]; PX=int(sys.argv[2]); SP=int(sys.argv[3])
src=open('/home/claude/kart/bl/kart.py').read().split("obs=[TEILE[n][0] for n in names]")[0]; exec(src)
import numpy as np
bpy.data.objects.remove(TEILE['lider'][0]); r_=np.random.default_rng(4)
for m in bpy.data.materials:
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if b: b.inputs['Roughness'].default_value=max(.12,ROUGH.get(m.name,.6)*(.8 if m.name in METALL else 1)); b.inputs['Specular IOR Level'].default_value=.5; b.inputs['Metallic'].default_value=1. if m.name in METALL else .25 if m.name=='tin' else 0
def bmat(n,img,s,rough=.8,alpha=False,licht=0.):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='tile'; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(s,s,1); nt.links.new(u.outputs[0],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    if alpha: nt.links.new(t.outputs[1],b.inputs['Alpha']); b.inputs['Transmission Weight'].default_value=0; b.inputs['Subsurface Weight'].default_value=0
    if licht: nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=licht
    return m
def flaeche(v,uv,m):
    me=bpy.data.meshes.new('f'); me.from_pydata([tuple(q) for q in v],[],[tuple(range(i,i+4)) for i in range(0,len(v),4)]); l=me.uv_layers.new(name='tile'); [setattr(l.data[i],'uv',uv[i]) for i in range(len(uv))]; me.materials.append(m); o=bpy.data.objects.new('f',me); sc.collection.objects.link(o); return o
def leucht(c,k): 
    m=bpy.data.materials.new('l'); m.use_nodes=True; nt=m.node_tree; e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=rgb(c); e.inputs[1].default_value=k; nt.links.new(e.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0]); return m
def licht_(art,e,c,ort,ziel=(0,0,1),gr=.1):
    l=bpy.data.lights.new('l',art); l.energy=e; l.color=c; 
    if art=='SUN': l.angle=gr
    else: l.size=gr
    o=bpy.data.objects.new('l',l); o.location=ort; o.rotation_euler=(Vector(ort)-Vector(ziel)).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
def welt(c,k): w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=k
karts=[TEILE[n][0] for n in names if n!='lider']+rest
wurzel=bpy.data.objects.new('kart',None); sc.collection.objects.link(wurzel)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=500
def kam(p,z,lens,blende,rolle=0): co.location=p; q=(Vector(p)-Vector(z)).to_track_quat('Z','Y'); co.rotation_euler=(q.to_matrix()@Matrix.Rotation(rolle,3,'Z')).to_euler(); cam.lens=lens; cam.dof.use_dof=True; cam.dof.aperture_fstop=blende
def fokus(p): cam.dof.focus_distance=(Vector(p)-co.location).length
if WAS=='tisch':
    # Vorderräder einschlagen, Kart in den Drift legen
    for o in karts: o.parent=wurzel
    for o,px in((TEILE['rad'][0],1.04),(rest[1],-1.04)): o.matrix_local=Matrix.Translation((px,-.95,.46))@Matrix.Rotation(.42,4,'Z')@Matrix.Translation((-px,.95,-.46))
    wurzel.rotation_euler=(0,.05,-.56)
    flaeche([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[(0,0),(1,0),(1,1),(0,1)],bmat('tuch',BL+'cloth.png',15,.85))
    def ribb(y0,y1,z,m,uvs=1): a=[(-30,30,-30,30)]; return flaeche([(-30,y0,z),(30,y0,z),(30,y1,z),(-30,y1,z)],[(0,0),(0,8*uvs),(1,8*uvs),(1,0)],m)
    ribb(-4.2,4.6,.03,bmat('bahn',BL+'road.png',1,.6))
    for i in range(60):
        for y in(-4.35,4.75): cur='rest'; box(.96,.34,.24,etik if i%2 else tin,T(-30+i,y,.12),.08,3)
    # Unscharf dahinter: Orange, Tasse, Marmelade
    orange=M('orange','#f08a1c','#ffa93a',4,.45); tas=M('tas','#fdf6e8',rough=.15); rand=M('trand','#1f8a86',rough=.2); mar=M('mar','#b5122a',rough=.08)
    sph(2.6,orange,T(-6.6,14,2.5),40,24); lathe(curve([(0,0),(1.9,0),(2.2,.4),(2.3,2.2),(2.35,4.4),(2.2,4.5),(2.1,2)],6),tas,T(6.6,15,0),60); lathe([(2.36,2.6),(2.40,2.6),(2.40,3.6),(2.38,3.6)],rand,T(6.6,15,0),60); flaeche([(-60,42,-8),(60,42,-8),(60,42,50),(-60,42,50)],[(0,0)]*4,leucht('#ffb648',1.05)); [sph(q[3],leucht(q[4],q[5]),T(*q[:3]),20,12) for q in((-9,38,13,1.7,'#ffe9ae',2.2),(3,39,17,1.3,'#fff2cc',2.4),(-2,38,10,1.0,'#ffdf90',2.),(12,39,14,1.6,'#ffe4a0',2.),(-16,39,19,1.5,'#fff0c4',2.2),(8,38,22,1.2,'#ffedb8',2.))]
    sph(1.0,tin,T(-1.0,13,.9),24,14); sph(.9,tin,T(.9,14,.85),24,14)
    fk=[leucht('#ffb52e',9),leucht('#ff6a1a',10),leucht('#fff0b0',12)]
    for hx in(-1,1):
        h=wurzel.rotation_euler.to_matrix()@Vector((hx*1.04,1.15,.10))
        for i in range(130):
            v=Vector((-.55+hx*.55+r_.normal()*.38,.5+abs(r_.normal())*.8,.12+abs(r_.normal())*.62)); t=r_.random()**1.4*1.5+.08; a=h+v*t; a.z-=t*t*.12; L_=.05+.20*r_.random(); d=(v-Vector((0,0,t*.25))).normalized(); w0=.022*(1.25-t*.5)*r_.uniform(.6,1.3); tube([a-d*L_,a-d*L_*.3,a],[w0*.12,w0*.7,w0],fk[int(r_.integers(0,3))],None,6)
    st=M('staub','#f3e2c0',rough=1)
    licht_('SUN',4.6,(1.,.80,.55),(-6,-5,8),gr=.06); licht_('AREA',900,(1.,.72,.42),(7,9,6),(0,0,1),5); licht_('AREA',230,(.75,.87,1.),(5,-7,4),(0,0,1),6); welt((1.,.80,.58),.50)
    kam((.75,-5.7,1.75),(.10,.1,1.42),53,.50,-.13); fokus((0,-.6,1.5))
else:
    for o in karts: o.parent=wurzel
    wurzel.rotation_euler=(0,0,.30)
    flaeche([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[(0,0),(1,0),(1,1),(0,1)],bmat('erde',BL+'garten/erde.png',13,.9))
    B=bmat('blatt',BL+'garten/blaetter.png',1,.6,True,.22); nt=B.node_tree; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); t=next(q for q in nt.nodes if q.type=='TEX_IMAGE'); nt.links.new(t.outputs[0],tr.inputs[0]); mi=nt.nodes.new('ShaderNodeMixShader'); mi.inputs[0].default_value=.4; al=nt.nodes.new('ShaderNodeMixShader'); tp=nt.nodes.new('ShaderNodeBsdfTransparent'); b.inputs['Alpha'].default_value=1; [nt.links.remove(l) for l in list(b.inputs['Alpha'].links)]; nt.links.new(b.outputs[0],mi.inputs[1]); nt.links.new(tr.outputs[0],mi.inputs[2]); nt.links.new(t.outputs[1],al.inputs[0]); nt.links.new(tp.outputs[0],al.inputs[1]); nt.links.new(mi.outputs[0],al.inputs[2]); nt.links.new(al.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    V=[];Uv=[]
    def karte(c,u,v,ze,f=.012): i,j=ze%4,ze//4; [V.append(Vector(c)+Vector(u)*a+Vector(v)*e) for a,e in((-1,-1),(1,-1),(1,1),(-1,1))]; [Uv.append(((i+(f if a<0 else 1-f))/4,1-(j+(1-f if e<0 else f))/4)) for a,e in((-1,-1),(1,-1),(1,1),(-1,1))]
    for k in range(95):       # Laubwand als Kronen
        cx,cy,cz,gr=r_.uniform(-19,19),r_.uniform(14,26),r_.uniform(.5,17),r_.uniform(2.4,3.8); hue=r_.random()
        if abs(cx+3.0)<2.4 and cz>7: continue
        for i in range(34): n=Vector(r_.normal(size=3)).normalized(); u=n.cross(Vector(r_.normal(size=3))).normalized(); w_=n.cross(u); s=gr*.42; karte(Vector((cx,cy,cz))+n*gr*.8,u*s,w_*s,int([0,1,0,1,2,2,3][int(min(6,(hue*.75+.25*r_.random())*7))]))
    for k in range(260):      # Gras und Blumen am Wegrand
        sd=-1 if k%2 else 1; x=sd*r_.uniform(2.6,8); y=r_.uniform(-1.6,12)
        if sd>0 and y<0 and x<3: x+=.8
        a=r_.uniform(-.7,.7); s=r_.uniform(.38,.72)*(1 if y>1.5 else .8); ze=int(r_.choice([8,9,10,10,12,13,14],p=[.24,.2,.22,.18,.07,.045,.045])); karte((x,y,s*.96),Vector((math.cos(a),math.sin(a),0))*s,(0,0,s),ze)
    flaeche([(-90,48,-10),(90,48,-10),(90,48,80),(-90,48,80)],[(0,0)]*4,leucht('#ffeb9a',1.0)); flaeche(V,Uv,B)
    F=[];FU=[]; VV,UU=V,Uv; V,Uv=[],[]
    for (x,y,z,s,a,c) in((-1.62,-1.9,2.72,.17,.5,0),(1.62,-1.3,2.95,.18,-.7,1),(1.75,-1.7,.95,.14,1.2,2)): 
        q=Matrix.Rotation(a,3,'Y')@Matrix.Rotation(.5,3,'X'); i0=len(V); karte((x,y,z),q@Vector((s,0,0)),q@Vector((0,0,s)),15); u0,v0=(c%2)*.125,(c//2)*.125; Uv[i0:]=[(.75+u0+(.004 if a_ in(0,3) else .121),.25-v0-(.121 if a_ in(0,1) else .004)) for a_ in range(4)]
    flaeche(V,Uv,B)
    licht_('SUN',4.0,(1.,.88,.66),(-4,-6.5,7),gr=.05); licht_('SUN',4.2,(1.,.90,.52),(-6,-1,9),gr=.05); licht_('AREA',160,(.8,.95,1.),(5,-6,3),(0,0,1.5),5); welt((.78,.92,.90),.7)
    kam((.42,-4.75,1.62),(.06,0,1.66),52,.85,.07); fokus((0,-.75,1.6))
sc.render.engine='CYCLES'; sc.render.resolution_x=sc.render.resolution_y=PX; sc.cycles.samples=SP; sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=12; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.25; sc.render.filepath=f'/home/claude/kart/icons/{WAS}_roh.png'; bpy.ops.render.render(write_still=True)
