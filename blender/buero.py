# ===== Großraumbüro: Konferenztisch, Aktenberg, Teeküche, Serverraum =====
import sys,time,os; ID=sys.argv[1]; MODUS=sys.argv[2] if len(sys.argv)>2 else 'voll'; t0=time.time(); log=lambda *a:print(round(time.time()-t0),*a,flush=True)
BL='/home/claude/kart/bl/'; exec(open(BL+'basis.py').read()); exec(open(BL+'dinge.py').read())
import numpy as np
for k in('rand','led'): G[k]=[]
P=D['pts']; q=lambda i:P[int(i)%N]; SRV=ID=='server'; AKT=ID=='akten'; KON=ID=='konferenz'; TEE=ID=='teekueche'; START=D['START']
def at(i,s,dy=0): p=q(i); return Vector((p[0]+math.cos(p[3])*s, -(p[2]-math.sin(p[3])*s), p[1]+s*p[4]+dy))
gap=lambda i:q(i)[8]; bri=lambda i:q(i)[9]; bas=lambda i:q(i)[10] if q(i)[10]>-99 else -999; stra=lambda i:q(i)[11]; roh=lambda i:q(i)[12]
# --- Farben ---
wei=M('wei','#f1f3f4','#fafbfb',.05,.35); hgr=M('hgr','#cfd5d9','#dbe0e3',.06,.45); mgr=M('mgr','#8d979f','#9ba5ac',.06,.5); anth=M('anth','#2b3037','#363c44',.08,.45); alu=M('alu','#b4bcc2','#c8cfd4',.1,.22); schw=M('schw','#15181d','#1d2127',.1,.3); eiche=M('eiche','#c79b66','#dfb988',.35,.5,(1,.10,1)); petr=M('petr','#2a7f7a','#338f89',.08,.5); kor=M('kor','#e8674a','#f07a5c',.08,.45); senf=M('senf','#eab13a','#f4c257',.08,.45); hbl=M('hbl','#7fb6d6','#93c4e0',.08,.45); blg=M('blg','#3f7a45','#69a85c',.7,.5); blh=M('blh','#5f9a4f','#8cc172',.7,.5); sbl=M('sbl','#22334a','#2b4060',.1,.18); scheib=M('scheib','#9fc7d6','#b9dae4',.02,.06)
BF=[M('bf%d'%i,a,b,.25,.5) for i,(a,b) in enumerate((('#28608f','#3474a8'),('#c23a30','#da4b3f'),('#358a60','#45a274'),('#dd9824','#f0ad38'),('#6f56a8','#8369bd'),('#e8e4d8','#f7f4ea'),('#22282f','#333a43'),('#2a8c88','#38a29c')))]
PAL=['weiss','cy','vi','gr','ro','am','cyf','vif','sbl','sor','sgr','pi']; LED={}
def ledm(i,st=None):
    k='led%d'%i
    if k in bpy.data.materials: return bpy.data.materials[k]
    c=[(1,1,1),(.12,.75,1),(.42,.18,1),(.2,1,.4),(1,.12,.14),(1,.6,.1),(.12,.75,1),(.42,.18,1),(.2,.5,1),(1,.5,.2),(.4,1,.6),(1,.25,.7)][i]; e=[3,26,30,8,8,8,14,16,3,3,3,14][i] if st is None else st
    m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); a=nt.nodes.new('ShaderNodeEmission'); a.inputs[0].default_value=(*c,1); a.inputs[1].default_value=e; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0],o.inputs[0]); return m
def led(quads,i,v0=0):       # quads: Liste aus 4 Ecken + (v an Kante 1, v an Kante 2); i = Farbe
    global cur
    bm=bmesh.new(); u=bm.loops.layers.uv.new('tile')
    for p,va,vb in quads:
        f=bm.faces.new([bm.verts.new(X@Vector(c)) for c in p])
        for l,v in zip(f.loops,(va,va,vb,vb)): l[u].uv=(i+.5,v)
    me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free(); me.materials.append(ledm(i)); o=bpy.data.objects.new('led',me); sc.collection.objects.link(o); G['led'].append(o); return o
def fl(x,y,z,w,h,i,mtx=None,v=0,ax='y'):   # kleine leuchtende Fläche, Blick nach -y (ax=y) oder +z
    m=mtx or Matrix(); p=[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)] if ax=='y' else [(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)]; return ([m@Vector(c) for c in p],v,v)
# ===== Gegenstände =====
def donut(r,m,mtx): 
    torus(r*.62,r*.36,teig,mtx@T(0,0,r*.34),26,12); torus(r*.62,r*.345,m,mtx@T(0,0,r*.43,s=(1.03,1.03,.98)),26,12)
    for i in range(18): a=R()*6.28; d=r*(.62+(R()-.5)*.42); box(r*.16,r*.05,r*.05,bunt[i%6],mtx@T(math.cos(a)*d,math.sin(a)*d,r*(.77-abs(d/r-.62)*.45),rz=R()*3),.02,1)
def donuts(r):
    box(r*1.9,r*1.45,r*.10,wei,T(0,0,r*.06),.15,1); [box(r*1.9,.35,r*.36,kor,T(0,s*r*.72,r*.2),.1,1) for s in(-1,1)]; [box(.35,r*1.45,r*.36,kor,T(s*r*.95,0,r*.2),.1,1) for s in(-1,1)]; box(r*1.9,.3,r*1.35,kor,T(0,r*.92,r*.80,rx=-.35),.1,1); text('DONUTS',r*.32,wei,T(0,r*.72,r*.95,rx=math.pi/2-.35),.05)
    for i in range(6): donut(r*.42,(rosa,kaffee,creme,himb if 'himb' in globals() else rot,mint,honig)[i],T((i%3-1)*r*.6,(i//3-.5)*r*.66,r*.1,rz=R()*6))
def bottle(r):
    b=r*.62; lathe(curve([(0,.2),(b*.92,.2),(b,1.2),(b,r*2.0),(b*.8,r*2.45),(b*.36,r*2.9),(b*.34,r*3.35)],5),petr,None,30); lathe(curve([(b*.4,r*3.3),(b*.42,r*3.75),(b*.3,r*3.85),(0,r*3.87)],3),alu,None,24); lathe([(b*1.01,r*.7),(b*1.025,r*.75),(b*1.025,r*1.6),(b*1.01,r*1.65)],wei,None,30); [text(c,b*.75,petr,T(math.cos(a)*b*1.035,math.sin(a)*b*1.035,r*1.17,rx=math.pi/2,rz=a+math.pi/2),.03) for k in range(2) for j,c in enumerate('H2O') for a in(k*math.pi+(j-1)*.55,)]
def blatt(l,b,m,mtx,neig=.7,n=6):   # gebogenes Blatt aus Streifen
    bm=bmesh.new(); pv=None
    for i in range(n+1):
        t=i/n; w=b*math.sin(math.pi*min(1,t*.92+.06))**.8; x=l*t; z=l*(.55*t-neig*t*t); c=[bm.verts.new((x,s*w,z+(abs(s)*w*.35))) for s in(-1,0,1)]
        if pv: [bm.faces.new((pv[k],pv[k+1],c[k+1],c[k])) for k in(0,1)]
        pv=c
    o=bm2(bm,m,True,mtx); return o
def plant(r):
    lathe(curve([(0,.1),(r*.56,.1),(r*.64,.5),(r*.74,r*.95),(r*.70,r*1.02),(r*.64,r*.95),(r*.62,r*.8)],4),wei,None,36); lathe([(r*.63,r*.84),(0,r*.86)],kaffee,None,20); lathe([(r*.70,r*.5),(r*.725,r*.55),(r*.735,r*.72),(r*.73,r*.76)],kor,None,36)
    for i in range(26): a=i*2.4; l=r*(1.0+.55*R()); h=r*(.9+.5*(i/26)); tube([(0,0,r*.84),(math.cos(a)*r*.12,math.sin(a)*r*.12,h)],.14,blg,seg=5); blatt(l,l*.24,(blg,blh)[i%2],T(math.cos(a)*r*.10,math.sin(a)*r*.10,h,rz=a),.35+.55*(1-i/26))
def namecard(r):
    for s in(-1,1): box(r*2.0,.22,r*.95,papier,T(0,s*r*.30,r*.42,rx=s*.62),.05,1)
    text(['KORKI','OLIVIA','WILLI','FIPS','RADI'][int(R()*5)],r*.52,petr,T(0,-r*.335,r*.44,rx=math.pi/2-.62),.04); box(r*1.6,.10,r*.05,kor,T(0,-r*.55,r*.16,rx=-.62),0)
def phone(r):
    box(r*1.5,r*1.25,r*.26,anth,T(0,0,r*.24,rx=.12),.5,3); box(r*.42,r*1.3,r*.22,schw,T(-r*.5,0,r*.52,rx=.12),.5,4); [box(r*.46,r*.34,r*.26,schw,T(-r*.5,s*r*.52,r*.46,rx=.12),.4,3) for s in(-1,1)]; box(r*.72,r*.34,.3,sbl,T(r*.26,r*.36,r*.44,rx=.12),.1,1); led([fl(r*.26,r*.36,r*.475,r*.62,r*.24,8,T(rx=.12),.3,'z')],8)
    for i in range(3):
        for j in range(4): box(r*.17,r*.13,.5,wei,T(r*(.05+i*.22),r*(.08-j*.17),r*.40,rx=.12),.12,1)
    tube([(math.cos(a)*.7-r*.5,-r*.62-a*.28,.8+math.sin(a)*.6) for a in[k*.55 for k in range(56)]],.2,schw,seg=5)
def binder(w,d,h,m,mtx,txt=None):     # liegender Ordner: Rücken nach -y
    box(w,d,.35,m,mtx@T(0,0,.18),.08,1); box(w,d,.35,m,mtx@T(0,0,h-.18),.08,1); box(w,.4,h,m,mtx@T(0,-d/2+.2,h/2),.1,1); box(w*.95,d*.9,h-.9,seite,mtx@T(0,d*.03,h/2),.05,1); box(w*.5,.12,h*.52,papier,mtx@T(0,-d/2-.05,h/2),0); lathe([(h*.10,0),(h*.18,0),(h*.18,.12),(h*.10,.12)],alu,mtx@T(w*.38,-d/2+.02,h/2,rx=math.pi/2),16)
    if txt: text(txt,h*.34,tinte,mtx@T(0,-d/2-.12,h/2,rx=math.pi/2),.02)
def folder(r):    # stehende Ordner
    for i in range(5):
        m=BF[(i*3+int(R()*3))%8]; w=r*.36; x=(i-2)*r*.385; kip=.0 if i<4 else -.22; X0=T(x+(r*.12 if i==4 else 0),0,0,ry=kip); box(w,r*1.35,r*1.75,m,X0@T(0,0,r*.88),.12,1); box(w*.72,.1,r*.62,papier,X0@T(0,-r*.68,r*1.18),0); lathe([(w*.13,0),(w*.26,0),(w*.26,.1),(w*.13,.1)],alu,X0@T(0,-r*.675,r*.42,rx=math.pi/2),14); text(['2023','2024','2025','2026','XX'][i],w*.32,tinte,X0@T(0,-r*.69,r*1.2,rx=math.pi/2,rz=0),.02)
def papers(r):
    z=0
    for i in range(3): h=r*(.30+R()*.14); box(r*1.5,r*1.05,h,seite,T((R()-.5)*r*.1,(R()-.5)*r*.1,z+h/2,rz=(R()-.5)*.25),.05,1); box(r*1.52,r*1.07,.18,(BF[1],BF[7],papier)[i],T(0,0,z+h+.05,rz=(R()-.5)*.25),.03,1); z+=h+.2
    box(r*1.42,r*1.0,.06,papier,T(0,0,z+.05,rz=.12),0); [box(r*.9,r*.035,.03,mgr,T(-r*.12,r*(.34-k*.1),z+.1,rz=.12),0) for k in range(7)]
    lathe(curve([(0,0),(r*.16,0),(r*.17,r*.08),(r*.06,r*.2),(r*.10,r*.3),(0,r*.36)],3),kor,T(r*.45,-r*.2,z+.1),18)
def stapler(r):
    c=T(rz=.5); box(r*2.0,r*.44,r*.16,schw,c@T(0,0,r*.1),.3,3); box(r*1.75,r*.36,r*.2,alu,c@T(-r*.03,0,r*.36,ry=-.10),.15,2); box(r*1.9,r*.44,r*.26,kor,c@T(-r*.02,0,r*.58,ry=-.16),.45,4); lathe([(0,0),(r*.2,0),(r*.2,r*.46),(0,r*.46)],anth,c@T(-r*.82,-r*.23,r*.38,rx=-math.pi/2),18)
def punch(r):
    box(r*1.5,r*.75,r*.18,schw,T(0,0,r*.1),.3,3); box(r*1.3,r*.5,r*.42,anth,T(0,r*.05,r*.4),.35,3); box(r*1.36,r*.85,r*.14,BF[7],T(0,-r*.06,r*.86,rx=.26),.4,4); [lathe([(0,0),(r*.08,0),(r*.08,r*.4),(0,r*.4)],alu,T(s*r*.42,-r*.1,r*.45),14) for s in(-1,1)]; [lathe([(0,0),(r*.055,0),(r*.055,.06),(0,.06)],(papier,mint,gelb)[i%3],T((R()-.5)*r*2,-r*(.7+R()*.5),.05),8) for i in range(14)]
def karton(r,txt='AKTEN'):
    w=r*1.45; box(w,w*.8,r*1.15,fluten,T(0,0,r*.58),.1,1); box(w*1.05,w*.85,r*.26,kork,T(0,0,r*1.2),.1,1); box(w*.34,.1,r*.18,schw,T(0,-w*.405,r*.72),.03,1); box(w*.5,.08,r*.26,papier,T(0,-w*.405,r*.42),0); text(txt,r*.17,tinte,T(0,-w*.41,r*.42,rx=math.pi/2),.02)
def coffee(r):     # Vollautomat
    w=r*1.25; box(w,r*1.3,r*.22,schw,T(0,0,r*.11),.3,2); box(w,r*.62,r*2.0,kor,T(0,r*.34,r*1.1),.5,4); box(w,r*1.28,r*.62,kor,T(0,0,r*1.85),.5,4); box(w*.96,r*1.2,r*.10,schw,T(0,0,r*2.2),.2,2); box(w*.8,.25,r*.30,sbl,T(0,-r*.65,r*1.88),.08,1); led([fl(-w*.18,-r*.67,r*1.9,w*.3,r*.16,8,None,.2),fl(w*.12,-r*.67,r*1.9,w*.08,r*.08,10,None,.5),fl(w*.25,-r*.67,r*1.9,w*.08,r*.08,9,None,.7)],8)
    box(r*.36,r*.3,r*.3,alu,T(0,-r*.28,r*1.46),.12,2); [lathe([(0,0),(r*.05,0),(r*.05,r*.16),(0,r*.16)],schw,T(s*r*.08,-r*.30,r*1.2),10) for s in(-1,1)]; box(w*.86,r*.6,r*.05,alu,T(0,-r*.3,r*.25),.05,1); [box(w*.8,r*.025,r*.02,schw,T(0,-r*(.08+k*.07),r*.285),0) for k in range(7)]
    lathe(curve([(0,0),(r*.17,0),(r*.22,r*.1),(r*.23,r*.32),(r*.20,r*.32),(r*.19,r*.22)],3)+[(0,r*.24)],wei,T(0,-r*.32,r*.29),22); lathe([(r*.19,r*.23),(0,r*.235)],crema,T(0,-r*.32,r*.29),20); lathe(curve([(r*.44,0),(r*.46,r*.35),(r*.4,r*.42),(0,r*.43)],3),scheib,T(0,r*.3,r*2.25),26); [sph(r*.06,kaffee,T((R()-.5)*r*.6,r*.3+(R()-.5)*r*.6,r*2.3),6,4) for _ in range(20)]
def sponge(r): box(r*1.5,r*.9,r*.42,gelb,T(0,0,r*.22,rz=.2),.35,3); box(r*1.52,r*.92,r*.13,gruen,T(0,0,r*.48,rz=.2),.2,2); [sph(r*(.06+R()*.14),wei,T((R()-.5)*r*2,(R()-.5)*r*1.6,r*.1),12,8) for _ in range(12)]
def rack(r):     # kleiner Serverschrank
    w=r*1.15; h=r*2.1; box(w,w,h,anth,T(0,0,h/2),.25,2); [box(w*.12,w*.12,r*.14,schw,T(a*w*.4,b*w*.4,.4),.05,1) for a in(-1,1) for b in(-1,1)]; n=9
    for s in range(4):
        X1=T(rz=s*math.pi/2); box(w*.9,.2,h*.94,schw,X1@T(0,-w*.5,h*.5),.04,1); L={3:[],4:[],5:[],6:[]}
        for k in range(n):
            z=h*(.08+k*.098); box(w*.82,.35,h*.082,(mgr,anth,mgr)[k%3],X1@T(0,-w*.505,z),.06,1); [box(w*.05,.1,h*.05,schw,X1@T(w*(-.02+j*.07),-w*.505-.18,z),0) for j in range(6)]
            for j in range(4): c=(3,3,5,6,4)[int(R()*5)] if R()<.96 else 4; L[c].append(fl(-w*.34+j*w*.055,-w*.505-.24,z,w*.034,w*.034,c,X1,R()))
        [led(v,c) for c,v in L.items() if v]
    led([fl(0,-w*.5-.2,h*.975,w*.7,h*.012,6,T(rz=s*math.pi/2),R()) for s in range(4)],6)
def router(r):
    box(r*1.7,r*1.15,r*.32,wei,T(0,0,r*.24),.5,4); [tube([(x*r,r*.5,r*.3),(x*r*1.12,r*.62,r*1.75)],[r*.055,r*.045],anth,seg=10) for x in(-.62,0,.62)]; [torus(r*.075,r*.02,kor,T(x*r*1.0,r*.53,r*.44),12,6) for x in(-.62,0,.62)]; led([fl((i-2.5)*r*.2,-r*.582,r*.26,r*.09,r*.05,3,None,R()) for i in range(6)],3); led([fl(0,-r*.585,r*.12,r*1.4,r*.03,6,None,.3)],6)
def cable(r):
    for i,m in enumerate((hbl,kor,anth)): z=r*.16+i*r*.27; tube([(math.cos(a)*r*(.72+.03*math.sin(a*7)),math.sin(a)*r*(.72+.03*math.cos(a*5)),z+math.sin(a*3)*.12) for a in[k*.2094 for k in range(30)]],r*.14,m,None,10,True)
    [box(r*.12,r*.5,r*.9,schw,T(math.cos(a)*r*.72,math.sin(a)*r*.72,r*.45,rz=a+math.pi/2),.1,1) for a in(.4,2.5,4.6)]; tube(curve([(r*.72,0,r*.8),(r*1.0,r*.3,r*.5),(r*1.25,r*.2,r*.12)],6),r*.09,anth,seg=8); box(r*.3,r*.2,r*.16,alu,T(r*1.35,r*.2,r*.12,rz=-.2),.05,1)
def disk(r):      # Festplatte, offen
    box(r*1.35,r*1.75,r*.34,alu,T(0,0,r*.2),.3,2); box(r*1.2,r*1.55,.2,anth,T(0,0,r*.37),.1,1); lathe([(0,0),(r*.56,0),(r*.56,.25),(0,.25)],M('platte','#c9d6de','#e6eef2',.05,.05),T(0,r*.18,r*.40),44); lathe([(0,0),(r*.15,0),(r*.15,.6),(0,.6)],alu,T(0,r*.18,r*.4),20); box(r*.09,r*.85,.2,alu,T(r*.24,-r*.22,r*.45,rz=.42),.05,1); lathe([(0,0),(r*.17,0),(r*.17,.6),(0,.6)],anth,T(r*.40,-r*.58,r*.4),20); led([fl(-r*.45,-r*.70,r*.40,r*.12,r*.12,3,None,.4,'z')],3)
def dose(r):      # Energydrink
    b=r*.62; h=r*2.1; lathe(curve([(0,.2),(b*.8,.2),(b*.98,.9),(b,h*.1)],3)+[(b,h*.88)]+curve([(b*.96,h*.93),(b*.82,h*.985),(b*.8,h),(b*.76,h*.97),(0,h*.97)],3),lila if 'lila' in globals() else BF[4],None,32); lathe([(b*1.004,h*.32),(b*1.012,h*.33),(b*1.012,h*.72),(b*1.004,h*.73)],schw,None,32); [text(c,b*.62,gelb,T(math.cos(a)*b*1.02,math.sin(a)*b*1.02,h*.52,rx=math.pi/2,rz=a+math.pi/2),.03) for k in range(2) for j,c in enumerate('TURBO') for a in(k*math.pi+(j-2)*.42,)]; torus(b*.2,b*.05,alu,T(0,-b*.2,h*.985),14,6)
def battery(r):
    for i in range(4): c=T((i%2-.5)*r*.8,(i//2-.5)*r*.8,0); b=r*.36; h=r*1.9; lathe([(0,0),(b,0),(b,h*.7)],schw,c,24); lathe([(b,h*.7),(b,h*.96),(b*.9,h),(0,h)],M('kupfer','#c9793f','#e09a5a',.1,.2),c,24); lathe([(0,h),(b*.35,h),(b*.35,h+r*.12),(0,h+r*.12)],alu,c,14); text('+',b*1.2,wei,c@T(0,-b*1.01,h*.82,rx=math.pi/2),.03); text('AA',b*.8,wei,c@T(0,-b*1.01,h*.35,rx=math.pi/2),.03)
himb=M('himb','#d9304a','#ea4a60',.4,.25)
MK.update(donuts=donuts,bottle=bottle,plant=plant,namecard=namecard,phone=phone,folder=folder,papers=papers,stapler=stapler,punch=punch,box=karton,coffee=coffee,sponge=sponge,rack=rack,router=router,cable=cable,disk=disk,battery=battery)
if SRV: MK['can']=dose
cur='atlas'
for i,p in enumerate(D['PROPS']):
    k=min(range(0,N,6),key=lambda j:(P[j][0]-p[1])**2+(P[j][2]-p[2])**2); a=math.atan2(-(P[k][2]-p[2]),P[k][0]-p[1])+math.pi/2; X=T(p[1],-p[2],p[6],rz=a+(R()-.5)*.7); MK[p[0]](p[3])
X=Matrix(); log('Gegenstände',len(D['PROPS']))
# ===== Beläge: Abschnitte der Fahrbahn =====
def ix(x,z,von=0): return min(range(N),key=lambda j:(P[(START+j)%N][0]-x*3)**2+(P[(START+j)%N][2]-z*3)**2+(0 if j>=von else 1e6))
if AKT:
    m=[(ix(-34,30)+16,'lineal',60)]; 
    for x,z,n,l in((8,36,'unterlage',36),(90,43,'ordner',56),(84,9,'tastatur',23),(2,14,'stifte',62),(-6,-14,'zettel',26),(50,-15,'stahl',60),(92,-44,'ordner',56),(24,-51,'buchseiten',26),(-10,-49,'zettel',26),(-52,-30,'lineal',60)): m.append((ix(x,z,m[-1][0]),n,l))
    BEL=[]; a=-6
    BEL.append((-(N-m[-1][0])+0,14,'zeitung',36)); a=14
    for e,n,l in m: BEL.append((a,e,n,l)); a=e
else: BEL=[(0,N,{'konferenz':'filz','teekueche':'tuch','server':'platine'}[ID],20 if not SRV else 40)]
BEL=[(START+a,START+e,n,l) for a,e,n,l in BEL]; print([(a-START,e-START,n) for a,e,n,l in BEL])
def belag(i):
    for a,e,n,l in BEL:
        for o in(-N,0,N):
            if a<=i+o<e: return n,(i+o-a),l,e-a
    return BEL[0][2],0,BEL[0][3],1
ROWS=10; RG=11; DV={}   # Zeile 11 im Lichtbild gehört den überfahrbaren Dingen
cur='strasse'; BM={}
def bmn(n):
    if n not in BM: bm=bmesh.new(); BM[n]=(bm,bm.loops.layers.uv.new('tile'),bm.loops.layers.uv.new('licht'))
    return BM[n]
for r in range(ROWS):
    a0=N*r//ROWS; a1=N*(r+1)//ROWS
    for i in range(a0+1,a1+1):
        if gap(i) and gap(i-1) or stra(i) and stra(i-1): continue
        n,o,l,ln=belag(i-1); per=ln/max(1,round(ln/l)); bm,ut,ul=bmn(n)
        for k in range(4):
            s=[1-k*.5,1-(k+1)*.5]; f=bm.faces.new([bm.verts.new(at(j,H*t,.05)) for j,t in((i-1,s[0]),(i-1,s[1]),(i,s[1]),(i,s[0]))])
            for lo,(t,j) in zip(f.loops,((s[0],0),(s[1],0),(s[1],1),(s[0],1))): lo[ut].uv=((1-t)/2,(o+j)/per); lo[ul].uv=(.004+.992*(i-1+j-a0)/(a1-a0),(r+.03+.94*(1-t)/2)/RG)
STR=[]
def strflaeche(n,bm,img): 
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); o=bm2(bm,M('bel_'+n,'#fff',img=BL+img)); 
    if sum(p.normal.z*p.area for p in o.data.polygons)<0: o.data.flip_normals()
    o.name='bel_'+n; STR.append((n,o)); return o
for n,(bm,_,_) in BM.items(): strflaeche(n,bm,'b_%s.png'%n)
# Überfahrbare Dinge folgen der Bahn, sind aber höher
prof=lambda L,h,f:(lambda u:h if u>=1 else h*u*u*(3-2*u))(min(f,L-f)/5)
def zwi(f): a=math.floor(f); t=f-a; p,r=q(a),q(a+1); dh=math.atan2(math.sin(r[3]-p[3]),math.cos(r[3]-p[3])); return [p[k]+(r[k]-p[k])*t if k!=3 else p[3]+dh*t for k in range(6)]
def pk(p,s,dy=0): return Vector((p[0]+math.cos(p[3])*s,-(p[2]-math.sin(p[3])*s),p[1]+s*p[4]+dy))
STW=D['DECKS']+[dict(typ='ramp',**x) for x in D['RAMPS']]+[dict(typ='frei',**x) for x in D['FREI']]; nd=len(STW)
for k,d in enumerate(STW):
    u0=.004+.992*k/nd; u1=.004+.992*(k+.94)/nd; uvl=lambda s,t:(u0+(u1-u0)*t,(ROWS+.05+.9*(1-s)/2)/RG)
    if d['typ'] in('ramp','frei'):
        n={'konferenz':'klemm','akten':'klemm','teekueche':'schneid','server':'glasrampe'}[ID]; L,hh,w=d['len'],d.get('h') if d['typ']=='ramp' else d['hoch'],d['half']
        if d['typ']=='ramp': p=q(d['i']); K=Matrix.Translation(at(d['i'],0,.08))@Matrix.Rotation(p[3]-math.pi/2,4,'Z')@Matrix.Rotation(-math.atan(p[5]),4,'Y')@Matrix.Rotation(math.atan(p[4]),4,'X')
        else: K=Matrix.Translation((d['x'],-d['z'],d['y']+.05))@Matrix.Rotation(d['h']-math.pi/2,4,'Z')
        M2=13; pts=[[K@Vector((L*j/M2,s*w,hh*j/M2+.12)) for s in(1,0,-1)] for j in range(M2+1)]
        if d['typ']=='ramp':      # Höhe folgt der Bahn darunter
            for j,row in enumerate(pts):
                z=zwi(d['i']+L*j/M2)
                for s,v in zip((1,0,-1),row): c=at(d['i'],s*w); v.x=c.x+math.sin(p[3])*L*j/M2; v.y=c.y-math.cos(p[3])*L*j/M2; v.z=z[1]+s*w*z[4]+hh*j/M2+.12
        bm=bmesh.new(); cur='atlas'; seitm={'konferenz':eiche,'akten':kork,'teekueche':holzh,'server':schw}[ID]
        ab=lambda v,j:v-Vector((0,0,hh*j/M2+.2)); strips=[(ab(pts[j][e],j),ab(pts[j+1][e],j+1),pts[j+1][e],pts[j][e]) for e in(0,2) for j in range(M2)]+[(ab(pts[M2][0],M2),ab(pts[M2][2],M2),pts[M2][2],pts[M2][0])]
        for c in strips: bm.faces.new([bm.verts.new(v) for v in c])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm2(bm,seitm,False); 
        if n=='klemm': mv=pts[M2][1]; ri=(pts[M2][1]-pts[M2-2][1]).normalized(); lk=(pts[M2][0]-pts[M2][2]).normalized(); X=Matrix.Translation(mv-ri*1.3)@Matrix((ri,lk,ri.cross(lk))).transposed().to_4x4(); box(2.4,w*.7,.4,alu,T(0,0,.1),.15,2); X=Matrix()
        if SRV: [led([((pts[j][e],pts[j][e]+Vector((0,0,-.3)),pts[j+1][e]+Vector((0,0,-.3)),pts[j+1][e]),j,j+1) for j in range(M2)],7) for e in(0,2)]
    else:
        n={'ordner':'ordnerd'}.get(d['typ'],d['typ']); L,hh,w=d['len'],d['h'],d['half']; M2=int(L*2); PZ=[zwi(d['i']+j/2) for j in range(M2+1)]; pts=[[pk(p,s*w,prof(L,hh,j/2)+.11) for s in(1,0,-1)] for j,p in enumerate(PZ)]
        cur='atlas'; bm=bmesh.new(); unten=[[pk(p,s*w,-.1) for s in(1,-1)] for p in PZ]
        for j in range(M2):
            for e,c in((0,0),(1,2)): bm.faces.new([bm.verts.new(v) for v in(pts[j][c],pts[j+1][c],unten[j+1][e],unten[j][e])])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm2(bm,{'laptop':alu,'handy':schw,'buch':seite,'ordnerd':BF[0],'tablett':alu}[n],False)
        if n=='laptop':     # Bildschirm seitlich, halb zurückgeklappt
            p=zwi(d['i']+L/2); X=Matrix.Translation(pk(p,w+.5,1.3))@Matrix.Rotation(p[3]-math.pi/2,4,'Z')@Matrix.Rotation(-.30,4,'X'); BX=L-5; box(BX,.7,15,alu,T(0,0,7.6),.3,3); box(BX-1,.1,13.6,schw,T(0,-.38,7.8),.1,1)
            Q=[]; Q2=[]; Q3=[]; Q.append(fl(0,-.46,7.8,BX-2,12.6,8,None,.3)); [Q2.append(fl(-BX*.36+k*BX*.105,-.52,3.2+h/2,BX*.07,h,9,None,.5)) for k,h in enumerate((3,5,2.4,6,4.4,7.2))]; Q3+=[fl(BX*.24,-.52,9.8-k*1.5,BX*.28,.7,0,None,.5) for k in range(4)]; led(Q,8); led(Q2,9); led(Q3,0); X=Matrix()
        if n=='buch': pass
    cur='strasse'; bm=bmesh.new(); ut=bm.loops.layers.uv.new('tile'); ul=bm.loops.layers.uv.new('licht'); J=len(pts)-1
    for j in range(J):
        for e in(0,1):
            f=bm.faces.new([bm.verts.new(pts[a][b]) for a,b in((j,e),(j,e+1),(j+1,e+1),(j+1,e))])
            for lo,(a,b) in zip(f.loops,((j,e),(j,e+1),(j+1,e+1),(j+1,e))): lo[ut].uv=(b/2,a/J*.996+.002); lo[ul].uv=uvl(1-b,a/J)
    strflaeche(n if n not in[x for x,_ in STR] else n+'_%d'%k,bm,'b_%s.png'%n)
cur='atlas'; log('Bahn',[n for n,_ in STR])
# ===== Unterbau: Stapel aus Ordnern, Büchern, Kisten =====
def strip(rows,mat,smooth=False,nach=None):
    bm=bmesh.new(); pv=None
    for r in rows:
        c=[bm.verts.new(v) for v in r]
        if pv: [bm.faces.new((a,b,d,e)) for a,b,d,e in zip(pv,pv[1:],c[1:],c)]
        pv=c
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=bm2(bm,mat,smooth)
    if nach is not None and o.data.polygons[len(o.data.polygons)//2].normal.dot(nach)<0: o.data.flip_normals()
    return o
def laufe(cond):
    out=[];cu=[]
    for i in range(N+1):
        if cond(i): cu.append(i)
        elif cu: out.append(cu); cu=[]
    if cu: out.append(cu)
    return [c for c in out if len(c)>1]
aus=lambda i,s:(lambda v:Vector((v.x,v.y,0)))(at(i,s*H)-at(i,0))
frei=lambda i:bas(i)<-99
kante={'konferenz':hgr,'akten':seite,'teekueche':holzh,'server':schw}[ID]
hk=lambda i,s:q(i)[1]+s*H*q(i)[4]
for s in(1,-1):
    for c in laufe(lambda i:hk(i,s)-bas(i)>.12 and not gap(i) and not bri(i) and not frei(i) and not stra(i)): strip([(at(i,s*H,.03),at(i,s*(H+.12),-.9),at(i,s*(H-.7),-1.0),Vector((*at(i,s*(H-.7)).xy,bas(i)))) for i in c],kante,nach=aus(c[len(c)//2],s))
    for c in laufe(lambda i:(bri(i) or frei(i)) and not gap(i) and not stra(i)): c=[c[0]-1]+c+[c[-1]+1]; strip([(at(i,s*H,.03),at(i,s*(H+.12),-.3),at(i,s*(H+.12),-1.3)) for i in c],kante,nach=aus(c[len(c)//2],s))
for c in laufe(lambda i:(bri(i) or frei(i)) and not gap(i) and not stra(i)): c=[c[0]-1]+c+[c[-1]+1]; strip([(at(i,H+.12,-1.3),at(i,-H-.12,-1.3)) for i in c],kante,nach=Vector((0,0,-1)))
for i in range(N):
    for a,b in((i,i+1),(i+1,i)):
        if (gap(b) and not gap(a)) or (bri(b) and not bri(a) and not gap(a) and not frei(a)):
            lo=[Vector((*at(a,s*(H-.1)).xy,bas(a) if not(bri(a) or frei(a)) else at(a,s*H).z-1.3)) for s in(1,-1)]; strip([(at(a,H,-.02),lo[0]),(at(a,0,-.02),(lo[0]+lo[1])/2),(at(a,-H,-.02),lo[1])],kante,nach=at(b,0)-at(a,0))
TXT=['RECHNUNG','2024','2025','2026','ANGEBOTE','REISEN','PERSONAL','IDEEN','PLAN B']; LEDR=[]
def lage(M0,w,l,h,k):       # eine Schicht: w quer zur Fahrt (y), l längs (x)
    if AKT:
        a=R()
        if a<.62: m=BF[int(R()*8)]; box(l,w,.4,m,M0@T(0,0,.2),.06,1); box(l,w,.4,m,M0@T(0,0,h-.2),.06,1); box(l*.95,w-1.6,h-.8,seite,M0@T(0,0,h/2),0); [box(l,.4,h,m,M0@T(0,s*(w/2-.2),h/2),.08,1) for s in(-1,1)]; [box(l*.46,.12,h*.52,papier,M0@T(-l*.12,s*(w/2+.03),h/2),0) for s in(-1,1)]; tx=TXT[int(R()*9)]; [text(tx,h*(.33 if len(tx)<6 else .24),tinte,M0@T(-l*.12,s*(w/2+.10),h/2,rx=math.pi/2,rz=0 if s<0 else math.pi),.01) for s in(-1,1)]; [lathe([(h*.09,0),(h*.17,0),(h*.17,.1),(h*.09,.1)],alu,M0@T(l*.32,s*(w/2+.0),h/2,rx=-s*-math.pi/2 if 0 else (math.pi/2 if s<0 else -math.pi/2)),12) for s in(-1,1)]
        elif a<.82: n=max(1,int(h/1.7)); [ (box(l*.96,w-.6-R(),h/n-.1,(seite,papier)[j%2],M0@T(0,(R()-.5)*.6,(j+.5)*h/n,rz=(R()-.5)*.03),.05,1)) for j in range(n)]
        else: box(l*.98,w-.4,h,fluten,M0@T(0,0,h/2),.12,1); [box(l*.4,.1,h*.4,papier,M0@T(0,s*(w/2-.2),h/2),0) for s in(-1,1)]
    elif KON: n=max(1,int(h/1.8)); [(lambda m,y:(box(l*.98,w-.2-R()*.8,h/n*.92,seite,M0@T(0,y,(j+.5)*h/n),.05,1),box(l,w-R()*.6,.22,m,M0@T(0,y,(j+1)*h/n-.1),.05,1),box(l,w-R()*.6,.22,m,M0@T(0,y,j*h/n+.12),.05,1)))((BF+[wei,hbl,senf])[int(R()*11)],(R()-.5)*.4) for j in range(n)]
    elif TEE: m=[M('kist%d'%i,a,b,.2,.6) for i,(a,b) in enumerate((('#d9553f','#e46a52'),('#3f9a86','#52ad99'),('#f0b545','#f8c662'),('#f5efe0','#fdf9ee'),('#7aa9c9','#8fbbd8')))][int(R()*5)]; box(l*.97,w-.3,h*.98,m,M0@T(0,0,h/2),.2,2); t=['TEE','KAFFEE','KEKSE','ZUCKER','HAFER','MINZE'][int(R()*6)]; [(box(l*.7,.12,h*.5,papier,M0@T(0,s*(w/2-.1),h/2),.03,1),text(t,min(h*.36,l*.17),(rot,teal,tinte)[int(R()*3)],M0@T(0,s*(w/2-.02),h/2,rx=math.pi/2,rz=0 if s<0 else math.pi),.02)) for s in(-1,1)]
    else:
        box(l*.98,w-.3,h*.94,anth,M0@T(0,0,h/2),.12,1)
        for s in(-1,1):
            [box(l*.05,.1,h*.62,schw,M0@T(l*(-.1+j*.075),s*(w/2-.1),h/2),0) for j in range(7)]
            for j in range(3): c=(3,6,5,3,4)[int(R()*5)]; LEDR.append((c,fl(-s*-l*(.42-j*.05),-(w/2-.05) if s<0 else -(w/2-.05),h*.5,l*.028,l*.028,c,M0@(Matrix() if s<0 else T(rz=math.pi)),R())))
CH=14.; i=0
while i<N:
    n=int(CH+R()*3) if not SRV else 16; m=i+n//2; I=range(i,i+n+1)
    if not any(gap(j) or bri(j) or frei(j) or stra(j) for j in I):
        z1=min(min(hk(j,1),hk(j,-1)) for j in I)-.55; z0=bas(m); hh=z1-z0
        if hh>1.3:
            K=Matrix.Translation(Vector((*at(m,0).xy,z0)))@Matrix.Rotation(q(m)[3]-math.pi/2,4,'Z'); z=0; ziel={'akten':5.2,'konferenz':4.6,'teekueche':8.,'server':4.4}[ID]; ns=max(1,round(hh/ziel)); g=[.75+.5*R() for _ in range(ns)]; g=[x/sum(g)*hh for x in g]
            for k,h in enumerate(g): lage(K@T((R()-.5)*.5,(R()-.5)*.35,z,rz=(R()-.5)*.035),2*H+.7+R()*.5,n*.97,h-.06,k); z+=h
    i+=n
for c in set(c for c,_ in LEDR): led([v for k,v in LEDR if k==c],c)
log('Unterbau')
# ===== Leitplanken =====
src=open(BL+'welt.py').read(); exec(src[src.index('RAND=[]'):src.index("STREIF,RANDR=")]); STREIF,RANDR=6.8,.25
for s in(1,-1):
    for c in laufe(lambda i:q(i)[6 if s>0 else 7] and not gap(i) and not roh(i)):
        if len(c)<4: continue
        L=[at(i,s*(H+.15),.78) for i in c]
        if AKT:
            k=0;j=0
            while k<len(L)-3:
                w=L[k:min(len(L),k+27)]; m=bunt[j%6]; ganz=len(w)>6; tube(w[1:-2] if ganz else w,.8,m,None,6); e=w[-3] if ganz else w[-1]; Kq=Matrix.Translation(e)@(w[-1]-w[-2]).to_track_quat('Z','Y').to_matrix().to_4x4(); lathe([(.78,0),(.24,2.0)],teig,Kq,6); lathe([(.25,1.95),(0,2.6)],m,Kq,6); tube(w[0:2],.86,messing,None,10); k+=26; j+=1
        elif SRV: tube(L,.55,schw,None,8); led([((L[j]+Vector((0,0,.62)),L[j]+aus(c[j],s).normalized()*-.62,L[j+1]+aus(c[j+1],s).normalized()*-.62,L[j+1]+Vector((0,0,.62))),j,j+1) for j in range(len(L)-1)],2)
        else: rand(L,.82); [sph(.84,(petr if KON else rot),Matrix.Translation(e),14,9) for e in(L[0],L[-1])]
bau_rand()
if SRV:      # Lichtkanten an der ganzen Bahn
    for s in(1,-1):
        for c in laufe(lambda i:not gap(i)): led([((at(j,s*(H-.05),.10),at(j,s*(H+.42),.10),at(j+1,s*(H+.42),.10),at(j+1,s*(H-.05),.10)),j,j+1) for j in c[:-1]],1); strip([(at(j,s*(H+.42),.08),at(j,s*(H+.44),-.5)) for j in c],schw)
# Pfeiler unter Brücken
for i in range(0,N,15):
    if (bri(i) or stra(i)) and not gap(i):
        for s in(1,-1):
            b=at(i,s*(H+1.5))
            if all((p[0]-b.x)**2+(p[2]+b.y)**2>(H+1.4+(3 if roh(k) else 0))**2 or p[1]>q(i)[1]-4 for k,p in enumerate(P)):
                z=at(i,s*H).z+.2
                if SRV: tube([(b.x,b.y,0),(b.x,b.y,z)],.75,anth,seg=12); [torus(.80,.10,alu,T(b.x,b.y,z*f),16,6) for f in(.12,.9)]; led([((Vector((b.x+math.cos(a)*.82,b.y+math.sin(a)*.82,z*.45)),Vector((b.x+math.cos(a+.5)*.82,b.y+math.sin(a+.5)*.82,z*.45)),Vector((b.x+math.cos(a+.5)*.82,b.y+math.sin(a+.5)*.82,z*.45+.5)),Vector((b.x+math.cos(a)*.82,b.y+math.sin(a)*.82,z*.45+.5))),0,0) for a in[k*.5236 for k in range(12)]],7)
                elif TEE: # Löffel und Becher
                    k=0; h0=0
                    while h0<z-3.2: lathe(curve([(1.15,0),(1.25,.2),(1.55,2.6),(1.6,3.1),(1.45,3.1)],3),(wei,rot,teal,gelb)[k%4],T(b.x,b.y,h0),20); h0+=2.7; k+=1
                    lathe([(0,0),(1.5,0),(1.5,z-h0),(0,z-h0)],holzh,T(b.x,b.y,h0),18)
                else: hexa(1.0,z,bunt[(i//15)%6],T(b.x,b.y,1.5),True,bunt[(i//15)%6])
# Thermoskannen als Tunnel
def stuecke(f):
    st=0
    while st<N and f(st): st+=1
    out=[];a=None
    for i in range(st,st+N+1):
        j=f(i) and i<st+N
        if j and a is None: a=i
        if not j and a is not None: out.append((a,i-1)); a=None
    return out
if TEE:
    for n,(a,b) in enumerate(stuecke(roh)):
        RR=H+2.1; W2=30; m=(BF[1],BF[7],BF[3])[n%3]; ring=lambda i,r,W2=W2:[at(i,math.cos(-.16+j/W2*(math.pi+.32))*r).lerp(at(i,math.cos(-.16+j/W2*(math.pi+.32))*r),1)+Vector((0,0,1.1+math.sin(-.16+j/W2*(math.pi+.32))*r-math.cos(-.16+j/W2*(math.pi+.32))*r*q(i)[4])) for j in range(W2+1)]
        def haut(r,i0,i1,mt,innen=False):
            o=strip([ring(i,r(i) if callable(r) else r) for i in range(i0,i1+1,2)],mt,True); c=at((i0+i1)//2,0); f=o.data.polygons[len(o.data.polygons)//2]; w=f.normal.dot(f.center-c)
            if (w<0)!=innen: o.data.flip_normals()
        haut(RR,a,b,alu,True); haut(RR+.75,a+2,b-2,m); [haut(lambda j,i=i:RR+1.3-.25*abs(j-i-3)/3,i,i+6,alu) for i in(a,b-6)]; [strip([ring(i,RR),ring(i,RR+1.05)],alu,nach=(at(i,0)-at(i+d,0))) for i,d in((a,1),(b,-1))]; [haut(RR+.82,i,i+2,wei) for i in(a+12,b-14)]
        mi=(a+b)//2; K=Matrix.Translation(at(mi,0,1.1+RR+.8))@Matrix.Rotation(q(mi)[3]-math.pi/2,4,'Z'); text('HEISS!',5,wei,K@T(0,0,-.05,rz=math.pi/2),.12)
if SRV:
    for a,b in stuecke(stra):     # Kabelstrang
        C=[hbl,anth,kor,BF[4],anth,BF[2],senf,anth]
        for j in range(8): tube([at(i,(j-3.5)*2.0+math.sin(i*.045+j)*.12,-.95) for i in range(a,b+1,3)],1.06,C[j],None,10)
        for i in range(a+6,b,26): K=Matrix.Translation(at(i,0))@Matrix.Rotation(q(i)[3]-math.pi/2,4,'Z')@Matrix.Rotation(-math.atan(q(i)[5]),4,'Y')@Matrix.Rotation(math.atan(q(i)[4]),4,'X'); box(1.8,17.4,.4,mgr,K@T(0,0,.08),.15,2); box(1.8,17.4,.6,wei,K@T(0,0,-2.3),.15,2); [box(1.8,.6,2.6,wei,K@T(0,s*8.5,-1.1),.15,2) for s in(-1,1)]
        G['strang']=(a,b)
    for n,K0 in enumerate(D['KANAL']):     # Kabelkanäle, versteckt zwischen Schränken
        pt=lambda k,s,z:Vector((K0[k][0]+math.cos(K0[k][2])*s,-(K0[k][1]-math.sin(K0[k][2])*s),z)); nk=len(K0)
        for s in(1,-1): strip([(pt(k,s*3.75,0),pt(k,s*3.75,2.2),pt(k,s*4.6,2.2),pt(k,s*4.6,0)) for k in range(nk)],anth); led([((pt(k,s*3.72,.5),pt(k,s*3.72,.8),pt(k+1,s*3.72,.8),pt(k+1,s*3.72,.5)),k*.6,k*.6+.6) for k in range(6,nk-7)],7)
        strip([(pt(k,3.75,.07),pt(k,-3.75,.07)) for k in range(nk)],M('rost','#3a4252','#5a6478',2.2,.3,(1,1,1)),nach=Vector((0,0,1)))
        for k in range(8,nk-8,5): tube(curve([pt(k,4.2,2),pt(k,4.0,7),pt(k,0,9.2),pt(k,-4.0,7),pt(k,-4.2,2)],4),.42,(anth,schw)[(k//5)%2],None,8)     # Kabelbögen als Dach
        for k in range(5,nk-6,3):      # Vorhang aus Schränken links und rechts
            for s in(1,-1):
                c=pt(k,s*(8.2+R()*1.5),0)
                if all((p[0]-c.x)**2+(p[2]+c.y)**2>(H+4)**2 for p in P[::2] if p[1]<12) and all((p[1]-c.x)**2+(p[2]+c.y)**2>(p[3]+3.5)**2 for p in D['PROPS']):
                    h=9+R()*9; X=T(c.x,c.y,0,rz=K0[k][2]-math.pi/2); box(6.6,5.2,h,anth,T(0,0,h/2),.2,1); [led([fl((j-1.5)*1.1,-2.66 if s>0 else -2.66,h*z,.5,.3,3,T(rz=0 if t else math.pi),R()) for j in range(4) for z in(.3,.5,.7,.88)],(3,6)[t]) for t in(0,1)]; X=Matrix()
# Startbogen
X=Matrix.Translation(at(START,0))@Matrix.Rotation(q(START)[3]-math.pi/2,4,'Z'); BY=H+2.4; zb=bas(START)-q(START)[1]
for s in(1,-1):
    if SRV: [tube([(a,s*BY+b,zb),(a,s*BY+b,15)],.22,alu,seg=8) for a in(-.8,.8) for b in(-.8,.8)]; [box(1.9,1.9,.25,alu,T(0,s*BY,z),.05,1) for z in(1,5,9,13)]; led([fl(0,s*BY-.3,7.5,.35,13.5,1,None,3)],1); led([fl(0,-s*BY-.3,7.5,.35,13.5,1,T(rz=math.pi),3)],1); box(3,3,.8,schw,T(0,s*BY,zb+.4),.2,2)
    elif AKT: box(4,4,2.4,pinkg,T(0,s*BY,zb+1.2),.4,3); hexa(.95,14.5,gelb if s>0 else bunt[0],T(0,s*BY,zb+3.4))
    elif KON: lathe([(0,0),(1.5,0),(1.5,11),(1.2,11.6),(1.2,13),(0,13)],BF[7] if s>0 else BF[1],T(0,s*BY,zb),24); lathe(curve([(1.55,9.8),(1.6,15.6),(1.3,16.2),(0,16.3)],3),schw,T(0,s*BY,zb),24)
    else: tube([(0,s*BY,zb),(0,s*BY,zb+12.5)],.55,holz,seg=12); sph(2.1,holz,T(0,s*BY,zb+14.6,s=(.45,1,1.35)),22,14); lathe(curve([(0,0),(1.8,0),(2.0,.4),(1.7,3.4),(1.5,3.4),(1.4,1)],3),teal,T(0,s*BY,zb),24)
if SRV:
    box(1.6,2*BY,4.2,schw,T(0,0,13),.2,2)
    for sd in(1,-1):
        c=bpy.data.curves.new('t','FONT'); c.body='START'; c.size=3.2; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('t',c); sc.collection.objects.link(o); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); K=T(-.86*sd,0,13,rx=math.pi/2,rz=-sd*math.pi/2); led([([K@me.vertices[i].co for i in p.vertices],0,0) for p in me.polygons if len(p.vertices)==4]+[([K@me.vertices[i].co for i in (*p.vertices,p.vertices[2])][:4] ,0,0) for p in []],11) if 0 else None
        bm=bmesh.new(); u=bm.loops.layers.uv.new('tile')
        for p in me.polygons:
            f=bm.faces.new([bm.verts.new(X@K@me.vertices[i].co) for i in p.vertices]); 
            for l in f.loops: l[u].uv=(11.5,.2)
        m2=bpy.data.meshes.new('l'); bm.to_mesh(m2); bm.free(); m2.materials.append(ledm(11)); o=bpy.data.objects.new('led',m2); sc.collection.objects.link(o); G['led'].append(o)
else:
    ban=[(Vector((0,(k/24*2-1)*(BY-.7),14.3)),Vector((0,(k/24*2-1)*(BY-.7),10.6))) for k in range(25)]; strip(ban,wei,False).modifiers.new('s','SOLIDIFY').thickness=.3; [text('START',2.8,(petr if KON else rot),T(-.3*sd,0,12.5,rx=math.pi/2,rz=-sd*math.pi/2),.05) for sd in(1,-1)]
    for zz in(10.95,13.95): [box(.42,(BY-.7)/14*.96,.36,schw,T(0,((k+.5)/28*2-1)*(BY-.7),zz+(.36 if k%2 else 0)-.18),0) for k in range(28)]
X=Matrix()
# Glasflaschen für den Slalom
if D['AUF']:
    for i,a in enumerate(D['AUF']):
        m=T(a['x'],-a['z'],a['y']); lathe([(0,.1),(1.05,.1),(1.1,.5),(1.1,4.6),(0,4.6)],(M('li0','#59b98f','#6fcaa2',.1,.1),M('li1','#e8a33a','#f3b755',.1,.1),M('li2','#e5647a','#f07f92',.1,.1))[i%3],m,24); lathe([(1.30,1.9),(1.33,2.0),(1.33,4.0),(1.30,4.1)],wei,m,24); [text(c,1.0,rot,m@T(math.cos(b)*1.35,math.sin(b)*1.35,3,rx=math.pi/2,rz=b+math.pi/2),.02) for k in range(3) for j,c in enumerate('LIMO') for b in(k*2.094+(j-1.5)*.42,)]; lathe([(0,9.6),(.62,9.6),(.68,10.3),(.5,10.5),(0,10.5)],rot,m,14)
        cur='glas'; lathe(curve([(0,0),(1.25,0),(1.32,.5),(1.32,5.2),(1.05,6.5),(.46,7.8),(.42,9.7)],4),glas,m,24); cur='atlas'
log('Aufbauten')
# ===== Kleinkram =====
bo=lambda x,y:0 if not D['flaechen'] else max([f[4]*D['tall'] for f in D['flaechen'] if f[0]*2+3<x<f[1]*2-3 and f[2]*2+3<-y<f[3]*2-3] or [-999])
KP=[(x,z) for k in D['KANAL'] for x,z,_ in k]+[(f['x']+math.sin(f['h'])*j,f['z']+math.cos(f['h'])*j) for f in D['FREI'] for j in range(-25,60,4)]
def free(x,y,d): return abs(x)<TX-d and abs(y)<TZ-d and bo(x,y)>-99 and all((p[0]-x)**2+(p[2]+y)**2>(H+d+(3 if p[12] else 0))**2 for p in P[::3]) and all((p[1]-x)**2+(p[2]+y)**2>(p[3]+d)**2 for p in D['PROPS']) and all((a-x)**2+(b+y)**2>(7+d)**2 for a,b in KP)
def scat(n,d,f):
    c=0;t=0
    while c<n and t<n*40:
        t+=1; x=(R()*2-1)*(TX-3); y=(R()*2-1)*(TZ-3)
        if free(x,y,d): f(x,y,bo(x,y)); c+=1
def liegt(n,l,f):
    c=0
    for _ in range(5000):
        x=(R()*2-1)*(TX-4); y=(R()*2-1)*(TZ-4); a=R()*6.28
        if all(free(x+math.cos(a)*t,y+math.sin(a)*t,2) for t in range(0,int(l)+3,2)): f(x,y,bo(x,y),a); c+=1
        if c>=n: break
def klammer(x,y,z): tube([(0,0,0),(3.0,0,0),(3.5,.5,0),(3.0,1.0,0),(.4,1.0,0),(-.1,.55,.1),(.4,.2,.18),(2.5,.2,.18),(2.8,.5,.18),(2.5,.78,.18),(.9,.78,.1)],.13,bunt[int(R()*6)] if R()<.6 else stahl,T(x,y,z+.16,rz=R()*6.28),6)
def pin(x,y,z): m=bunt[int(R()*6)]; c=T(x,y,z+.75,rx=1.2,rz=R()*6); lathe(curve([(0,.0),(.75,.05),(.8,.3),(.42,.5),(.38,1.3),(.62,1.6),(.6,1.85),(0,1.9)],3),m,c,14); tube([(0,0,0),(0,0,-1.5)],.08,stahl,c,6)
def stift(x,y,z,a): hexa(.8,14,bunt[int(R()*6)],T(x,y,z+.78,rz=a)@T(ry=math.pi/2),True,None)
def kuli(x,y,z,a): c=T(x,y,z+.75,rz=a)@T(ry=math.pi/2); lathe(curve([(.15,-1),(.5,.4),(.72,3),(.72,13),(.5,13.6),(0,13.7)],3),(petr,wei,kor,anth)[int(R()*4)],c,14); lathe([(.75,6),(.8,6.1),(.8,6.6),(.75,6.7)],alu,c,14); tube([(0,0,13.6),(0,0,15)],.28,alu,c,8)
def blattp(x,y,z,a=0): box(13,9,.10,papier,T(x,y,z+.06,rz=a),0); [box(9,.22,.04,mgr,T(x,y,z+.12,rz=a)@T(-1,3-k*.9),0) for k in range(7)]
def block(x,y,z): box(8,11,.7,wei,T(x,y,z+.36,rz=R()*3),.1,1)
if KON or AKT:
    scat(40,2.4,klammer); scat(18,2,pin); liegt(12,17,stift); liegt(9,17,kuli); scat(9,9,lambda x,y,z:blattp(x,y,z,R()*3)); scat(9,5,lambda x,y,z:box(6,6,.4,(gelb,rosa,mint)[int(R()*3)],T(x,y,z+.2,rz=R()*3),.05,1)); scat(4,8,lambda x,y,z:(box(10,14,.9,(BF[0],BF[1],BF[7],BF[3])[int(R()*4)],T(x,y,z+.45,rz=R()*3),.15,2)))
elif TEE:
    scat(170,1.0,lambda x,y,z:sph(.36,kaffee,T(x,y,z+.25,rz=R()*3,s=(1.4,1,.75)),7,5)); scat(26,1.6,lambda x,y,z:box(1.6,1.6,1.4,zucker,T(x,y,z+.7,rz=R()*3),.18,2)); scat(60,.9,lambda x,y,z:sph(.16+R()*.3,teig,T(x,y,z+.12),5,4))
    def loeffel(x,y,z,a): c=T(x,y,z,rz=a); tube([(0,0,.45),(5,0,.6),(11,0,.5)],[.42,.34,.55],alu,c,8); sph(1.9,alu,c@T(12.2,0,.6,s=(1.35,.85,.26)),18,10)
    liegt(12,15,loeffel); liegt(6,14,lambda x,y,z,a:tube([(0,0,.5),(14,0,.5)],.5,(strohr,wei)[int(R()*2)],T(x,y,z,rz=a),10)); scat(10,6,lambda x,y,z:(box(9,9,.35,(wei,rosa,mint)[int(R()*3)],T(x,y,z+.2,rz=R()*3),.1,1),box(9,4.4,.3,wei,T(x,y,z+.5,rz=R()*3),.1,1))); scat(14,3,lambda x,y,z:lathe(curve([(0,0),(1.9,0),(2.1,.3),(1.9,.7),(0,.8)],3),teig,T(x,y,z),16))
else:
    scat(46,1.6,lambda x,y,z:lathe([(0,0),(.8,0),(.8,.5),(.3,.6),(.28,1.9),(0,2.2)],stahl,T(x,y,z+.4,ry=1.45,rz=R()*6),10)); scat(16,5,lambda x,y,z:(box(4.4,4.4,.6,schw,T(x,y,z+.7),.1,1),[box(.3,.9,.12,alu,T(x,y,z)@T(rz=s*math.pi/2)@T(-1.7+k*.85,-2.5,.35),0) for s in range(4) for k in range(5)])); liegt(9,17,lambda x,y,z,a:(tube([(k,math.sin(k*.5)*.8,.45) for k in range(0,16)],.42,(hbl,kor,anth,senf)[int(R()*4)],T(x,y,z,rz=a),7),box(2,1.2,1,scheib,T(x,y,z,rz=a)@T(16,math.sin(8)*.8,.5),.1,1))); scat(12,6,lambda x,y,z:(box(9,3.2,.5,BF[2],T(x,y,z+.4,rz=(a:=R()*3)),.05,1),[box(1.5,2.4,.4,schw,T(x,y,z+.4,rz=a)@T(-3.4+k*1.7,0,.4),.05,1) for k in range(5)]))
log('Kleinkram')
# ===== Tischplatte (und Stuhl) =====
cur='tisch'; TI=[]
def platte(n,poly,z,img,br):
    bm=bmesh.new(); ut=bm.loops.layers.uv.new('tile'); ul=bm.loops.layers.uv.new('licht'); f=bm.faces.new([bm.verts.new((x,y,z)) for x,y in poly])
    for l in f.loops: c=l.vert.co; l[ut].uv=(c.x/br,c.y/br); l[ul].uv=((c.x+TX)/2/TX,(c.y+TZ)/2/TZ)
    o=bm2(bm,M(n,'#fff',img=BL+img),False); TI.append((n,o)); return o
rr=lambda x0,x1,y0,y1,r,n=8:[(cx+math.cos(a)*r,cy+math.sin(a)*r) for cx,cy,a0 in((x1-r,y1-r,0),(x0+r,y1-r,1),(x0+r,y0+r,2),(x1-r,y0+r,3)) for a in[(a0+k/n)*math.pi/2 for k in range(n+1)]]
def saum(poly,z0,z1,m,raus=.0): strip([(Vector((x,y,z1)),Vector((x,y,z0))) for x,y in poly+[poly[0]]],m)
TH=-150
if AKT:
    st,ti=D['flaechen']; f=lambda s:(s[0]*2,s[1]*2,-s[3]*2,-s[2]*2,s[4]*D['tall']); a,b,c,d,z=f(ti); po=rr(a,b,c,d,5); platte('tisch',po,z,'t_akten.png',60); cur='atlas'; saum(po,z-5,z,eiche); cur='raum'; box(b-a-1,d-c-1,.6,wei,T((a+b)/2,(c+d)/2,z-5.2),0); cur='atlas'
    a2,b2,c2,d2,z2=f(st); po=rr(a2,b2,c2,d2,26,12); cur='tisch'; platte('sitz',po,z2,'b_stoff.png',26); cur='atlas'
    prevz=[(z2,0),(z2-3,1.6),(z2-9,2.0),(z2-13,0)]; cx,cy=(a2+b2)/2,(c2+d2)/2
    for (h0,o0),(h1,o1) in zip(prevz,prevz[1:]): strip([(Vector((x+(x-cx)/200*o0,y+(y-cy)/150*o0,h0)),Vector((x+(x-cx)/200*o1,y+(y-cy)/150*o1,h1))) for x,y in po+[po[0]]],M('polster','#2a7a76','#358e89',.3,.95),True)
    cur='raum'; box(b2-a2-14,d2-c2-14,6,anth,T(cx,cy,z2-16),4,3); tube([(cx,cy,z2-18),(cx,cy,TH+22)],8,alu,seg=20); [ (tube([(cx,cy,TH+22),(cx+math.cos(w)*96,cy+math.sin(w)*96,TH+14)],[8,5],anth,seg=10),sph(9,schw,T(cx+math.cos(w)*96,cy+math.sin(w)*96,TH+8),14,10)) for w in[k*1.2566 for k in range(5)]]
    le=M('netz','#39454f','#4a5863',.6,.8); X=T(a2-16,cy,z2+72,ry=-.12); box(9,(d2-c2)*.82,118,le,None,4,4); box(12,(d2-c2)*.86,8,anth,T(0,0,59),3,3); box(12,(d2-c2)*.86,8,anth,T(0,0,-59),3,3); X=Matrix(); tube(curve([(a2+30,cy,z2-14),(a2-22,cy,z2-10),(a2-24,cy,z2+30)],6),6,anth,seg=10)
    [ (tube([(cx+10,cy+s*((d2-c2)/2+14),z2-14),(cx+10,cy+s*((d2-c2)/2+16),z2+38)],4,anth,seg=10),box(100,18,7,schw,T(cx+10,cy+s*((d2-c2)/2+16),z2+41),3,3)) for s in(-1,1)]
    [box(10,10,z-5-TH,wei,T(e*0+(a+b)/2+s*((b-a)/2-14),(c+d)/2+u*((d-c)/2-14),(z-5+TH)/2),1.5,2) for e in(0,) for s in(-1,1) for u in(-1,1)]; box(70,110,z-60-TH+30,wei,T(b-60,d-70,TH+(z-60-TH+30)/2),2,2); [box(66,2,34,hgr,T(b-60,d-126,TH+22+k*40),1,1) for k in range(3)]
else:
    po=rr(-TX,TX,-TZ,TZ,6); platte('tisch',po,0,'t_%s.png'%ID,{'konferenz':72,'teekueche':70,'server':64}[ID]); cur='atlas'
    if SRV: saum(po,-5,0,schw); led([((Vector((*p0,-1.6)),Vector((*p0,-2.5)),Vector((*p1,-2.5)),Vector((*p1,-1.6))),(k*2),(k*2+2)) for k,(p0,p1) in enumerate(zip(po,po[1:]+[po[0]]))],7)
    else: saum(po,-6,0,eiche if KON else hgr)
    cur='raum'
    if TEE: box(2*TX-24,2*TZ-24,-6-TH,M('front','#bfe0d3','#cbe8dc',.03,.4),T(0,0,(TH-6)/2),2,2); [ (box(80,3,-TH-30,M('front2','#cde9de','#d7f0e6',.03,.35),T(-TX+62+k*88,s*(TZ-11),(TH-6)/2),2,2),tube([(-TX+62+k*88-16,s*(TZ-8),-22),(-TX+62+k*88+16,s*(TZ-8),-22)],1.4,messing,seg=8)) for k in range(7) for s in(-1,1)]
    elif KON: [ (box(150,18,6,anth,T(s*(TX-120),0,-10),2,2),tube([(s*(TX-120),0,-10),(s*(TX-120),0,TH)],12,anth,seg=20),lathe([(0,0),(70,0),(70,4),(0,8)],anth,T(s*(TX-120),0,TH),36)) for s in(-1,1)]
    else: [box(14,14,-6-TH,anth,T(s*(TX-20),u*(TZ-20),(TH-6)/2),1,1) for s in(-1,1) for u in(-1,1)]
# ===== Raum =====
cur='raum'; Wx,Wb,Wf,Wt=1050,760,-680,330; HUE=[]; FRONT=KON or AKT; FEN=[]
if FRONT: Wb,Wt=640,520      # hohe Räume mit Fensterfront vom Boden bis zur Decke
def wand(pts,m):
    o=strip(pts,m); HUE.append(o); me=o.data      # Innenseite zeigt in den Raum
    for f in me.polygons:
        if f.normal.dot(f.center-Vector((0,0,f.center.z)))>0: f.flip()
    me.update(); return o
def busch(x,y,r,topf=None):
    lathe(curve([(0,0),(r*.7,0),(r*.8,r*.2),(r*.9,r*1.0),(r*.8,r*1.0),(r*.75,r*.9),(0,r*.9)],3),topf or wei,T(x,y,TH),26)
    for i in range(34): a=i*2.4; l=r*(1.3+.9*R()); h=r*(1.0+2.6*(i/34)); blatt(l,l*.26,(blg,blh)[i%2],T(x+math.cos(a)*r*.1,y+math.sin(a)*r*.1,TH+h,rz=a),.4+.4*(1-i/34),5)
    tube([(x,y,TH+r*.8),(x,y,TH+r*3.4)],r*.08,holzd,seg=6)
def drucker():      # Laserdrucker, Vorderseite nach -y; wirft im Spiel Blätter über die Bahn
    box(84,54,26,wei,T(0,0,15),3,3); box(80,2,9,hgr,T(0,-27,9),1,1); box(30,1.4,2,anth,T(0,-28.2,10),.4,1); box(80,2,9,hgr,T(0,-27,20),1,1); box(30,1.4,2,anth,T(0,-28.2,21),.4,1)
    box(84,54,17,anth,T(0,0,37),3,3); box(58,3,5,schw,T(-8,-27,42),.8,1); box(58,24,2,mgr,T(-8,-36,36,rx=.22),1,2); box(86,56,9,wei,T(0,1,50),3.5,3); box(72,40,2.5,anth,T(-4,6,55.5),1,1); box(24,12,2.4,schw,T(28,-26,53,rx=.5),1,2)
    led([fl(26,-28.3,54.6,14,6,8,T(rx=0),.3)],8); led([fl(37,-28.4,54.6,2.6,2.6,10,None,.5)],10); led([fl(37,-28.4,44,3,3,4,None,.123)],4); text('DRUCKI 3000',7,kor,T(-16,-27.2,30.3,rx=math.pi/2),.3)
    box(26,18,6,seite,T(-4,8,59.5,rz=.12),.2,1)
def stuhlb(x,y,a,m=None):
    m=m or petr; c=T(x,y,TH,rz=a); box(62,58,9,m,c@T(0,0,66),5,3); box(60,7,70,m,c@T(0,30,116,rx=-.14),4,3); tube([(0,0,60),(0,0,14)],4.5,alu,c,10); tube([(0,24,62),(0,34,84)],4,anth,c,8); [ (tube([(0,0,16),(math.cos(w)*36,math.sin(w)*36,9)],3.4,anth,c,6),sph(5,schw,c@T(math.cos(w)*36,math.sin(w)*36,5),8,6)) for w in[k*1.2566 for k in range(5)]]; [box(6,34,4,anth,c@T(s*33,2,90),1.5,1) for s in(-1,1)]
def monitor(c,k=0):
    box(74,4,44,anth,c@T(0,0,42),1.2,1); tube([(0,2,0),(0,2,26)],3,alu,c,8); box(30,20,2,alu,c@T(0,2,1),1,1); B=[fl(0,-2.3,42,69,39,8,c,.3)]; led(B,8); led([fl(-24+(j%3)*20,-2.7,32+(j//3)*16,14,10+(j*k)%5,(9,10,0)[(j+k)%3],c,.4) for j in range(5)],(9,10,0)[k%3])
def platz(x,y,a,k):     # Schreibtischinsel für zwei
    c=T(x,y,0,rz=a); box(190,150,5,(wei,eiche)[k%2],c@T(0,0,-52),1.5,1); [box(6,140,96,(wei,alu)[k%2],c@T(s*88,0,-102),1,1) for s in(-1,1)]; box(184,3,34,(petr,kor,senf,hbl)[k%4],c@T(0,0,-32),2,2)
    for s in(-1,1): m=c@T(rz=0 if s<0 else math.pi)@T(-24,-28,-49.5); monitor(m,k); box(44,15,2,wei,m@T(4,-26,1),.6,1); box(8,12,2.5,anth,m@T(38,-26,1),1,1); lathe([(0,0),(5,0),(5.4,11),(4.4,11),(4,2)],(kor,wei,senf)[k%3],m@T(58,-8,0),14); [box(5,16,22,BF[(k+j)%8],m@T(-60+j*5.6,6,11),.4,1) for j in range(4)]
    for s in(-1,1): p=c@Vector((s*14,-s*112*1.0 if s>0 else 112,0)); stuhlb(p.x,p.y,a+(0 if p.y<y else math.pi)+(R()-.5)*.6 if a==0 else a,(anth,petr,hbl,kor)[(k+s)%4])
    tube([(x,y,Wt),(x,y,150)],.8,schw,seg=5); lathe(curve([(4,34),(10,32),(34,8),(40,0),(37,0),(30,8),(6,28)],3),(wei,senf,kor)[k%3],T(x,y,120),26); led([fl(0,0,0,40,40,0,T(x,y,124,rx=math.pi),0,'z')],0)
if not SRV:
    tepp=M('tepp','#9aa6ad','#aeb9bf',.05,.95); HUE.append(box(2*Wx,Wb-Wf,8,tepp if not TEE else M('diele2','#d8bf98','#e6d1ae',.05,.5,(1,.08,1)),T(0,(Wb+Wf)/2,TH-4),0)); [box(420,300,1.2,(petr,senf,kor,hbl)[k%4],T(-620+k*410,(-420 if k%2 else 440),TH+.5),.4,1) for k in range(4)]
    ww=M('wandw','#eef1f2','#f8f9f9',.01,.9); wp=M('wandp','#2f8782','#37938d',.01,.9)
    wand([(Vector((-Wx,Wf,TH)),Vector((-Wx,Wf,Wt))),(Vector((-Wx,Wb,TH)),Vector((-Wx,Wb,Wt)))],wp if not TEE else ww); wand([(Vector((Wx,Wf,TH)),Vector((Wx,Wf,Wt))),(Vector((Wx,Wb,TH)),Vector((Wx,Wb,Wt)))],ww); wand([(Vector((-Wx,Wf,TH)),Vector((-Wx,Wf,Wt))),(Vector((Wx,Wf,TH)),Vector((Wx,Wf,Wt)))],ww)
    dec=box(2*Wx,Wb-Wf,8,M('deck','#f3f5f6','#fbfcfc',.01,.9),T(0,(Wb+Wf)/2,Wt+4),0); HUE.append(dec)
    # Fensterfront
    if FRONT:
        FEN.append(box(2*Wx,30,30,wei,T(0,Wb,TH+15),2,1)); [FEN.append(box(60,34,Wt-TH,wei,T(-Wx+k*210,Wb,(Wt+TH)/2),3,2)) for k in range(11)]; [FEN.append(box(9,14,Wt-TH,anth,T(-Wx+105+k*210,Wb,(Wt+TH)/2),1,1)) for k in range(10)]; [FEN.append(box(2*Wx,14,h,anth,T(0,Wb,z),1,1)) for z,h in((90,9),(300,9),(Wt-5,10))]; HUE+=FEN
    else:
        HUE.append(box(2*Wx,14,46,wei,T(0,Wb,TH+23),1,1)); [HUE.append(box(12,16,Wt-TH,anth,T(-Wx+k*2*Wx/9,Wb,(Wt+TH)/2),1,1)) for k in range(10)]; [HUE.append(box(2*Wx,14,8,anth,T(0,Wb,z),1,1)) for z in(TH+50,170,Wt-4)]
    # Deckenlichter und Lamellen
    led([fl(-760+k*304,0,Wt-7,30,1000,0,T(0,40,0)@T(rx=0),.2,'z') if 0 else ([Vector((-760+k*304+a,40+b,Wt-6)) for a,b in((-14,-520),(-14,520),(14,520),(14,-520))],.2,.2) for k in range(6)],0); [HUE.append(box(6,900,26,(hgr,petr,hgr)[k%3],T(-912+k*76,40,Wt-22),1,1)) for k in range(25) if (k-2)%4]
    # Inseln
    pl=[(-760,430,0),(-440,520,0),(420,540,0),(760,430,0),(-800,-430,0),(800,-440,0)] if not KON else [(-800,560,0),(800,560,0),(-820,-480,0),(820,-480,0),(-380,600,0),(400,600,0)]
    if TEE: pl=pl[:4]+[(-820,-330,0)]
    if FRONT: pl=[(x,min(y,452),a) for x,y,a in pl]
    for k,(x,y,a) in enumerate(pl): platz(x,y,a,k)
    for x,y,r in((-960,120,34),(960,150,38),(-560,-560,30),(560,-590,32),(-980,680,36),(990,680,34),(60,690,30)): busch(x,min(y,Wb-62),r,(wei,kor,petr,anth)[int(R()*4)])
    # Regal mit Ordnern an der Stirnwand
    def regalb(x,y,a,b=300,n=4):
        c=T(x,y,TH,rz=a); box(b,46,6,eiche,c@T(0,0,4),1,1); [box(6,46,n*70+10,eiche,c@T(s*b/2,0,n*35+4),1,1) for s in(-1,0,1)]
        for k in range(n):
            box(b,46,5,eiche,c@T(0,0,(k+1)*70+4),1,1); u=-b/2+12
            while u<b/2-16:
                if abs(u)<12: u=14
                if R()<.78: w=12+R()*4; box(w-1,34,46+R()*8,BF[int(R()*8)],c@T(u+w/2,-2,k*70+34),.6,1); u+=w
                else: lathe(curve([(0,0),(9,0),(11,12),(8,20),(0,20)],3),(wei,kor,senf)[int(R()*3)],c@T(u+13,-4,k*70+8),14); u+=28
    if not TEE: regalb(-300,Wf+30,math.pi,320); regalb(340,Wf+30,math.pi,320); regalb(Wx-30,-120,-math.pi/2,320)
    # Besprechungsraum aus Glas hinten links, Sofaecke
    X=T(-Wx+190,-60,0); [tube([(x,y,TH),(x,y,Wt-30)],4,anth,seg=6) for x in(-150,150) for y in(-190,0,190)]; [box(300,3,6,anth,T(0,y,z),0) for y in(-190,190) for z in(TH+4,Wt-30)]; [box(3,380,6,anth,T(x,0,z),0) for x in(-150,150) for z in(TH+4,Wt-30)]; box(170,90,5,eiche,T(0,0,-52),2,2); tube([(0,0,-54),(0,0,TH)],10,anth,seg=12); X=Matrix(); [stuhlb(-Wx+190+x,-60+y,b,(kor,hbl)[k%2]) for k,(x,y,b) in enumerate(((-50,-80,math.pi),(50,-80,math.pi),(-50,80,0),(50,80,0)))]
    def sofab(x,y,a,m): c=T(x,y,TH,rz=a); box(240,84,34,m,c@T(0,0,32),12,4); box(244,26,74,m,c@T(0,36,62),11,4); [box(26,86,54,m,c@T(s*122,0,40),10,4) for s in(-1,1)]; [box(44,16,42,n,c@T(-70+i*70,18,70,rx=-.25,rz=(i-1)*.2),7,3) for i,n in enumerate((senf,wei,kor))]
    sofab(Wx-250,60,-math.pi/2,hbl); lathe([(0,46),(52,46),(54,50),(0,52)],eiche,T(Wx-400,60,TH),30); tube([(Wx-400,60,TH+46),(Wx-400,60,TH)],5,anth,seg=8)
    # Whiteboard mit Zetteln
    X=T(-Wx+16,300,70,rz=math.pi/2); box(300,6,170,wei,None,2,1); box(306,4,176,alu,T(0,3,0),2,1); [box(22,1.2,22,(gelb,rosa,mint,hbl)[int(R()*4)],T(-120+(i%8)*32,-4,56-(i//8)*32,ry=(R()-.5)*.2),.2,1) for i in range(19)]; tube([(-120,-5,-60),(-60,-5,-30),(-10,-5,-44),(60,-5,0),(120,-5,-12)],2,kor,seg=5); X=Matrix()
    text('FLITZER & CO.',84,anth,T(90,Wf+6,235,rx=math.pi/2,rz=math.pi),5); 
    if KON:    # Bildschirm und Stühle am Tisch
        box(560,16,300,schw,T(0,Wf+16,60),4,2); K=T(0,Wf+26,60,rz=math.pi); led([fl(0,0,0,540,282,8,K,.3)],8); led([fl(-200+k*70,-1.5,-110+h/2,44,h,9,K,.5) for k,h in enumerate((60,96,72,130,110,170))],9); led([fl(-90,-1.5,112,300,20,0,K,.5),fl(-140,-1.5,84,200,9,0,K,.5)],0); led([fl(180,-1.5,40-k*30,120-k*20,12,10,K,.5) for k in range(4)],10)
        [stuhlb(x,s*(TZ+74),0 if s>0 else math.pi,(petr,anth,kor,hbl)[k%4]) for s in(-1,1) for k,x in enumerate((-250,-125,0,125,250))]; [stuhlb(s*(TX+78),0,-s*math.pi/2,senf) for s in(-1,1)]
    if AKT: X=T(150,-TZ-75,TH); box(250,60,180,hgr,T(0,0,90),4,2); [box(118,4,52,wei,T(s*61,32,32+k*56),2,2) for s in(-1,1) for k in range(3)]; [tube([(s*61-14,38,40+k*56),(s*61+14,38,40+k*56)],2,anth,seg=6) for s in(-1,1) for k in range(3)]; X=Matrix(); [ (setattr(sys.modules[__name__],'X',T(56+i*2,-TZ-75,TH+180+i*50,rz=i*.12)),karton(34)) for i in range(2)]; X=T(190,-TZ-75,TH+180,rz=math.pi); drucker(); X=Matrix()
    if TEE:    # Küchenzeile an der Stirnwand
        fr=M('kfr','#e4efe9','#eef6f1',.02,.4); box(1200,80,96,fr,T(0,Wf+44,TH+48),2,1); box(1212,88,7,M('stein','#d9d4c8','#e9e5db',.6,.2),T(0,Wf+44,TH+100),1.5,1); [ (box(92,3,84,M('kfr2','#8fc7b4','#a0d4c2',.02,.4),T(-550+k*100,Wf+85,TH+50),1.5,1),tube([(-566+k*100,Wf+89,TH+80),(-534+k*100,Wf+89,TH+80)],1.6,messing,seg=6)) for k in range(12)]
        fl2=M('fliese','#f3f0e6','#fdfbf4',.3,.15); [box(48,3,23,fl2,T(-590+i*50+(j%2)*25,Wf+3,TH+118+j*25),.8,1) for i in range(24) for j in range(5)]; [ (box(1100,34,6,eiche,T(0,Wf+20,TH+262+z),1,1)) for z in(0,74)]
        for k in range(30): x=-530+k*36; z=TH+266+(74 if k%2 else 0); lathe(curve([(0,0),(9,0),(11,3),(12,17),(10,17),(9,4)],3),(wei,kor,petr,senf,hbl)[k%5],T(x,Wf+20,z),16) if k%5 else lathe(curve([(0,0),(11,0),(12,24),(9,28),(0,29)],3),scheib,T(x,Wf+20,z),16)
        box(120,92,300,alu,T(690,Wf+50,TH+150),5,3); [tube([(640,Wf+99,TH+a),(640,Wf+99,TH+b)],2.6,anth,seg=8) for a,b in((40,150),(190,270))]; X=T(-300,Wf+44,TH+104); coffee(46); X=T(-420,Wf+44,TH+104); coffee(40); X=T(240,Wf+40,TH+104); tube(curve([(0,-20,0),(0,-20,50),(0,10,66),(0,26,50)],5),3.4,alu,seg=10); X=Matrix(); box(110,60,2,anth,T(240,Wf+50,TH+103),1,1)
        for x in(-200,0,200): tube([(x,0,Wt),(x,0,236)],.9,schw,seg=5); lathe(curve([(4,40),(12,37),(42,10),(50,0),(46,0),(36,10),(8,32)],4),(kor,senf,petr)[(x//200)%3],T(x,0,200),34); sph(11,wei,T(x,0,206),14,10)
        [ (lathe([(0,116),(26,116),(28,121),(26,126),(0,127)],eiche,T(x,s*(TZ+56),TH),26),[tube([(x+math.cos(w)*26,s*(TZ+56)+math.sin(w)*26,TH),(x+math.cos(w)*16,s*(TZ+56)+math.sin(w)*16,TH+117)],2.4,anth,seg=6) for w in(.8,2.4,3.9,5.5)],torus(24,1.4,anth,T(x,s*(TZ+56),TH+40),20,6)) for s in(-1,1) for x in(-210,-70,70,210)]
    cur='aussen'; bm=bmesh.new(); ut=bm.loops.layers.uv.new('tile'); f=bm.faces.new([bm.verts.new(v) for v in[(x*(1.3 if FRONT else 1),Wb+650,z) for x,z in((-2100,-560),(2100,-560),(2100,1500 if FRONT else 1000),(-2100,1500 if FRONT else 1000))]]); [setattr(l[ut],'uv',c) for l,c in zip(f.loops,((0,0),(1,0),(1,1),(0,1)))]; bm2(bm,M('garden','#fff',img=BL+'g_buero.png'),False); cur='raum'
else:
    Wx,Wb,Wf,Wt=780,560,-560,300; dk=M('dk','#1a2030','#232b3e',.02,.35); HUE.append(box(2*Wx,Wb-Wf,8,M('dbod','#121826','#1a2234',.02,.15),T(0,0,TH-4),0)); HUE.append(box(2*Wx,Wb-Wf,8,dk,T(0,0,Wt+4),0))
    for k in range(1,13): led([([Vector((-Wx+k*120+a,b,TH+.6)) for a,b in((-1,Wf),(1,Wf),(1,Wb),(-1,Wb))],0,60)],6 if k%2 else 7)
    for pts in(((-Wx,Wf),(-Wx,Wb)),((Wx,Wf),(Wx,Wb)),((-Wx,Wf),(Wx,Wf)),((-Wx,Wb),(Wx,Wb))): wand([(Vector((*p,TH)),Vector((*p,Wt))) for p in pts],dk)
    def schrank(x,y,a,k):
        c=T(x,y,TH,rz=a); w,d,h=96,90,330; box(w,d,h,anth,c@T(0,0,h/2),2,1); box(w-8,2,h-14,schw,c@T(0,-d/2-.6,h/2),1,1); L={3:[],4:[],5:[],6:[],7:[]}
        for j in range(15):
            z=22+j*20.5; box(w-16,3,16,(anth,mgr,anth,schw)[(j+k)%4],c@T(0,-d/2-2,z),1,1); [box(3,1,9,schw,c@T(-2+i*5.4,-d/2-3.8,z),0) for i in range(8)]
            for i in range(6): t=(3,3,6,5,3,7,4)[int(R()*7)]; L[t].append(fl(-w*.39+i*5.4,-d/2-4.4,z+(3 if i%2 else -3),2.6,2.6,t,c,R()))
        [led(v,t) for t,v in L.items() if v]; led([fl(-w/2+2,-d/2-3,h/2,1.4,h-16,(6,7)[k%2],c,.2),fl(w/2-2,-d/2-3,h/2,1.4,h-16,(6,7)[k%2],c,.2)],(6,7)[k%2])
    k=0
    for x in range(-690,691,100):
        for y,a in((Wb-60,0),(Wf+60,math.pi)): schrank(x,y,a,k); k+=1
    for y in range(-400,401,100):
        for x,a in((-Wx+60,math.pi/2),(Wx-60,-math.pi/2)): schrank(x,y,a,k); k+=1
    for x in(-420,-140,140,420): box(46,Wb-Wf-60,5,mgr,T(x,0,Wt-46),1,1); [tube([(x-16+j*8,Wf+40,Wt-39+(j%2)*3),(x-16+j*8,Wb-40,Wt-39+(j%2)*3)],3.4,(hbl,kor,anth,BF[4],senf)[j],seg=6) for j in range(5)]
    for x in(-280,0,280): led([([Vector((x+a,b,Wt-8)) for a,b in((-7,-420),(-7,420),(7,420),(7,-420))],0,60)],(6,7,6)[(x+280)//280])
    def neon(s,size,i,K):
        c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('t',c); sc.collection.objects.link(o); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bm=bmesh.new(); u=bm.loops.layers.uv.new('tile')
        for p in me.polygons:
            f=bm.faces.new([bm.verts.new(K@me.vertices[j].co) for j in p.vertices])
            for l in f.loops: l[u].uv=(i+.5,.2)
        m2=bpy.data.meshes.new('l'); bm.to_mesh(m2); bm.free(); m2.materials.append(ledm(i)); o=bpy.data.objects.new('led',m2); sc.collection.objects.link(o); G['led'].append(o)
    neon('KORKI NET',110,11,T(0,Wb-118,238,rx=math.pi/2)); neon('24/7 ONLINE',80,1,T(0,Wf+118,240,rx=math.pi/2,rz=math.pi)); [box(640,6,120,schw,T(0,(Wb-112) if s else (Wf+112),238),3,1) for s in(0,1)]
log('Raum')
# ===== Licht =====
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
def sonne(v,k,c,a): l=bpy.data.lights.new('s','SUN'); l.energy=k; l.color=c; l.angle=a; so=bpy.data.objects.new('s',l); so.rotation_euler=Vector(v).normalized().to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(so)
if SRV:
    bg.inputs[0].default_value=(.16,.26,.62,1); bg.inputs[1].default_value=.16; SO=[-60,90,260]; LI=[.55,.65,1]
    for x,y,c in((-280,60,(.2,.7,1)),(280,-60,(.55,.3,1)),(0,120,(.35,.5,1)),(0,-140,(.8,.3,.9))): l=bpy.data.lights.new('a','AREA'); l.energy=520000; l.color=c; l.size=130; o=bpy.data.objects.new('a',l); o.location=(x,y,250); sc.collection.objects.link(o)
else:
    bg.inputs[0].default_value=(.93,.97,1,1); bg.inputs[1].default_value=.72; SO=[-150,230,240]; LI=[1,.98,.94]; 
    if FRONT:     # tiefe Sonne durch die Fensterfront: die sichtbaren Pfeiler werfen das Muster, Decke und Nachbarwand halten den Rest ab
        SO=[-160,215,135]; LI=[1,.93,.80]; bg.inputs[0].default_value=(.86,.93,1,1); bg.inputs[1].default_value=.64; sonne(SO,7.2,(1,.92,.78),.014)
        cur='rahmen'; G['rahmen']=[]; gm=M('rahmen','#888888','#888888',.01,.9); box(6000,4,1500,gm,T(0,Wb,Wt+750),0); [box(2000,4,2200,gm,T(s*(Wx+1000),Wb,400),0) for s in(-1,1)]
        for o in G.pop('rahmen'): o.visible_camera=False; o.visible_diffuse=False; o.visible_glossy=False
    else: sonne(SO,3.3,(1,.975,.93),.16)
for o in HUE: o.visible_shadow=o in FEN; o.visible_diffuse=not(o is (dec if not SRV else None))
for o in G['aussen']+G['glas']: o.visible_shadow=False; o.visible_diffuse=False
if not SRV:
    for o in G['led']: o.visible_shadow=False; o.visible_diffuse=False
    for o in G['raum']:
        c=o.data
        if o not in FEN and len(c.vertices) and min(v.co.z for v in c.vertices)>TH+240: o.visible_shadow=False; o.visible_diffuse=False
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4; sc.cycles.use_adaptive_sampling=True
THEMA=dict(fenster=dict(y=Wb,x0=-Wx,abstand=210,pfeiler=60) if not SRV and FRONT else None,sonne=SO,licht=LI,rows=ROWS,reihen=RG,belaege=[n for n,_ in STR],tische=[n for n,_ in TI],strang=G.pop('strang',None)); print('Flächen',ID,{k:(len(v),sum(len(o.data.polygons) for o in v)) for k,v in G.items()})
exec(open(BL+'buerobacken.py').read())
