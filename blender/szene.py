import bpy, bmesh, json, math, random, sys
from mathutils import Matrix, Vector, noise
D=json.load(open('/home/claude/kart/bl/kueche.json')); H=D['HALF']; N=D['N']; TX,TZ=D['TABLE']['x'],D['TABLE']['z']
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
for i,p in enumerate(D['PROPS']): X=T(p[1],-p[2],0,rz=(i*1.7)%6.28); MK[p[0]](p[3])
X=Matrix()
# --- Strecke ---
P=D['pts']; q=lambda i:P[i%N]
def at(i,s,dy=0): p=q(i); return Vector((p[0]+math.cos(p[3])*s, -(p[2]-math.sin(p[3])*s), p[1]+s*p[4]+dy))
cur='strasse'; bm=bmesh.new(); ut=bm.loops.layers.uv.new('tile'); ul=bm.loops.layers.uv.new('licht'); ROWS=8; per=N/55
for r in range(ROWS):
    a0=N*r//ROWS; a1=N*(r+1)//ROWS; prev=None
    for i in range(a0,a1+1):
        c=(bm.verts.new(at(i,H,.05)),bm.verts.new(at(i,-H,.05)))
        if prev:
            f=bm.faces.new((prev[0],prev[1],c[1],c[0])); f.normal_update()
            for l,(s,j) in zip(f.loops,((0,i-1),(1,i-1),(1,i),(0,i))): l[ut].uv=(s,j/per); l[ul].uv=(.004+.992*(j-a0)/(a1-a0),(r+.03+.94*s)/ROWS)
        prev=c
o=bm2(bm,M('road','#fff',img='/home/claude/kart/bl/r_kueche.png')); strasse=o
if o.data.polygons[0].normal.z<0: o.data.flip_normals()
def heli(pts,r,mats,tw=.5,seg=16,baender=4):
    # Rohr mit sauber mitlaufenden Spiralstreifen
    P=[Vector(p) for p in pts]; Q=[P[0]]; 
    for a,b in zip(P,P[1:]):
        n=max(1,int((b-a).length/(r*.9))); Q+=[a.lerp(b,k/n) for k in range(1,n+1)]
    P=Q; n=len(P); bm=bmesh.new(); rows=[]; L=0; f=len(mats)*2
    for i,p in enumerate(P):
        if i: L+=(p-P[i-1]).length
        t=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized(); s=t.cross(Vector((0,0,1))); s=s.normalized() if s.length>.01 else Vector((1,0,0)); w=s.cross(t); rows.append([bm.verts.new(p+(s*math.cos(a)+w*math.sin(a))*r) for a in[2*math.pi*k/seg+L*tw/r*.5 for k in range(seg)]])
    for i in range(n-1):
        for k in range(seg): q=bm.faces.new((rows[i][k],rows[i][(k+1)%seg],rows[i+1][(k+1)%seg],rows[i+1][k])); q.material_index=(k*baender//seg)%len(mats)
    a=bm.faces.new(rows[0][::-1]); b=bm.faces.new(rows[-1]); a.material_index=b.material_index=1; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=bm2(bm,mats[0],True); [o.data.materials.append(m) for m in mats[1:]]; return o

# --- Leitplanken mit eigener, sauberer Streifen-Oberfläche ---
RAND=[]
def rand(L,r): RAND.append(([Vector(p) for p in L],r))
def bau_rand():
    global cur
    if not RAND: return
    alt=cur; cur='rand'; G['rand']=[]; SEG=14; bm=bmesh.new(); ut=bm.loops.layers.uv.new('tile'); ul=bm.loops.layers.uv.new('licht'); R0=RAND[0][1]; um=2*math.pi*R0; n=2048; teile=[]; p=30.
    laenge=lambda P:[0]+[sum((b-a).length for a,b in zip(P[:k+1],P[1:k+1])) for k in range(1,len(P))]
    data=[(P,laenge(P)) for P,_ in RAND]
    while True:   # größte Auflösung suchen, bei der alles in ein Bild passt
        W=(n-8)/p; hz=um*p+5; reihen=int(n//hz); x=0; y=0; plan=[]; ok=True
        for P,S in data:
            a=0
            while a<len(P)-1:
                b=a+1
                while b<len(P)-1 and S[b+1]-S[a]<=W-x: b+=1
                if S[b]-S[a]>W-x:
                    y+=1; x=0; continue
                plan.append((P,S,a,b,x,y)); x+=S[b]-S[a]+8/p; a=b
                if x>W-3: y+=1; x=0
        if y<reihen: break
        p*=.97
    for P,S,a,b,x,y in plan:
        prev=None
        for i in range(a,b+1):
            t=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized(); s=t.cross(Vector((0,0,1))).normalized(); w=s.cross(t); c=[bm.verts.new(P[i]+(s*math.cos(q)+w*math.sin(q))*R0) for q in[-math.pi/2+2*math.pi*k/SEG for k in range(SEG+1)]]
            if prev:
                for k in range(SEG):
                    fc=bm.faces.new((prev[k],prev[k+1],c[k+1],c[k]))
                    for l,(kk,ii) in zip(fc.loops,((k,i-1),(k+1,i-1),(k+1,i),(k,i))): l[ut].uv=(S[ii]/STREIF,kk/SEG); l[ul].uv=((4+(x+S[ii]-S[a])*p)/n,(y*hz+2+kk/SEG*um*p)/n)
            prev=c
    o=bm2(bm,M('rand','#ffffff',rough=RANDR,img='/home/claude/kart/bl/s_%s.png'%ID),True); m=o.data; f=m.polygons[3]; 
    P=RAND[0][0]; 
    if f.normal.dot(f.center-min(P,key=lambda q:(q-f.center).length))<0: m.flip_normals()
    m.normals_split_custom_set([(0,0,0)]*len(m.loops)) if 0 else None; print('Rand',len(plan),'Stücke',round(p,1),'Pixel je Einheit'); cur=alt
STREIF,RANDR=5.2,.42
cur='atlas'
def strip(rows,mat,smooth=False):
    bm=bmesh.new(); pv=None
    for r in rows:
        c=[bm.verts.new(v) for v in r]
        if pv:
            for a,b,d,e in zip(pv,pv[1:],c[1:],c): bm.faces.new((a,b,d,e))
        pv=c
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return bm2(bm,mat,smooth)
for s in(1,-1):   # Unterbau und Strohhalm-Leitplanken
    seg=[]; rail=[]
    def wall(rows,i,s=s):   # Außenseite muss nach außen zeigen, sonst bleibt sie schwarz
        o=strip(rows,fluten); c=at(i-len(rows)//2,0); f=o.data.polygons[len(o.data.polygons)//2]; d=Vector((f.center.x-c.x,f.center.y-c.y,0))
        if f.normal.dot(d)<0: o.data.flip_normals()
    for i in range(N+1):
        h=q(i)[1]+s*H*q(i)[4]
        if h>.1: seg.append((at(i,s*H,.03),at(i,s*(H+.25),-.3),Vector((*at(i,s*(H+.25)).xy,0))))
        elif seg: wall(seg,i); seg=[]
        if q(i)[6 if s>0 else 7]: rail.append(at(i,s*(H+.15),.72))
        elif rail:
            if len(rail)>3: (rand(rail,.72),[sph(.70,strohr,Matrix.Translation(e),14,9) for e in(rail[0],rail[-1])])
            rail=[]
    if seg: wall(seg,N)
bau_rand()
for c in D['CUBES']: 
    a=random.uniform(-.25,.25); box(2.7,2.7,2.4,zucker,T(c['x'],-c['z'],1.2,rz=c['a']+a),.28,2)
for rp in D['RAMPS']:
    p=q(rp['i']); X=Matrix.Translation(at(rp['i'],0,.06))@Matrix.Rotation(p[3]-math.pi/2,4,'Z')@Matrix.Rotation(-math.atan(p[5]),4,'Y'); L,hh,w=rp['len'],rp['h'],rp['half']   # lokale x-Achse = Fahrtrichtung
    def slab(inset,z0,z1,mat):
        # Toastscheibe: vorne rund, oben breiter „Ohren“
        out=[]; n=10; a=L*.5-inset; b=w-inset
        for k in range(48): t=k/48*2*math.pi; e=.32; cx=math.copysign(abs(math.cos(t))**e,math.cos(t))*a; cy=math.copysign(abs(math.sin(t))**e,math.sin(t))*b; cy*=1+.035*math.sin(cx/a*3.2); out.append((cx+L/2,cy))
        bm=bmesh.new(); top=[bm.verts.new((x,y,x*hh/L+z1-.02)) for x,y in out]; bot=[bm.verts.new((x,y,max(-.05,x*hh/L+z0))) for x,y in out]; bm.faces.new(top); bm.faces.new(bot[::-1])
        for k in range(48): bm.faces.new((bot[k],bot[(k+1)%48],top[(k+1)%48],top[k]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm2(bm,mat,False)
    slab(0,-1.5,0,kruste); slab(.55,-.4,.05,toast); 
    bm=bmesh.new(); v=[bm.verts.new(c) for c in((1.5,-w*.8,0),(L-.6,-w*.8,0),(L-.6,w*.8,0),(1.5,w*.8,0),(L-.6,-w*.8,hh-1.3),(L-.6,w*.8,hh-1.3))]
    for f in((0,1,4),(3,5,2),(1,2,5,4),(0,4,5,3)): bm.faces.new([v[k] for k in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm2(bm,teig,False); sl=math.atan(hh/L); box(3.6,4.2,.5,butter,T(L*.55,0,hh*.55+.2,ry=-sl,rz=.0),.2)
    for k in range(2): sph(1.5,butter,T(L*.55-1.2+k*2,1.6-k*3.4,hh*.55+.12+(k*2-1.2)*hh/L,ry=-sl,s=(1.2,1,.12)),14,7)
# Start: zwei Kochlöffel mit Wimpeln
X=Matrix.Translation(at(D['START'],0))@Matrix.Rotation(q(D['START'])[3]-math.pi/2,4,'Z')
for s in(1,-1):
    y=s*(H+2.2); lathe(curve([(0,0),(2.1,0),(2.2,.4),(2.2,2.6),(2.0,3),(0,3)],3),kork,T(0,y,0),24); tube([(0,y,2),(0,y,16)],[.55,.42],holz,seg=12); sph(1.9,holz,T(0,y,17.4,s=(.35,.85,1.25)),22,14); sph(1.5,holzd,T(-.32,y,17.5,s=(.28,.85,1.25)),18,10); torus(.5,.16,rot,T(0,y,14.2),16,6)
ban=[]
for k in range(25): t=k/24*2-1; ban.append((Vector((math.sin(t*7)*.12,t*(H+1.7),13.9-(1-t*t)*.7)),Vector((math.sin(t*7+.5)*.18,t*(H+1.7),10.6-(1-t*t)*.7))))
strip(ban,papier,True).modifiers.new('s','SOLIDIFY').thickness=.12
for sd in(1,-1): text('START',2.7,rot,T(-.24*sd,0,11.6,rx=math.pi/2,rz=-sd*math.pi/2),.05)
for k in range(9): 
    t=(k+.5)/9*2-1; y=t*(H+1.7); z=10.6-(1-t*t)*.7; bm=bmesh.new(); v=[bm.verts.new(c) for c in((0,y-.8,z),(0,y+.8,z),(0,y,z-1.7))]; bm.faces.new(v); bm2(bm,[rot,teal,gelb][k%3],False).modifiers.new('s','SOLIDIFY').thickness=.1
X=Matrix()
# --- Kleinkram auf dem Tisch ---
free=lambda x,y,d:all((p[0]-x)**2+(p[2]+y)**2>(H+d)**2 for p in P[::3]) and all((p[1]-x)**2+(p[2]+y)**2>(p[3]+d)**2 for p in D['PROPS'])
def scat(n,d,f):
    c=0;t=0
    while c<n and t<n*40:
        t+=1; x=(R()*2-1)*(TX-5); y=(R()*2-1)*(TZ-5)
        if free(x,y,d): f(x,y); c+=1
scat(46,1.6,lambda x,y:torus(.8,.38,[teig,honig,kruste][int(R()*3)],T(x,y,.38,rx=(R()>.8)*.6),16,8)); scat(26,2,lambda x,y:sph(.85,blaub,T(x,y,.8),14,9)); scat(130,1,lambda x,y:sph(.16+R()*.32,[teig,kruste,toast][int(R()*3)],T(x,y,.12,rx=R()*3),6,4)); scat(9,3,lambda x,y:sph(1.5,gruen,T(x,y,.25,rz=R()*6,s=(1.4,.6,.1)),12,6)); scat(14,2.6,lambda x,y:box(2.3,2.3,2.1,zucker,T(x,y,1.05,rz=R()*3),.25,2)); scat(7,3.4,lambda x,y:erd(1.5,T(x,y,1.2,rx=1.2,rz=R()*6),False))
def spoon(x,y,a): 
    o=T(x,y,.5,rz=a); tube([(0,0,0),(7,0,.4),(16,0,.35)],[.42,.38,.75],metall,o,10); sph(2.4,metall,o@T(-2.6,0,.15,s=(1.35,.85,.22)),22,12)
for x,y,a in((-34,62,.2),(120,-88,2.9),(-128,-6,1.3),(30,-52,.5),(-60,-28,.3),(60,12,2.6),(-40,-72,.1),(128,70,1.8)):
    if all(free(x+math.cos(a)*t,y+math.sin(a)*t,2.5) for t in range(-6,18,2)): spoon(x,y,a); print('Löffel',x,y)
# --- Tisch ---
cur='tisch'; bm=bmesh.new(); ut=bm.loops.layers.uv.new('tile'); ul=bm.loops.layers.uv.new('licht'); f=bm.faces.new([bm.verts.new(v) for v in((-TX,-TZ,0),(TX,-TZ,0),(TX,TZ,0),(-TX,TZ,0))])
for l in f.loops: c=l.vert.co; l[ut].uv=(c.x/16,c.y/16); l[ul].uv=((c.x+TX)/2/TX,(c.y+TZ)/2/TZ)
tisch=bm2(bm,M('cloth','#fff',img='/home/claude/kart/bl/t_kueche.png'),False)
# --- Küche ---
cur='raum'; F=-185; wand=M('wand','#efd3a4','#f5dfb8',.012,.9); wandg=M('wandg','#7fa58f','#8cb29b',.012,.9); diele=M('diele','#9c6a3e','#c08c58',.05,.5,(1,.12,1)); fuge=M('fuge','#6e4526',rough=.8); front=M('front','#7fa99a','#8bb5a5',.02,.4); platte=M('platte','#8a5630','#ab7444',.06,.35,(.15,1,1)); rahm=M('rahm','#f7efdf','#fffaf0',.05,.4); vorh=M('vorh','#e8a98a','#f3c3a5',.03,.9); terr=M('terr','#b9613c','#cf7b52',.08,.8); kach=M('kach','#eef0e6','#fbfaf2',.06,.2); buch=[M('b%d'%i,c,rough=.7) for i,c in enumerate(('#b5452f','#dca33a','#35726f','#5b6f9c','#e9d9b8','#8c4a5a'))]; himmel=M('decke','#f2e4c8','#f8eed8',.02,.9); licht=M('licht','#fff1c8',rough=.6)
Wx,Wb,Wf,Wt=565,448,-507,330
for i in range(30): box(2*Wx,31.4,4,diele,T(0,Wf+16+i*32,F-2+(i%3)*.15),.5,1)
box(2*Wx,970,3,fuge,T(0,-30,F-4),0)
wx0,wx1,wz0,wz1=-330,70,22,250   # Fensteröffnung
box(wx0+Wx,8,Wt-F,wand,T((wx0-Wx)/2,Wb,(Wt+F)/2),0); box(Wx-wx1,8,Wt-F,wand,T((wx1+Wx)/2,Wb,(Wt+F)/2),0); box(wx1-wx0,8,wz0-F,wand,T((wx0+wx1)/2,Wb,(wz0+F)/2),0); box(wx1-wx0,8,Wt-wz1,wand,T((wx0+wx1)/2,Wb,(Wt+wz1)/2),0)
for x in(Wx,-Wx): box(8,960,Wt-F,wandg if x<0 else wand,T(x,-30,(Wt+F)/2),0)
box(2*Wx,8,Wt-F,wand,T(0,Wf,(Wt+F)/2),0)
dec=box(2*Wx,970,6,himmel,T(0,-30,Wt),0); balk=[box(2*Wx,20,22,holz,T(0,y,Wt-12),2) for y in(-380,-190,0,190,380)]
for x in(wx0,wx1,(wx0+wx1)/2,(wx0*3+wx1)/4,(wx0+wx1*3)/4): box(12 if x in(wx0,wx1) else 8,14,wz1-wz0,rahm,T(x,Wb-3,(wz0+wz1)/2),1.5,2)
for z in(wz0,wz1,wz0+(wz1-wz0)*.62): box(wx1-wx0+12,14,12 if z in(wz0,wz1) else 7,rahm,T((wx0+wx1)/2,Wb-3,z),1.5,2)
box(wx1-wx0+50,34,7,rahm,T((wx0+wx1)/2,Wb-16,wz0-6),2)
for x0,x1 in((wx0-62,wx0+26),(wx1-26,wx1+62)):
    rows=[]
    for j in range(14): z=wz1+30-j/13*(wz1+30-wz0+34); pin=1-.32*math.exp(-((j-9)/2.2)**2); rows.append([Vector(((x0+x1)/2+(t/40-.5)*(x1-x0)*pin,Wb-26+math.sin(t*.95)*6*pin,z)) for t in range(41)])
    strip(rows,vorh,True)
tube([(wx0-85,Wb-26,wz1+32),(wx1+85,Wb-26,wz1+32)],3,holzd,seg=10)
def topf(x,y,z,r,art): 
    global X; X=T(x,y,z,s=r); lathe(curve([(0,0),(.62,0),(.68,.1),(.9,1.25)],3)+[(1,1.25),(1.0,1.5),(.86,1.5),(.84,1.3),(0,1.3)],terr,None,24)
    if art==0:
        for i in range(46): a=R()*6.28; e=R()*1.2; sph(.3,[gruen,gruend][i%2],T(math.cos(a)*e*.95,math.sin(a)*e*.95,1.7+R()*1.5*(1.3-e*.6),rx=R(),rz=R()*6,s=(1.2,.7,.35)),8,5)
    else:
        for i in range(11): a=i*.6; l=1.6+R()*1.4; tube(curve([(0,0,1.3),(math.cos(a)*.4,math.sin(a)*.4,1.3+l*.7),(math.cos(a)*(.8+R()*.6),math.sin(a)*(.8+R()*.6),1.3+l*(.8+R()*.3))],4),[.05,.1,.15,.19,.2,.18,.14,.07,.02],[gruen,gruend][i%2],seg=5)
    X=Matrix()
for i,(x,r) in enumerate(((-290,17),(-232,13),(-60,14),(20,18))): topf(x,Wb-22,wz0-3,r,i%2)
# Küchenzeile
top=-34; box(1010,92,8,platte,T(-40,Wb-48,top-4),2,2); box(990,74,14,fuge,T(-40,Wb-44,F+7),0)
for i in range(12):
    x=-40-990/2+41+i*82.5; box(79,78,top-F-22,front,T(x,Wb-44,(top+F)/2+3),2,2); box(60,5,top-F-52,M('front2','#729c8d','#7ea899',.02,.4),T(x,Wb-85,(top+F)/2-6),2,2); sph(3.4,holz,T(x+(26 if i%2 else -26),Wb-90,top-34),14,9)
for i in range(18):
    for j in range(2): box(26.5,3,26.5,kach,T(108+i*28,Wb-7,top+16+j*28),.8,1)
def regal(x,y,z,w,rot_=0,n=9,was=0):
    global X; X=T(x,y,z,rz=rot_); box(w,34,5,holz,T(0,0,0),1.2,2)
    for s in(-1,1): box(4,28,18,holzd,T(s*w*.4,2,-11),1,1)
    k=-w/2+14
    while k<w/2-12:
        c=int(R()*5) if was==0 else was
        if c==0: r=9; lathe(curve([(0,0),(r,0),(r,18),(r*.8,22)],3),[honig,marm,teig,gruend,creme][int(R()*5)],T(k+r,0,2.5),20); lathe([(r*.85,22),(r*.9,23),(r*.9,28),(0,28)],holzd,T(k+r,0,2.5),20); k+=r*2+5
        elif c==1: 
            for b in range(int(3+R()*4)): t=5+R()*5; hh=28+R()*16; box(t,24,hh,buch[int(R()*6)],T(k+t/2,0,2.5+hh/2),.6,1); k+=t+.4
            k+=5
        elif c==2: r=10; 
        if c==2: 
            for b in range(4): lathe(curve([(0,b*3),(r*.5,b*3),(r*1.05,b*3+7),(r*1.0,b*3+7),(0,b*3+2)],3),[weiss,teal,creme,rosa][b],T(k+r,0,2.5),22)
            k+=r*2+6
        elif c==3: r=8; X2=X; topf(X2.translation.x+math.cos(rot_)*(k+r),X2.translation.y+math.sin(rot_)*(k+r),z+2.5,8,int(R()*2)); X=X2; k+=r*2+6
        elif c==4: r=9; lathe(curve([(0,0),(r*.8,0),(r,3),(r,14),(r*.9,15),(r*.85,13)],3),[rot,blau,gelb,teal][int(R()*4)],T(k+r,0,2.5),22); torus(5,1.3,rot if 0 else creme,T(k+r*2.1,0,10,rx=math.pi/2),16,6); k+=r*2+12
    X=Matrix()
for z in(70,130,190): regal(260,Wb-24,z,300)
for z in(-60,0,60,120): regal(Wx-24,-60,z,380,-math.pi/2)
regal(-Wx+24,150,90,220,math.pi/2); regal(-Wx+24,150,150,220,math.pi/2)
for z in(-90,-30,30,90): regal(-300,Wf+24,z,260,math.pi,was=1 if z<40 else 0)
# Kühlschrank, Wasserkessel, Lampen, Bilder, Uhr
kuehl=M('kuehl','#e58d73','#ec9c83',.02,.25); box(120,96,300,kuehl,T(485,Wb-56,F+150),16,5); box(112,4,3,fuge,T(485,Wb-105,F+205),0); 
for z in(228,150): tube([(440,Wb-106,F+z),(440,Wb-112,F+z+4),(440,Wb-112,F+z+34),(440,Wb-106,F+z+38)],2.4,metall,seg=8)
X=T(180,Wb-52,top,s=1.0); lathe(curve([(0,0),(22,0),(25,4),(22,20),(12,30),(0,32)],4),rot,None,30); sph(3.5,holzd,T(0,0,35),12,8); tube(curve([(20,0,10),(32,0,18),(36,0,27)],4),[4,3.8,3.5,3.2,3,2.8,2.6,2.4,2.2],rot,seg=8); tube(curve([(-15,0,26),(-14,0,44),(14,0,44),(15,0,26)],5),2,holzd,seg=8); X=Matrix()
box(70,34,34,holz,T(-430,Wb-50,top+17),8,4); box(60,3,22,holzd,T(-430,Wb-68,top+17),4,2)
X=T(-160,Wb-34,top); tube(curve([(0,0,0),(0,0,30),(0,-10,42),(0,-24,38),(0,-26,28)],5),2.6,metall,seg=10); box(70,40,3,metall,T(0,-14,1),1,1); X=Matrix()
for x in(-120,0,120): tube([(x,10,Wt),(x,10,232)],.8,tinte,seg=6); lathe(curve([(4,34),(9,32),(26,14),(34,0),(32,0),(24,12),(6,29)],4),[rot,creme,teal][(x+120)//120],T(x,10,200),32); sph(9,licht,T(x,10,204),16,10)
def bild(x,y,z,w,h,r,c1,c2): 
    global X; X=T(x,y,z,rz=r); box(w,4,h,holzd,None,1.5,2); box(w-10,2,h-10,papier,T(0,-2.4,0),.3,1); sph(min(w,h)*.24,c1,T(-w*.08,-3.2,h*.05,s=(1,.06,1)),18,10); sph(min(w,h)*.15,c2,T(w*.16,-3.6,-h*.1,s=(1.3,.06,1)),16,8); X=Matrix()
bild(-Wx+8,-120,70,110,140,math.pi/2,orange,gruen); bild(-Wx+8,-260,100,90,90,math.pi/2,beere,gruend); bild(120,Wf+8,80,190,130,math.pi,teal,gelb); bild(330,Wf+8,110,110,140,math.pi,rosa,honig); bild(Wx-8,240,90,120,150,-math.pi/2,blaub,gruen)
X=T(-450,Wb-8,130,rx=math.pi/2); lathe(curve([(0,0),(34,0),(36,3),(34,7),(30,6)],3),rot,None,36); lathe([(30,4),(0,4)],papier); box(2.4,20,1,tinte,T(0,8,5),.3,1); box(2.4,14,1,tinte,T(6,3,5,rz=-1.2),.3,1); X=Matrix()
# Sofa-Bank vorne, Stühle
box(330,90,60,M('sofa','#c8694a','#d57d5d',.03,.95),T(260,Wf+60,F+45),14,5); box(330,34,80,M('sofa','#c8694a'),T(260,Wf+34,F+95),14,5)
for i in range(3): box(70,26,64,[gelb,creme,teal][i],T(160+i*95,Wf+72,F+105,rx=-.25,rz=(i-1)*.12),10,4)
def stuhl(x,y,r):
    global X; X=T(x,y,F,rz=r); o=[]
    o.append(box(104,92,8,holz,T(0,0,112),3,3)); o.append(box(94,82,9,[rot,teal,gelb][int(R()*3)],T(0,0,119),4,3))
    for sx in(-1,1):
        o.append(tube([(sx*46,40,0),(sx*46,42,112),(sx*44,52,250)],[4,5,4],holz,seg=10)); o.append(tube([(sx*46,-40,0),(sx*44,-38,110)],4.5,holz,seg=10))
    o.append(tube(curve([(-50,52,246),(-26,58,258),(26,58,258),(50,52,246)],5),7.5,holz,seg=12)); 
    for k in range(5): o.append(tube([((k-2)*18,46,150),((k-2)*18.5,56,252)],3,holz,seg=8))
    o.append(tube(curve([(-46,46,150),(0,50,150),(46,46,150)],4),4,holz,seg=8)); X=Matrix(); return o
back=[]
for x in(-95,90): back+=stuhl(x,TZ+56,0)
for x in(-80,105): stuhl(x,-TZ-56,math.pi)
stuhl(TX+62,6,-math.pi/2); stuhl(-TX-62,-10,math.pi/2)
box(2*TX-10,2*TZ-10,8,holz,T(0,0,-6),2,2)
for x in(-1,1):
    for y in(-1,1): box(16,16,170,holz,T(x*(TX-26),y*(TZ-26),-95),3,2)
# Überhang der Tischdecke, leicht gewellt
hang=M('hang','#5a9c93','#d9d3bd',.12,.95,(1,1,.02),lo=.48,hi=.52,detail=0); ring=[]
per_=[(-TX,-TZ),(TX,-TZ),(TX,TZ),(-TX,TZ)]
for k in range(4):
    a=Vector(per_[k]); b=Vector(per_[(k+1)%4]); n=int((b-a).length/3); 
    for i in range(n): t=i/n; c=a.lerp(b,t); d=(b-a).normalized(); ring.append((c,Vector((d.y,-d.x)),k*50+i))
ring.append((ring[0][0],ring[0][1],ring[0][2]))
strip([[Vector((*c,0)),Vector((*(c+n*.9),-1)),Vector((*(c+n*(1.6+math.sin(i*.55)*.7)),-12)),Vector((*(c+n*(2+math.sin(i*.55)*1.9)),-27))] for c,n,i in ring],hang,True)
# --- Garten hinter dem Fenster ---
cur='aussen'; bm=bmesh.new(); ut=bm.loops.layers.uv.new('tile'); f=bm.faces.new([bm.verts.new(v) for v in((wx0-160,Wb+90,wz0-90),(wx1+160,Wb+90,wz0-90),(wx1+160,Wb+90,wz1+90),(wx0-160,Wb+90,wz1+90))])
for l,uv in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[ut].uv=uv
bm2(bm,M('garden','#fff',img='/home/claude/kart/bl/g_kueche.png'),False)
# --- Licht ---
S=Vector((-190,205,205)).normalized(); l=bpy.data.lights.new('s','SUN'); l.energy=7.2; l.color=(1,.79,.53); l.angle=.034; so=bpy.data.objects.new('s',l); so.rotation_euler=S.to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(so)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.74,.82,1,1); bg.inputs[1].default_value=.40
for o in G['raum']:
    c=o.data; z=max(v.co.z for v in c.vertices); y=max(v.co.y for v in c.vertices); 
    if z>20 and y>TZ+30 or z>200 or max(abs(v.co.x) for v in c.vertices)>500: o.visible_shadow=False
for o in back+[dec]+balk: o.visible_shadow=False
dec.visible_diffuse=False; [setattr(o,'visible_diffuse',False) for o in balk]
for o in G['aussen']+G['glas']: o.visible_shadow=False; o.visible_diffuse=False
# Fensterkreuz und Zweig als weiche Schatten auf dem Tisch
cur='gobo'; u=S.cross(Vector((0,0,1))).normalized(); v=S.cross(u); C=S*330; mt=M('gobo','#ffffff')
def bar(a,b,r): tube([C+u*a[0]+v*a[1],C+u*b[0]+v*b[1]],r,mt,seg=8)
for x in(-150,-20,115): bar((x,-400),(x,400),5.5)
for y in(-60,75): bar((-400,y),(400,y),5)
for i in range(120): 
    a=R()*6.28; d=R()**.7; c=Vector((-232+math.cos(a)*d*75,-10+math.sin(a)*d*110)); sph(8,mt,Matrix.Translation(C+u*c.x+v*c.y)@T(rx=R()*3,ry=R()*3,s=(1.4,.7,.1)),8,5)
for o in G['gobo']: o.visible_camera=False; o.visible_diffuse=False
THEMA=dict(sonne=[-190,205,205],licht=[1,.79,.53])
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4; sc.cycles.caustics_reflective=False
print('Objekte',{k:(len(v),sum(len(o.data.polygons) for o in v)) for k,v in G.items()})
