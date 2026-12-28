ID=globals().get('ID','kueche')
import bpy, bmesh, json, math, random, sys
from mathutils import Matrix, Vector, noise
D=json.load(open('/home/claude/kart/bl/%s.json'%ID)); H=D['HALF']; N=D['N']; TX,TZ=D['TABLE']['x'],D['TABLE']['z']
random.seed(5); R=random.random
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; G={k:[] for k in('atlas','glas','raum','strasse','tisch','aussen','gobo')}; cur='atlas'; X=Matrix(); ROUGH={}
rgb=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(1,3,5))+(1,)
def M(name,c1,c2=None,scale=.6,rough=.6,stretch=(1,1,1),lo=.35,hi=.65,detail=4,img=None):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=1; ROUGH[name]=rough
    try: b.inputs['Specular IOR Level'].default_value=0
    except Exception: pass
    if img:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='tile'; nt.links.new(u.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs['Base Color'])
    elif c2:
        g=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=[scale*s for s in stretch]; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=detail
        r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi; r.color_ramp.elements[0].color=rgb(c1); r.color_ramp.elements[1].color=rgb(c2)
        nt.links.new(g.outputs['Position'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector']); nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=rgb(c1)
    return m
def add(me,mat,smooth=True,mtx=None):
    me.transform(X@(mtx or Matrix())); o=bpy.data.objects.new('o',me); sc.collection.objects.link(o)
    if mat: me.materials.append(mat)
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); G[cur].append(o); return o
def T(x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1): 
    sm=Matrix.Diagonal((*(s if isinstance(s,tuple) else (s,s,s)),1)); return Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X')@sm
def bm2(bm,mat,smooth=True,mtx=None):
    me=bpy.data.meshes.new('m'); bm.normal_update(); bm.to_mesh(me); bm.free(); return add(me,mat,smooth,mtx)
def lathe(p,mat,mtx=None,seg=40,wave=0,wn=0):
    # p: (Radius, Höhe); doppelte Punkte ergeben harte Kanten
    bm=bmesh.new(); rows=[]
    for i,(r,z) in enumerate(p):
        rows.append([bm.verts.new((0,0,z))] if r<=1e-4 else [bm.verts.new((r*(1+(wave*math.sin(wn*2*math.pi*k/seg) if wave else 0))*math.cos(2*math.pi*k/seg),r*(1+(wave*math.sin(wn*2*math.pi*k/seg) if wave else 0))*math.sin(2*math.pi*k/seg),z)) for k in range(seg)])
    for a,b in zip(rows,rows[1:]):
        for k in range(seg):
            q=[a[k%len(a)],a[(k+1)%len(a)],b[(k+1)%len(b)],b[k%len(b)]]; u=[]
            for v in q:
                if v not in u: u.append(v)
            if len(u)>2:
                try: bm.faces.new(u)
                except ValueError: pass
    return bm2(bm,mat,True,mtx)
def curve(pts,n=5):
    # weiche Profilkurve durch die Punkte
    o=[]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for s in range(n):
            t=s/n; o.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in range(len(b))))
    return [tuple(max(0,q) if j==0 else q for j,q in enumerate(v)) if len(v)==2 else v for v in o]+[pts[-1]]
def box(sx,sy,sz,mat,mtx=None,bev=.2,seg=3):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,sx*.49,sy*.49,sz*.49),segments=seg,profile=.5,affect='EDGES')
    o=bm2(bm,mat,True,mtx); return o
def sph(r,mat,mtx=None,u=24,v=14,disp=0,ds=1):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r)
    if disp:
        for q in bm.verts: q.co+=q.co.normalized()*noise.noise(q.co*ds+Vector((R()*0,3,1)))*disp
    return bm2(bm,mat,True,mtx)
def tube(pts,r,mat,mtx=None,seg=10,closed=False,mats=None,stripe=0):
    # Schlauch entlang von Punkten; r darf eine Liste sein
    P=[Vector(p) for p in pts]; n=len(P); bm=bmesh.new(); rows=[]; up=Vector((0,0,1)); L=0
    for i,p in enumerate(P):
        t=((P[(i+1)%n] if closed or i<n-1 else P[i])-(P[i-1] if closed or i>0 else P[i])).normalized(); s=t.cross(up); s=s.normalized() if s.length>.01 else Vector((1,0,0)); w=s.cross(t); rr=r[i] if isinstance(r,(list,tuple)) else r
        rows.append([bm.verts.new(p+(s*math.cos(2*math.pi*k/seg)+w*math.sin(2*math.pi*k/seg))*rr) for k in range(seg)])
    m=n if closed else n-1
    for i in range(m):
        L+=(P[(i+1)%n]-P[i]).length
        for k in range(seg):
            f=bm.faces.new((rows[i][k],rows[i][(k+1)%seg],rows[(i+1)%n][(k+1)%seg],rows[(i+1)%n][k]))
            if stripe: f.material_index=int((L/stripe+k/seg*2)%2)
    if not closed:
        bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=bm2(bm,mats[0] if mats else mat,True,mtx)
    if mats: o.data.materials.append(mats[1])
    return o
def text(s,size,mat,mtx,ext=.05):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; c.resolution_u=4; o=bpy.data.objects.new('t',c); sc.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); me.materials.clear(); return add(me,mat,False,mtx)
# --- Farben ---
rot=M('rot','#c93a2a','#d64a35',.3,.18); creme=M('creme','#f3e6cc','#fbf3e2',.4,.3); weiss=M('weiss','#f4efe6','#fbf8f2',.3,.2); teal=M('teal','#35827c','#3f938b',.4,.25); blau=M('blau','#3f78a3','#4a88b5',.3,.35)
kaffee=M('kaffee','#3a1c0e','#5a2f17',.5,.08); crema=M('crema','#8a5226','#c08a50',.7,.15); tee=M('tee','#a8551a','#c46f28',.4,.06)
holz=M('holz','#a9713e','#c9935a',.5,.5,(1,1,.12)); holzd=M('holzd','#6e4224','#8b5a33',.5,.45,(1,1,.1)); holzh=M('holzh','#d2a56c','#e6c490',.6,.55,(.25,.25,1.6)); kork=M('kork','#b98650','#d9ad78',2.2,.9)
teig=M('teig','#d59a4e','#f0c98a',.5,.8); kruste=M('kruste','#8a4d1f','#c07a35',.7,.6); toast=M('toast','#e0a95c','#f3d29a',.55,.9,lo=.38,hi=.6,detail=8); pan=M('pan','#b56a28','#dd9a4c',.35,.7,lo=.4,hi=.6); panr=M('panr','#eac07e','#f4d8a4',.8,.8)
butter=M('butter','#f8d45c','#ffe48c',.4,.25); honig=M('honig','#d97e0c','#f3a21e',.25,.08); sirup=M('sirup','#8f4208','#c2660f',.3,.05); marm=M('marm','#8c1020','#b91c30',.7,.1); orange=M('orange','#ec7a14','#f89a2c',1.4,.42); gruen=M('gruen','#4d7a35','#6fa04a',.8,.5); gruend=M('gruend','#355f30','#4b7d3e',.6,.5)
beere=M('beere','#c81e2a','#e03a36',.8,.22); blaub=M('blaub','#2f3a66','#4b5a8f',1.6,.5); kern=M('kern','#f3d37a',rough=.5); ei=M('ei','#e6b88c','#f1cda6',1.6,.45,lo=.3,hi=.7,detail=8); zucker=M('zucker','#e9e2d6','#ffffff',3,.7); rosa=M('rosa','#e58e93','#f2aaa9',.4,.4); gelb=M('gelb','#f0b93a','#f8cd5c',.4,.4); metall=M('metall','#9aa0a3','#b9bfc1',.2,.22); papier=M('papier','#f6ecd8','#fffaf0',1,.8); tinte=M('tinte','#4a2a1c',rough=.8); wachs=M('wachs','#f6e7c4','#fff5dc',.4,.35); flamme=M('flamme','#ffd873',rough=1); strohr=M('strohr','#cf4433','#db5340',.8,.5); strohw=M('strohw','#f7ead2','#fff8ea',.8,.5); fluten=M('fluten','#c48a50','#dcae76',.5,.8,(1,1,3))
glas=M('glas','#ffffff',rough=.03)
A=lambda pts:[(math.cos(a)*r,math.sin(a)*r) for a,r in pts]
# --- Gegenstände (z nach oben, Fuß bei 0) ---
def mug(r):
    b=r*.78; h=r*1.42; lathe(curve([(0,.35),(b*.8,.3),(b*.93,.5),(b,h*.12),(b,h*.5),(b,h*.93)],4)+curve([(b,h*.96),(b*.985,h),(b*.93,h),(b*.9,h*.96)],3)+[(b*.9,h*.8)],rot); lathe([(b*.905,h*.8),(b*.7,h*.80),(b*.45,h*.8),(0,h*.8)],crema); lathe([(b*.62,h*.803),(0,h*.803)],kaffee)
    for i in range(5): sph(b*.13,creme,T(math.cos(i*1.25)*b*.26,math.sin(i*1.25)*b*.26,h*.803,s=(1,1,.05)),12,6)
    tube(curve([(b*.93,0,h*.78),(b*1.28,0,h*.84),(b*1.55,0,h*.62),(b*1.47,0,h*.34),(b*1.12,0,h*.2),(b*.93,0,h*.22)],5),[r*.105]*26,rot,seg=12)
    for z in(.14,.2): lathe([(b*1.004,h*z),(b*1.012,h*(z+.012)),(b*1.004,h*(z+.024))],creme)
def cup(r):
    lathe(curve([(0,.3),(r*.45,.3),(r*.62,.55),(r*.95,1.3),(r,1.55),(r*.93,1.6),(r*.6,.95),(r*.4,.8),(0,.8)],4),weiss); lathe([(r*.985,1.52),(r*1.0,1.6),(r*.96,1.62)],teal)
    b=r*.58; h=r*.85; lathe([(q[0],q[1]+.8) for q in curve([(b*.5,0),(b*.55,.3),(b*.8,h*.3),(b*.97,h*.7),(b,h),(b*.95,h+.12),(b*.9,h*.9),(b*.86,h*.8)],4)],weiss); lathe([(b*.9,h*.82+.8),(0,h*.82+.8)],tee); lathe([(b*1.0,h*.88+.8),(b*1.015,h*.93+.8),(b*1.0,h*.97+.8)],teal)
    tube(curve([(b*.92,0,h*.8+.8),(b*1.35,0,h*.8+.8),(b*1.4,0,h*.45+.8),(b*.85,0,h*.3+.8)],5),[r*.05]*16,weiss,seg=8); box(r*.24,r*.24,r*.2,zucker,T(-r*.72,r*.2,1.75,rz=.4),.12)
    tube([(r*.1,-r*.85,1.7),(r*.6,-r*.6,1.75),(r*.8,-r*.5,1.9)],.18,metall,seg=8); sph(r*.13,metall,T(-r*.03,-r*.88,1.8,rz=.4,s=(1.4,1,.35)),14,8)
def bowl(r):
    lathe(curve([(0,.3),(r*.42,.2),(r*.46,.8),(r*.62,r*.12),(r*.88,r*.34),(r*.98,r*.56),(r*.975,r*.6),(r*.93,r*.58),(r*.86,r*.4)],5),blau); lathe([(r*.99,r*.555),(r*1.0,r*.59),(r*.95,r*.61),(r*.925,r*.575)],weiss); lathe([(r*.92,r*.5),(r*.6,r*.505),(0,r*.505)],weiss)
    for i in range(46):
        a=R()*6.28; d=math.sqrt(R())*r*.8; bm=[teig,honig,kruste][i%3]; torus(r*.06,r*.03,bm,T(math.cos(a)*d,math.sin(a)*d,r*(.51+R()*.03),rx=(R()-.5)*.9,ry=(R()-.5)*.9))
    for i in range(9): a=R()*6.28; d=math.sqrt(R())*r*.7; sph(r*.055,blaub,T(math.cos(a)*d,math.sin(a)*d,r*.54),12,8)
    for i in range(4): a=i*1.6+.4; erd(r*.13,T(math.cos(a)*r*.42,math.sin(a)*r*.42,r*.55,rx=1.2,rz=a))
def torus(a,b,mat,mtx,n=14,m=7):
    bm=bmesh.new(); rows=[[bm.verts.new(((a+b*math.cos(2*math.pi*j/m))*math.cos(2*math.pi*i/n),(a+b*math.cos(2*math.pi*j/m))*math.sin(2*math.pi*i/n),b*math.sin(2*math.pi*j/m))) for j in range(m)] for i in range(n)]
    for i in range(n):
        for j in range(m): bm.faces.new((rows[i][j],rows[(i+1)%n][j],rows[(i+1)%n][(j+1)%m],rows[i][(j+1)%m]))
    return bm2(bm,mat,True,mtx)
def erd(r,mtx,big=False):
    prof=curve([(0,-1.25),(.35,-1.1),(.75,-.5),(.98,.15),(.85,.62),(.4,.8),(0,.78)],4 if big else 2); s=mtx@T(s=r); lathe(prof,beere,s,24 if big else 12)
    for i in range(6): a=i*1.047; sph(.34,gruen,s@T(math.cos(a)*.42,math.sin(a)*.42,.84,rz=a,ry=.35,s=(1.25,.5,.16)),8,5)
    if big:
        tube([(0,0,.8),(.05,0,1.1),(.2,0,1.3)],.07,gruen,s,6)
        for j in range(6):
            z=-.95+j*.27; rr=next(a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]+1e-6) for a,b in zip(prof,prof[1:]) if b[1]>=z)
            for i in range(int(4+rr*9)): a=(i+j*.5)/int(4+rr*9)*6.283; sph(.045,kern,s@T(math.cos(a)*rr,math.sin(a)*rr,z,s=(1,1,1.6)),6,4)
def berry(r): erd(r*.85,T(0,0,r*.72,rx=1.15,rz=.5),True)
def orangef(r): 
    sph(r*.97,orange,T(0,0,r*.94),36,22,r*.03,.9); sph(r*.1,gruen,T(0,0,r*1.88,s=(1,1,.5)),10,6); 
    for a in(0.4,): sph(r*.34,gruend,T(math.cos(a)*r*.33,math.sin(a)*r*.33,r*1.95,rz=a,ry=.25,s=(1.2,.5,.1)),14,7)
def jar(r,inh,deckel,name):
    b=r*.84; h=r*1.75; lathe(curve([(0,.35),(b*.86,.35),(b*.94,.9),(b*.95,h*.2),(b*.95,h*.72),(b*.86,h*.8),(b*.8,h*.82)],4)+[(0,h*.82)],inh)
    if deckel:
        lathe(curve([(b*.86,h*.86),(b*.88,h*.98),(b*.8,h*1.02),(0,h*1.04)],4),rot); lathe(curve([(b*1.24,h*.76),(b*1.1,h*.84),(b*.92,h*.92),(b*.93,h*1.0),(b*.8,h*1.045),(0,h*1.06)],4),tuch,seg=60,wave=.045,wn=14); torus(b*.93,b*.035,holz,T(0,0,h*.905),40,8)
    else:
        lathe([(0,0),(0,0)],holz) if 0 else None; X0=T(b*.1,0,h*.72,ry=.42,rz=.8); tube([(0,0,0),(0,0,h*.95)],b*.075,holz,X0,10)
        for i in range(5): lathe([(0,i*.16*b),(b*.24,i*.16*b+.02),(b*.27,i*.16*b+.05*b),(b*.24,i*.16*b+.1*b),(0,i*.16*b+.1*b)],holz,X0@T(0,0,-b*.2),18)
        sph(b*.2,honig,X0@T(0,0,-b*.1),14,8)
    lathe([(b*1.005,h*.24),(b*1.02,h*.25),(b*1.02,h*.62),(b*1.005,h*.63)],papier)
    for k in range(3): 
        for j,c in enumerate(name): a=k*2.094+(j-(len(name)-1)/2)*.2; text(c,b*.36,tinte,T(math.cos(a)*b*1.03,math.sin(a)*b*1.03,h*.45,rx=math.pi/2,rz=a+math.pi/2),.03)
    global cur; c0=cur; cur='glas'; lathe(curve([(b*.9,0),(b*.99,.5),(b,h*.2),(b,h*.74),(b*.88,h*.84),(b*.86,h*.95)],4)+([(b*.8,h*.95)] if not deckel else []),glas); cur=c0
def honey(r): jar(r,honig,False,'Honig')
def jam(r): jar(r,marm,True,'Kirsche')
def milk(r):
    w=r*1.16; h=r*1.75; box(w,w,h,weiss,T(0,0,h/2),.35); box(w*1.006,w*1.006,h*.42,blau,T(0,0,h*.215),.35)
    for s in range(4):
        X1=T(rz=s*math.pi/2); 
        for i in range(6): sph(w*.125,blau,X1@T((i-2.5)*w*.165,-w*.5,h*.425,s=(1,.045,.8)),12,8)
        text('Milch',w*.33,blau,X1@T(0,-w*.503,h*.74,rx=math.pi/2),.03)
    bm=bmesh.new(); z0=h-.1; z1=h+w*.42; a=w*.49; v=[bm.verts.new(q) for q in((-a,-a,z0),(a,-a,z0),(a,a,z0),(-a,a,z0),(-a,0,z1),(a,0,z1))]
    for f in((0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)): bm.faces.new([v[i] for i in f])
    bm2(bm,weiss,False); box(w*.98,.45,w*.2,blau,T(0,0,z1+w*.06),.1); lathe([(w*.14,0),(w*.15,.2),(w*.15,w*.12),(w*.12,w*.15),(0,w*.15)],rot,T(0,-w*.27,h+w*.2,rx=.72),20)
def salt(r): 
    lathe(curve([(0,.1),(r*.74,.1),(r*.82,.5),(r*.7,r*.9),(r*.5,r*1.7),(r*.52,r*2.0)],5),weiss); lathe(curve([(r*.54,r*2.0),(r*.56,r*2.2),(r*.4,r*2.45),(0,r*2.52)],4),metall)
    for i in range(7): a=i*1.047; q=0 if i==6 else r*.2; sph(r*.045,tinte,T(math.cos(a)*q,math.sin(a)*q,r*2.49),8,5)
    lathe([(r*.725,r*.8),(r*.735,r*.84),(r*.70,r*.92)],teal)
def pepper(r): lathe(curve([(0,.1),(r*.78,.1),(r*.84,.5),(r*.74,r*.5),(r*.46,r*.95),(r*.42,r*1.3),(r*.6,r*1.75),(r*.62,r*1.95),(r*.5,r*2.05)],5)+curve([(r*.5,r*2.08),(r*.66,r*2.3),(r*.62,r*2.75),(r*.36,r*2.98),(r*.14,r*3.02)],4),holzd); sph(r*.15,metall,T(0,0,r*3.12),14,10); lathe([(r*.5,r*2.04),(r*.53,r*2.07),(r*.5,r*2.1)],metall)
def egg(r): lathe(curve([(0,.2),(r*.55,.15),(r*.58,.5),(r*.25,r*.3),(r*.24,r*.5),(r*.6,r*.75),(r*.76,r*1.15),(r*.73,r*1.2),(r*.6,r*.95)],5),gelb); lathe([(r*.745,r*1.05),(r*.77,r*1.12),(r*.755,r*1.17)],creme); sph(r*.68,ei,T(0,0,r*1.42,s=(1,1,1.32)),32,20)
def pancakes(r):
    lathe(curve([(0,.3),(r*.6,.3),(r*.72,.6),(r*.97,1.5),(r,1.75),(r*.95,1.8),(r*.7,1.05),(0,.95)],4),teal); lathe([(r*.975,1.7),(r*.995,1.8),(r*.95,1.86)],creme)
    z=1.1
    for i in range(6):
        q=r*(.66+R()*.05); t=1.45; o=T((R()-.5)*r*.07,(R()-.5)*r*.07,z,rz=R()*6); lathe(curve([(0,0),(q*.92,0),(q*.99,t*.25),(q,t*.5)],4),panr,o,36,.015,5); lathe(curve([(q,t*.5),(q*.98,t*.8),(q*.9,t*.99),(0,t)],4),pan,o,36,.015,5); z+=t*.96
    lathe(curve([(0,.32),(r*.36,.3),(r*.47,.12),(r*.5,-.1)],3),sirup,T(0,0,z),48,.16,5)
    for i,l in enumerate((3.4,5.2,2.6,4.4,3.8)): a=(i+.25)*1.2566; q=r*.66; tube(curve([(math.cos(a)*r*.45,math.sin(a)*r*.45,z+.15),(math.cos(a)*q*.96,math.sin(a)*q*.96,z+.05),(math.cos(a)*q*1.04,math.sin(a)*q*1.04,z-l*.45),(math.cos(a)*q*1.04,math.sin(a)*q*1.04,z-l)],4),[.5]*11+[.62,.6],sirup,seg=8); sph(.68,sirup,T(math.cos(a)*q*1.04,math.sin(a)*q*1.04,z-l),10,8)
    box(r*.3,r*.3,r*.13,butter,T(0,0,z+r*.09,rz=.5),.3); 
    for i in range(3): erd(r*.12,T(math.cos(i*2.1+1)*r*.33,math.sin(i*2.1+1)*r*.33,z+r*.1,rx=1.1,rz=i*2))
    for i in range(6): a=i*1.047+.3; sph(r*.05,blaub,T(math.cos(a)*r*.8,math.sin(a)*r*.8,1.9),12,8)
def candle(r): 
    lathe(curve([(0,.2),(r*.8,.2),(r*.95,.9),(r*.97,1.3),(r*.9,1.25),(r*.55,.7),(0,.7)],4),rosa); lathe(curve([(r*.44,.6),(r*.44,r*1.7),(r*.42,r*1.8),(r*.36,r*1.78),(0,r*1.68)],4),wachs,None,24,.02,3); tube([(0,0,r*1.68),(.05,0,r*1.88)],.12,tinte,seg=6); lathe(curve([(0,0),(r*.1,r*.1),(r*.11,r*.2),(r*.05,r*.4),(0,r*.55)],4),flamme,T(.05,0,r*1.84),14)
    torus(r*.3,r*.07,rosa,T(r*1.05,0,1.2,rx=math.pi/2),18,8)
def vase(r):
    lathe(curve([(0,.2),(r*.5,.2),(r*.62,.6),(r*.86,r*.7),(r*.7,r*1.35),(r*.42,r*1.75),(r*.5,r*2.0),(r*.45,r*2.0),(r*.36,r*1.75)],5),creme); lathe([(r*.868,r*.62),(r*.885,r*.7),(r*.862,r*.8)],teal)
    for i in range(9):
        a=i*2.4; s=.25+.5*((i*7)%9)/9; hh=r*(3.3+((i*5)%9)/9*1.5); p=(math.cos(a)*s*r*1.5,math.sin(a)*s*r*1.5,hh); tube(curve([(0,0,r*1.6),(p[0]*.3,p[1]*.3,r*2.3),p],4),.2,gruend,seg=6); f=T(*p,ry=s*.9,rz=a)
        if i%3==0:
            for k in range(6): sph(r*.24,[rosa,rot][i%2],f@T(math.cos(k*1.047)*r*.12,math.sin(k*1.047)*r*.12,r*.1,s=(.75,.75,1.5)),10,8)
        else:
            for k in range(11): b=k*.571; sph(r*.2,[weiss,gelb][i%3-1],f@T(math.cos(b)*r*.3,math.sin(b)*r*.3,0,rz=b,ry=-.25,s=(1.25,.5,.14)),8,5)
            sph(r*.15,honig,f@T(0,0,.1,s=(1,1,.6)),12,7)
        if i%2: sph(r*.4,gruen,T(p[0]*.6,p[1]*.6,r*2.4+i*.2,rz=a,ry=-.7,s=(1.4,.4,.08)),12,6)
def croissant(r):
    box(r*1.7,r*1.35,.7,holz,T(0,0,.35),.3); n=60; pts=[];rad=[]
    for i in range(n+1):
        t=i/n; a=math.pi*(.12+t*.76)*1.12-.18; pts.append((math.cos(a)*r*.66,math.sin(a)*r*.66-r*.36,.7+r*.3*math.sin(math.pi*t)**.6+.3)); e=math.sin(math.pi*t)**.75; seg=(t*9)%1; rad.append(r*(.06+.30*e)*(1.0-.17*seg))
    tube(pts,rad,M('croi','#a75f22','#e2a350',.9,.38,lo=.3,hi=.68,detail=6),seg=18)
    for i in range(22): sph(.18+R()*.2,teig,T((R()-.5)*r*1.6,(R()-.5)*r*1.2,.8),6,4)
tuch=M('tuch','#d9543f','#f7ead2',.55,.9,lo=.49,hi=.51,detail=0)
MK=dict(mug=mug,cup=cup,bowl=bowl,berry=berry,orange=orangef,honey=honey,jam=jam,milk=milk,salt=salt,pepper=pepper,egg=egg,pancakes=pancakes,candle=candle,vase=vase,croissant=croissant)
