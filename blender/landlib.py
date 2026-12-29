# Gemeinsames für die Rennstrecken: Licht je Strecke, Pflanzen aus vielen kleinen Blattflächen. Blender-Achsen: x = x, y = -z, z = Höhe
import bpy, math, numpy as np, json, random
from mathutils import Vector, Matrix
# sonne: Richtung ZUR Sonne in Spielachsen (x, y hoch, z), stark, farbe, himmel (Umgebungslicht oben), boden (Licht von unten)
LICHT={
 'spielberg':dict(sonne=(-.42,1.,.62),stark=4.3,farbe=(1.,.955,.88),himmel=(.42,.60,.92),hs=.95,boden=(.20,.26,.10),winkel=.9),
 'spa':dict(sonne=(-.72,1.,.38),stark=4.1,farbe=(1.,.955,.89),himmel=(.43,.60,.90),hs=.95,boden=(.15,.21,.09),winkel=.9),
 'portimao':dict(sonne=(-.55,1.,-.40),stark=4.4,farbe=(1.,.885,.70),himmel=(.50,.60,.78),hs=.90,boden=(.32,.26,.12),winkel=1.),
 'zandvoort':dict(sonne=(-1.,.27,-.34),stark=4.4,farbe=(1.,.60,.26),himmel=(.62,.50,.62),hs=.80,boden=(.24,.20,.13),winkel=1.6),
}
def neu():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_adaptive_sampling=True; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=3; sc.cycles.transparent_max_bounces=8; sc.render.threads_mode='AUTO'
    sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; return sc
def licht(sc,ID,az=0):
    L=LICHT[ID]; v=Vector((L['sonne'][0],-L['sonne'][2],L['sonne'][1])).normalized(); v=Matrix.Rotation(az,3,'Z')@v
    s=bpy.data.lights.new('sonne','SUN'); s.energy=L['stark']; s.color=L['farbe']; s.angle=math.radians(L['winkel']); o=bpy.data.objects.new('sonne',s); o.rotation_euler=v.to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; g=nt.nodes.new('ShaderNodeTexGradient'); m=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); r=nt.nodes.new('ShaderNodeValToRGB')
    sep=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sep.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; nt.links.new(sep.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=L['hs']
    e=r.color_ramp.elements; e[0].position=.47; e[0].color=(*L['boden'],1); e[1].position=.52; h=L['himmel']; e[1].color=(*[min(1,c*1.12+.05) for c in h],1); n=e.new(1.); n.color=(*[c*.8 for c in h],1)
    return o
def lin(h):
    h=h.lstrip('#'); h=h if len(h)==6 else ''.join(q*2 for q in h); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
def blattmat(name,durch=.35,rough=.6):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='f'; d=nt.nodes.new('ShaderNodeBsdfDiffuse'); t=nt.nodes.new('ShaderNodeBsdfTranslucent'); x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=durch; o=nt.nodes.new('ShaderNodeOutputMaterial')
    hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=1.25; hs.inputs['Hue'].default_value=.485; nt.links.new(a.outputs[0],hs.inputs['Color'])
    nt.links.new(a.outputs[0],d.inputs[0]); nt.links.new(hs.outputs[0],t.inputs[0]); nt.links.new(d.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0]); return m
class Netz:
    def __init__(s): s.v=[]; s.f=[]; s.c=[]
    def karte(s,p,l,b,lx,bx,c):          # p Mitte, l/b Richtungen (n,3), Länge, Breite, Farbe (n,3)
        n=len(p); a=p-l*lx[:,None]*.5; e=p+l*lx[:,None]*.5; w=b*bx[:,None]*.5; q=np.stack([a-w*.55,a+w*.55,e+w,e-w],1); s.add(q,c)
    def add(s,q,c): s.v.append(q.reshape(-1,3)); s.c.append(np.repeat(c,4,0))
    def rohr(s,pts,rad,c,k=7):
        pts=np.array(pts,float)
        for i in range(len(pts)-1):
            d=pts[i+1]-pts[i]; d/=np.linalg.norm(d); a=np.cross(d,[.3,.9,.1]); a/=np.linalg.norm(a); b=np.cross(d,a); w=np.arange(k+1)*2*np.pi/k; R=np.cos(w)[:,None]*a+np.sin(w)[:,None]*b
            A=pts[i]+R*rad[i]; B=pts[i+1]+R*rad[i+1]; q=np.stack([A[:-1],A[1:],B[1:],B[:-1]],1); s.add(q,np.repeat(np.array(c)[None],k,0))
    def objekt(s,name,mat,sc=None):
        v=np.concatenate(s.v); c=np.concatenate(s.c); n=len(v)//4; me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(len(v)); me.loops.foreach_set('vertex_index',np.arange(len(v),dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*4); me.update(calc_edges=True)
        a=me.color_attributes.new('f','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.hstack([c,np.ones((len(c),1))]).astype(np.float32).ravel()); me.materials.append(mat); o=bpy.data.objects.new(name,me); (sc or bpy.context.scene).collection.objects.link(o); return o
def norm(a): return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9)
def mix(a,b,t): return np.array(a)[None]*(1-t[:,None])+np.array(b)[None]*t[:,None]
def nadelbaum(sd,dunkel,hell,breit=.25,dichte=1.,name='nadel'):   # Höhe 1
    r=np.random.default_rng(sd); N=Netz(); N.rohr([(0,0,-.02),(0,0,.5),(0,0,.97)],[.022,.013,.002],lin('#5a3d28')); P=[];Lr=[];B=[];lx=[];bx=[];C=[]
    for i in range(30):
        h=.07+.9*(i/29)**.93; R=breit*(1-h)**.82*(.9+.2*r.random())+.004; k=max(5,int(13*(1-h*.55)*dichte))
        for j in range(k):
            w=j/k*6.283+i*1.9+r.normal()*.18; R1=R*(.72+.4*r.random()); d=np.array([math.cos(w),math.sin(w),0]); fall=-.30-.28*(1-h); n=max(3,int(R1/.0155))
            t=(np.arange(n)+.6)/n; pt=d[None]*(R1*t)[:,None]; pt[:,2]=h+R1*(fall*t+.30*t**2.2); q=np.array([-d[1],d[0],0])
            for s in(-1,1,0):
                p=pt+r.normal(size=(n,3))*.0035; l=norm(d[None]*(.75)+q[None]*s*.75+np.array([0,0,-.22])[None]+r.normal(size=(n,3))*.18); b=norm(np.cross(l,np.array([0,0,1.])+r.normal(size=(n,3))*.45)); le=(.05-.02*t)*(1 if s else .8)*(1.2-.82*h)
                P.append(p+l*le[:,None]*.4);Lr.append(l);B.append(b);lx.append(le);bx.append(le*.42);C.append(mix(dunkel,hell,np.clip(t**1.6*.9+r.normal(size=n)*.10+(.12 if s==0 else 0),0,1)))
    N.karte(*map(np.concatenate,(P,Lr,B,lx,bx,C))); return N.objekt(name,blattmat('blatt',.22))
def blattwolke(N,r,mitten,rad,anz,gr,dunkel,hell,platt=1.,schmal=.7,rand=.35):
    mitten=np.array(mitten,float); rad=np.array(rad,float); g=rad**2/np.sum(rad**2); idx=r.choice(len(mitten),anz,p=g); n=norm(r.normal(size=(anz,3))); f=1-rand*r.random(anz)**2; off=n*(rad[idx]*f)[:,None]; off[:,2]*=platt; p=mitten[idx]+off
    zu=np.zeros(anz,bool)
    for m,R in zip(mitten,rad): zu|=(np.linalg.norm((p-m)/np.array([1,1,platt]),axis=1)<R*.6)
    p=p[~zu]; n=n[~zu]; k=len(p); d=norm(n+r.normal(size=(k,3))*.55); l=norm(np.cross(d,r.normal(size=(k,3)))); b=np.cross(d,l); s=gr*(.7+.6*r.random(k)); z=(p[:,2]-p[:,2].min())/np.ptp(p[:,2]); N.karte(p,l,b,s*1.25,s*schmal*1.25,mix(dunkel,hell,np.clip(.15+.55*z+.25*n[:,2]+r.normal(size=k)*.16,0,1)))
def laubbaum(sd,dunkel,hell,name='laub'):     # Höhe 1
    r=np.random.default_rng(sd); N=Netz(); st=lin('#6d5642'); N.rohr([(0,0,-.02),(.01,0,.2),(-.01,.01,.42),(0,0,.7)],[.034,.026,.02,.008],st); M=[];R=[]
    for i in range(24):
        w=i*2.4; z=.36+.5*((i+.5)/24); q=.27*math.sin(math.pi*min(1,((z-.24)/.78))**.8)*(.75+.4*r.random()); M.append((math.cos(w)*q,math.sin(w)*q,z)); R.append(.095+.05*r.random())
        if i%4==0: N.rohr([(0,0,z-.22),M[-1]],[.012,.004],st,5)
    M.append((0,0,.86));R.append(.12); blattwolke(N,r,M,R,15000,.021,dunkel,hell); return N.objekt(name,blattmat('blatt2',.3))
def busch(sd,dunkel,hell,breit=.62,blatt=.045,name='busch',anz=8000):   # Höhe ~1, Breite 2*breit..
    r=np.random.default_rng(sd); N=Netz(); M=[];R=[]
    for i in range(13): w=i*2.4; q=breit*math.sqrt(i/13)*(.85+.3*r.random()); M.append((math.cos(w)*q,math.sin(w)*q,.18+.5*(1-(q/breit)**2)*(.75+.4*r.random()))); R.append(.24+.12*r.random())
    blattwolke(N,r,M,R,anz,blatt,dunkel,hell,.85); v=N.v[-1]; v[:,2]=np.maximum(v[:,2],-.02); return N.objekt(name,blattmat('blatt3',.28))
def schirmkiefer(sd,dunkel,hell,name='kiefer',neig=.05,flach=.42):   # Höhe 1
    r=np.random.default_rng(sd); N=Netz(); st=lin('#8a5b3d'); a=r.random()*6; dx,dy=math.cos(a)*neig,math.sin(a)*neig; N.rohr([(0,0,-.02),(dx*.4,dy*.4,.25),(dx,dy,.52)],[.032,.025,.02],st); M=[];R=[]
    for i in range(17):
        w=i*2.4; q=.36*math.sqrt((i+.3)/17)*(.85+.3*r.random()); m=(dx+math.cos(w)*q,dy+math.sin(w)*q,.83-.16*(q/.36)**2+r.normal()*.02); M.append(m); R.append(.125+.05*r.random())
        if i%2==0: N.rohr([(dx,dy,.5),(dx+math.cos(w)*q*.55,dy+math.sin(w)*q*.55,.66),m],[.014,.009,.004],st,5)
    blattwolke(N,r,M,R,15000,.026,dunkel,hell,flach+.25,.28,.3); return N.objekt(name,blattmat('blatt4',.2))
ARTEN={
 'spielberg':lambda:[nadelbaum(1,lin('#2a6030'),lin('#7dbb55'),.23,name='b0'),nadelbaum(2,lin('#306a38'),lin('#8bc55e'),.29,name='b1'),laubbaum(3,lin('#3f7526'),lin('#9ccc4a'),'b2'),busch(4,lin('#3a6f27'),lin('#93c350'),name='b3')],
 'spa':lambda:[nadelbaum(5,lin('#22552f'),lin('#66a452'),.21,name='b0'),nadelbaum(6,lin('#285e36'),lin('#74b05a'),.26,name='b1'),laubbaum(7,lin('#33692a'),lin('#83b84a'),'b2'),busch(8,lin('#2f6229'),lin('#79ad48'),name='b3')],
 'zandvoort':lambda:[busch(9,lin('#55773a'),lin('#b0bf66'),.62,.05,'b0'),busch(10,lin('#668544'),lin('#c6c970'),.7,.04,'b1'),schirmkiefer(11,lin('#3f6c3c'),lin('#93b25e'),'b2',.16,.6),busch(12,lin('#8a9658'),lin('#ddd090'),.55,.035,'b3')],
 'portimao':lambda:[schirmkiefer(13,lin('#2f5a2b'),lin('#7fa646'),'b0'),schirmkiefer(14,lin('#38602c'),lin('#8fae4c'),'b1',.1,.5),laubbaum(15,lin('#4c6433'),lin('#9caa62'),'b2'),busch(16,lin('#5b6a35'),lin('#adb060'),.6,.04,'b3')]}
