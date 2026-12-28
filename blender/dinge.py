# --- weitere Gegenstände ---
pinkg=M('pinkg','#ea8b9c','#f3a3b1',1,.7); grau=M('grau','#59636c','#6b757e',.4,.45); dunkel=M('dunkel','#2b2d31','#383b40',.4,.4); grblau=M('grblau','#35576f','#426a86',.3,.5); lila=M('lila','#8a63ad','#9d77bf',.4,.4); mint=M('mint','#9fdcc6','#b7ead7',.4,.45); himb=M('himb','#d92f55','#e84a6b',.5,.25); schoko=M('schoko','#5a3019','#734023',.5,.3); rosah=M('rosah','#f7bcc9','#fcd2da',.4,.45); stahl=M('stahl','#878f95','#a9b1b6',.5,.2,(1,1,4)); messing=M('messing','#b98a38','#d9ac55',.4,.22); grafit=M('grafit','#3a3c40',rough=.3); erde=M('erde','#3f87b0','#7cb25c',.17,.35,lo=.47,hi=.53,detail=5); seite=M('seite','#d9cdb4','#fbf4e2',1,.9,(.15,.15,5),lo=.3,hi=.7); wachsl=licht_=M('birne','#fff0c2',rough=.4)
bunt=[M('bt%d'%i,c,rough=.45) for i,c in enumerate(('#e2523c','#f6c03d','#3f9ac2','#67b36a','#f08a4b','#a274c4'))]
def hexa(r,l,mat,mtx,spitze=True,farbe=None):   # Bleistift entlang z
    f=farbe or mat; o=lathe([(r,0),(r,l)],mat,mtx,6); [setattr(p,'use_smooth',False) for p in o.data.polygons]
    if spitze: lathe([(r,l),(r*.98,l),(r*.28,l+r*3)],teig,mtx,12); lathe([(r*.3,l+r*2.9),(0,l+r*3.9)],farbe or grafit,mtx,10)
    lathe([(0,-r*1.7),(r*.8,-r*1.7),(r*.92,-r*1.3),(r*.92,-r*.7)],pinkg,mtx,12); lathe([(r*1.02,-r*.75),(r*1.06,-r*.4),(r*1.02,r*.1)],messing,mtx,12)
def keys(r):
    w=r*1.86; d=r*.78; box(w,d,1.5,creme,T(0,0,.85),.6,4); box(w*.97,d*.93,.3,grau,T(0,0,1.6),.1,1)
    for j in range(5):
        x=-w*.47
        for i in range(13):
            kw=w*.94/13; 
            if j==0 and 3<i<9: x+=kw; continue
            m=bunt[4] if (i==12 and j==2) or (i==0 and j==4) else (teal if i in(0,12) else weiss); box(kw*.86,d*.155,1.1,m,T(x+kw/2,(j-2)*d*.178,2.1),.22,2); x+=kw
    box(w*.94/13*4.86,d*.155,1.1,weiss,T(-w*.47+w*.94/13*5.95,-2*d*.178,2.1),.22,2)
    tube(curve([(w*.3,d*.5,1),(w*.32,d*.62,.6),(w*.1,d*.72,.5),(-w*.2,d*.68,.5),(-w*.42,d*.78,.5)],6),.38,grau,seg=8)
def pens(r):
    lathe(curve([(0,.2),(r*.62,.2),(r*.7,.6),(r*.74,r*.8),(r*.8,r*1.5),(r*.78,r*1.56),(r*.72,r*1.5),(r*.66,r*.5)],4),grblau,None,36); lathe([(r*.752,r*.95),(r*.775,r*1.02),(r*.77,r*1.1),(r*.765,r*1.12)],creme); lathe([(r*.68,r*.7),(0,r*.7)],dunkel)
    for i in range(7): a=i*.9; hexa(r*.085,r*(1.7+((i*3)%5)*.12),bunt[i%6],T(math.cos(a)*r*.34,math.sin(a)*r*.34,r*.75,ry=.17*math.cos(a),rx=-.17*math.sin(a)),True,bunt[i%6])
    X1=T(0,-r*.3,r*.7,rx=.1,rz=.3); box(r*.3,.25,r*2.4,gelb,X1@T(0,0,r*1.2),.06,1); [box(r*(.12 if k%2 else .08),.3,.09,tinte,X1@T(r*.09,0,r*(.9+k*.12)),0) for k in range(12)]
def calc(r):
    X1=T(0,0,0,rx=.06); box(r*1.25,r*1.75,1.7,grau,X1@T(0,0,1),.6,4); box(r*1.02,r*.38,.5,M('lcd','#a8c79a','#b9d6aa',.3,.15),X1@T(0,r*.58,1.8),.2,2); text('8024',r*.3,dunkel,X1@T(r*.12,r*.58,2.07),.02)
    for j in range(5):
        for i in range(4): box(r*.21,r*.19,.9,bunt[4] if i==3 else (bunt[0] if (i,j)==(0,0) else weiss),X1@T((i-1.5)*r*.265,r*(.22-j*.24),2.0),.2,2)
def notes(r):
    for i,(m,n) in enumerate(((gelb,1.6),(rosa,1.2),(mint,1.3))): z=[0,1.6,2.8][i]; box(r*1.35,r*1.35,n,m,T((R()-.5)*r*.12,(R()-.5)*r*.12,z+n/2,rz=i*.17-.1),.06,1)
    bm=bmesh.new(); rows=[[bm.verts.new(((u/6-.5)*r*1.35,(v/8-.5)*r*1.35,4.14+max(0,.45-v/8)**2*r*1.5)) for u in range(7)] for v in range(9)]
    for v in range(8):
        for u in range(6): bm.faces.new((rows[v][u],rows[v][u+1],rows[v+1][u+1],rows[v+1][u]))
    bm2(bm,mint,True,T(rz=.24)).modifiers.new('s','SOLIDIFY').thickness=.08
    text('Los!',r*.42,tinte,T(0,r*.2,4.22,rz=.24),.02)
def globe(r):
    lathe(curve([(0,.2),(r*.55,.2),(r*.62,.6),(r*.5,1.4),(r*.16,2),(r*.1,3),(r*.1,r*.35)],4),holzd); c=T(0,0,r*1.22,ry=.41); sph(r*.8,erde,c,44,28); tube([(math.cos(a)*r*.93,0,math.sin(a)*r*.93) for a in[(-90+k*7.5)*math.pi/180 for k in range(25)]],r*.035,messing,c,8)
    for s in(-1,1): lathe([(0,0),(r*.05,0),(r*.05,r*.16),(0,r*.16)],messing,c@T(0,0,s*r*.8-(r*.16 if s<0 else 0)),10)
    torus(r*.803,r*.008,creme,c,48,5)
def eraser(r): X1=T(rz=.2); box(r*1.8,r*.85,r*.5,pinkg,X1@T(0,0,r*.26),r*.12,4); box(r*1.0,r*.89,r*.54,grblau,X1@T(r*.42,0,r*.27),.12,2); text('RADIX',r*.24,creme,X1@T(r*.42,0,r*.545),.02); [box(.5+R(),.3,.25,pinkg,T(-r*(.9+R()*.5),(R()-.5)*r,.15,rz=R()*3),.08,1) for _ in range(9)]
def tape(r):
    c=T(0,0,r*.92,rx=math.pi/2); lathe([(r*.52,-r*.28),(r*.9,-r*.28),(r*.92,-r*.24),(r*.92,r*.24),(r*.9,r*.28),(r*.52,r*.28),(r*.52,-r*.28)],M('klebe','#d9c183','#ecd9a2',.4,.12),c,44); lathe([(r*.46,-r*.29),(r*.53,-r*.29),(r*.53,r*.29),(r*.46,r*.29),(r*.46,-r*.29)],rot,c,40)
    strip2([[Vector((r*(.9*math.sin(a)),-r*.27,r*.92-r*.915*math.cos(a))),Vector((r*(.9*math.sin(a)),r*.27,r*.92-r*.915*math.cos(a)))] for a in(.5,.25,0)]+[[Vector((-r*.5,-r*.27,.12)),Vector((-r*.5,r*.27,.12))],[Vector((-r*1.0,-r*.27,.5)),Vector((-r*1.0,r*.27,.5))]],bpy.data.materials['klebe'])
def strip2(rows,mat):
    bm=bmesh.new(); pv=None
    for r in rows:
        c=[bm.verts.new(v) for v in r]
        if pv: [bm.faces.new((a,b,d,e)) for a,b,d,e in zip(pv,pv[1:],c[1:],c)]
        pv=c
    o=bm2(bm,mat,True); o.modifiers.new('s','SOLIDIFY').thickness=.08; return o
def lamp(r):
    lathe(curve([(0,.2),(r*.82,.2),(r*.9,.8),(r*.8,1.7),(r*.2,2.3),(0,2.4)],4),rot); p=[(0,0,2),(-r*.55,0,r*2.1),(r*.75,0,r*3.35)]
    for a,b in zip(p,p[1:]): 
        for y in(-.45,.45): tube([(a[0],y,a[2]),(b[0],y,b[2])],.3,messing,seg=8)
    for q in p[1:]: sph(.95,rot,T(*q),14,10)
    c=T(p[2][0]+r*.3,0,p[2][2]-r*.1,ry=-.5); lathe(curve([(r*.12,r*.55),(r*.3,r*.5),(r*.36,r*.2),(r*.75,-r*.45),(r*.72,-r*.45),(r*.32,r*.15)],4),rot,c,32); sph(r*.27,licht_,c@T(0,0,-r*.12),16,12); LAMPEN.append((X@c@T(0,0,-r*.5)).translation)
LAMPEN=[]
def books(r):
    z=0
    for i,(m,t) in enumerate(((bunt[0],r*.34),(gelb,r*.28),(grblau,r*.38),(mint,r*.2))):
        w=r*(1.72-i*.09); d=r*(1.24-i*.05); c=T(0,0,z,rz=[.15,-.1,.32,.05][i]); box(w,d,.28,m,c@T(0,0,.14),.1,1); box(w,d,.28,m,c@T(0,0,t-.14),.1,1); box(w*.94,d*.93,t-.5,seite,c@T(w*.02,0,t/2),.05,1); o=lathe([(t/2,-w/2),(t/2,w/2)],m,c@T(0,-d/2+.05,t/2,ry=math.pi/2,s=(1,.5,1)),16); z+=t
def ball(r):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=r*.85)
    for v in bm.verts: n=v.co.normalized(); v.co*=1+.32*(abs(noise.noise(n*2.1))-.25)+.18*abs(noise.noise(n*5+Vector((3,1,2))))
    bm2(bm,papier,False,T(0,0,r*.78))
def cactus(r):
    lathe(curve([(0,0),(r*.5,0),(r*.56,.3),(r*.74,r*.9)],3)+[(r*.84,r*.9),(r*.84,r*1.12),(r*.72,r*1.12),(r*.7,r*.98),(0,r*.98)],M('terr','#b9613c','#cf7b52',.6,.8),None,30); lathe([(r*.65,r*.45),(r*.675,r*.5),(r*.68,r*.62)],creme)
    def kak(h,q,m): lathe([(q*math.sin(math.pi*min(1,t*1.02)**.8*.98+.05)**.55,h*t) for t in[k/14 for k in range(15)]],gruen,m,40,.09,10); [sph(.12,papier,m@T(math.cos(a)*q*.98,math.sin(a)*q*.98,h*z),5,4) for z in(.25,.45,.65,.8) for a in[k*.628 for k in range(10)]]
    kak(r*2.1,r*.46,T(0,0,r*.9)); kak(r*.9,r*.22,T(r*.35,0,r*1.75,ry=.75)); [sph(r*.12,himb,T(math.cos(k*1.05)*r*.12,math.sin(k*1.05)*r*.12,r*3.0,s=(1,1,.7)),8,6) for k in range(6)]
# Werkbank
def can(r):
    h=r*1.75; lathe([(0,0),(r*.86,0),(r*.9,.2),(r*.9,.5),(r*.86,.7),(r*.86,h-.8),(r*.9,h-.6),(r*.9,h-.1),(r*.84,h),(r*.8,h-.3),(r*.74,h-.7)],stahl,None,48); m=bunt[int(R()*4)]; lathe([(r*.868,h*.16),(r*.875,h*.18),(r*.875,h*.78),(r*.868,h*.8)],m,None,48); lathe([(r*.78,h-.9),(0,h-.9)],m)
    for k in range(3): 
        for j,c in enumerate('LACK'): a=k*2.094+(j-1.5)*.24; text(c,r*.42,weiss,T(math.cos(a)*r*.885,math.sin(a)*r*.885,h*.47,rx=math.pi/2,rz=a+math.pi/2),.04)
    for i in range(6): a=R()*1.6; l=h*(.12+R()*.22); tube([(math.cos(a)*r*.9,math.sin(a)*r*.9,h-.2),(math.cos(a)*r*.93,math.sin(a)*r*.93,h-.6),(math.cos(a)*r*.92,math.sin(a)*r*.92,h-l)],[.5,.42,.55],m,seg=8)
    tube([(math.cos(a)*r*.92,-.4-math.sin(a)*r*.75,h*.86-math.sin(a)*r*.62) for a in[k/14*math.pi for k in range(15)]],r*.028,stahl,seg=7)
def nut(r):
    bm=bmesh.new(); n=36; h=r*.72; rows=[]
    prof=[(.5,0),(1,.0),(1,1),(.5,1)]
    for j,(q,z) in enumerate(((.52,.12),(.6,0),(.90,0),(1,.14),(1,.86),(.90,1),(.6,1),(.52,.88))):
        rows.append([]); 
        for k in range(n): a=k/n*2*math.pi; hx=math.cos(math.pi/6)/math.cos((a%(math.pi/3))-math.pi/6); f=(hx if q>.85 else 1); rows[-1].append(bm.verts.new((math.cos(a)*r*q*f*.98,math.sin(a)*r*q*f*.98,z*h)))
    for a,b in zip(rows,rows[1:]+rows[:1]):
        for k in range(n): bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=bm2(bm,stahl,False); 
    tube([(math.cos(a)*r*.5,math.sin(a)*r*.5,h*a/18.8) for a in[k*.5 for k in range(38)]],r*.035,grau,seg=5)
def screw(r):
    lathe([(0,0),(r*.86,0),(r*.92,r*.08),(r*.92,r*.42),(r*.8,r*.52),(r*.42,r*.54)],stahl,None,6); lathe([(r*.4,r*.5),(r*.4,r*3.1),(r*.3,r*3.35),(0,r*3.4)],stahl,None,24); tube([(math.cos(a)*r*.43,math.sin(a)*r*.43,r*.95+a*r*.036) for a in[k*.45 for k in range(136)]],r*.075,stahl,seg=6)
def hammer(r):
    X1=T(rz=.4); tube(curve([(0,-r*1.0,1.6),(0,-r*.3,1.7),(0,r*.5,1.8)],6),[1.45,1.5,1.4,1.3,1.2,1.1,1.05,1,1,1.05,1.05,1.05,1.05],holz,X1,14); tube([(0,-r*1.02,1.6),(0,-r*.55,1.66)],1.62,rot,X1,14)
    X2=X1@T(0,r*.62,2.1); box(r*.5,r*.26,r*.3,grau,X2,.5,3); lathe(curve([(r*.12,0),(r*.13,r*.2),(r*.2,r*.28),(r*.21,r*.42),(r*.18,r*.46),(0,r*.46)],3),stahl,X2@T(r*.2,0,0,ry=math.pi/2),24); bm=bmesh.new(); v=[bm.verts.new(c) for c in((-r*.24,-r*.12,-r*.13),(-r*.24,r*.12,-r*.13),(-r*.24,r*.12,r*.13),(-r*.24,-r*.12,r*.13),(-r*.72,-r*.14,-r*.28),(-r*.72,r*.14,-r*.28),(-r*.72,r*.14,-r*.24),(-r*.72,-r*.14,-r*.24))]
    [bm.faces.new([v[k] for k in f]) for f in((0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,7,6,5))]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm2(bm,stahl,False,X2)
def spool(r):
    h=r*1.7; m=bunt[int(R()*6)]; lathe(curve([(0,0),(r*.88,0),(r*.92,.3),(r*.88,h*.1),(r*.5,h*.16)],3),holzh,None,36); lathe(curve([(r*.5,h*.84),(r*.88,h*.9),(r*.92,h*.97),(r*.85,h),(r*.2,h),(r*.18,h*.9),(0,h*.9)],3),holzh,None,36); n=15; lathe([(r*(.68+.045*math.sin(k*math.pi)**2+(.05 if k%2 else 0)),h*(.13+.74*k/(n*2))) for k in range(n*2+1)],m,None,36); tube(curve([(r*.7,0,h*.3),(r*1.0,r*.2,.5),(r*1.2,-r*.3,.25),(r*.9,-r*.9,.25),(r*1.3,-r*1.1,.25)],5),.24,m,seg=6)
def measure(r):
    box(r*1.35,r*.85,r*1.25,gelb,T(0,0,r*.64),r*.22,4); lathe([(r*.42,0),(r*.44,.1),(r*.4,.3),(0,.3)],dunkel,T(0,-r*.43,r*.66,rx=math.pi/2),30); text('5m',r*.32,creme,T(0,-r*.43-.36,r*.66,rx=math.pi/2),.03); box(r*.9,r*.5,.18,creme,T(r*1.05,0,.35),.03,1); [box(.12,r*(.3 if k%5==0 else .16),.06,tinte,T(r*.68+k*r*.08,-r*.12,.46),0) for k in range(10)]; box(.3,r*.52,.8,stahl,T(r*1.5,0,.4),.08,1); box(r*.3,r*.5,r*.18,dunkel,T(r*.35,0,r*1.3),.3,3)
def blocks(r):
    for x,y,z,s,a,m in((-.38,-.22,0,.78,.2,holzh),(.42,.12,0,.72,-.3,teig),(-.05,.5,0,.55,.6,holz),(0,-.05,1,.7,.5,holzh)): q=r*s; h=r*.62; box(q,q*.8,h,m,T(x*r,y*r,h/2+z*r*.64,rz=a),.25,2)
def glue(r):
    lathe(curve([(0,.1),(r*.7,.1),(r*.78,.5),(r*.78,r*1.6),(r*.66,r*1.9),(r*.34,r*2.1),(r*.34,r*2.25)],4),weiss,None,32); lathe([(r*.785,r*.45),(r*.8,r*.5),(r*.8,r*1.3),(r*.785,r*1.35)],bunt[2]); lathe(curve([(r*.42,r*2.2),(r*.42,r*2.45),(r*.2,r*2.8),(r*.1,r*3.4),(0,r*3.45)],4),bunt[1],None,24)
    for k in range(3):
        for j,c in enumerate('LEIM'): a=k*2.094+(j-1.5)*.26; text(c,r*.42,weiss,T(math.cos(a)*r*.81,math.sin(a)*r*.81,r*.9,rx=math.pi/2,rz=a+math.pi/2),.03)
def brushes(r):
    h=r*1.5; lathe([(0,.1),(r*.74,.1),(r*.78,.4),(r*.78,h),(r*.72,h),(r*.7,h*.3)],stahl,None,36); lathe([(r*.787,h*.25),(r*.795,h*.3),(r*.795,h*.7),(r*.787,h*.74)],creme)
    for i in range(6): a=i*1.05; c=T(math.cos(a)*r*.36,math.sin(a)*r*.36,h*.3,ry=.2*math.cos(a),rx=-.2*math.sin(a)); l=r*(1.6+(i*2%5)*.12); lathe(curve([(.3,0),(r*.07,l*.6),(r*.1,l)],4),holz,c,12); lathe([(r*.105,l),(r*.13,l+r*.05),(r*.12,l+r*.35)],stahl,c,14); lathe(curve([(r*.12,l+r*.35),(r*.17,l+r*.6),(r*.12,l+r*.85),(0,l+r*1.05)],3),bunt[i%6],c,14)
# Geburtstagstafel
def cake(r):
    lathe(curve([(0,.3),(r*.7,.3),(r*.98,1),(r*1.02,1.6),(r*.98,1.7),(0,1.3)],3),weiss,None,60); z=1.4
    for n,(w,h,m,g) in enumerate(((.88,11.5,rosah,weiss),(.64,10.5,creme,himb),(.41,9.5,mint,weiss))):
        q=r*w; lathe(curve([(q*.99,z),(q,z+1),(q,z+h-1.4),(q*.985,z+h-.4),(q*.94,z+h),(0,z+h)],4),m,None,72); k=int(w*26); 
        for i in range(k):
            a=i/k*6.2832; c=T(math.cos(a)*q,math.sin(a)*q,z+.9,rz=a); sph(1.55,g,c,12,9)
            tube([(math.cos(a+t*6.2832/k)*q*1.005,math.sin(a+t*6.2832/k)*q*1.005,z+h-1.6-2.6*math.sin(t*math.pi)) for t in[j/6 for j in range(7)]],.42,g,seg=6); 
            d=T(math.cos(a)*q*.9,math.sin(a)*q*.9,z+h,rz=a); lathe(curve([(1.5,0),(1.6,.5),(1.0,1.3),(0,2.2)],3),g,d,12,.1,6)
            if i%2==0 and n<2: sph(1.25,himb if g is weiss else weiss,d@T(0,0,2.6),12,9)
        for i in range(int(w*46)): a=R()*6.28; e=q*(.45+R()*.4) if n<2 else q*R()*.7; box(1.1,.34,.34,bunt[i%6],T(math.cos(a)*e,math.sin(a)*e,z+h+.15,rz=R()*3),.1,1)
        z+=h
    for i in range(7): a=i*1.0472; e=0 if i==6 else r*.25; x,y=math.cos(a)*e,math.sin(a)*e; heli([(x,y,z),(x,y,z+6.5)],.62,(bunt[i%6],weiss),1.1); tube([(x,y,z+6.4),(x,y,z+7.3)],.09,tinte,seg=5); lathe(curve([(0,0),(.55,.6),(.6,1.1),(.25,2.1),(0,2.9)],4),flamme,T(x,y,z+7),14)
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
def gift(r):
    m,b=((bunt[2],weiss),(lila,gelb),(bunt[0],creme),(mint,himb))[int(R()*4)]; w=r*1.32; h=r*1.05; X1=T(rz=R()); box(w,w,h,m,X1@T(0,0,h/2),.3,3); box(w*1.07,w*1.07,h*.2,m,X1@T(0,0,h*.96),.3,3); box(w*.17,w*1.03,h*1.0,b,X1@T(0,0,h*.5),.1,1); box(w*1.03,w*.17,h*1.0,b,X1@T(0,0,h*.5),.1,1); box(w*.18,w*1.1,h*.22,b,X1@T(0,0,h*.96),.1,1); box(w*1.1,w*.18,h*.22,b,X1@T(0,0,h*.96),.1,1)
    for k in range(6): a=k*1.047; tube(curve([(0,0,h*1.07),(math.cos(a)*r*.32,math.sin(a)*r*.32,h*1.07+r*.34),(math.cos(a)*r*.6,math.sin(a)*r*.6,h*1.07+r*.22),(math.cos(a)*r*.36,math.sin(a)*r*.36,h*1.07+r*.03),(0,0,h*1.07)],4),[r*.05,r*.08,r*.1,r*.11,r*.12,r*.12,r*.11,r*.11,r*.1,r*.1,r*.09,r*.09,r*.08,r*.07,r*.06,r*.05,r*.05],b,X1,8)
    sph(r*.13,b,X1@T(0,0,h*1.07+r*.12),12,8)
def cupcake(r):
    m=(lila,bunt[2],bunt[4])[int(R()*3)]; h=r*.85; lathe([(0,.1),(r*.58,.1),(r*.86,h)],m,None,72,.035,18); lathe(curve([(r*.88,h*.97),(r*.95,h*1.08),(r*.85,h*1.2),(0,h*1.25)],3),pan,None,32); g=(rosah,creme,mint)[int(R()*3)]
    pts=[];rad=[]
    for k in range(66): t=k/65; a=t*6.28*3.1; q=r*.74*(1-t)**.85; pts.append((math.cos(a)*q,math.sin(a)*q,h*1.22+r*1.0*t)); rad.append(r*(.27-.17*t))
    tube(pts,rad,g,seg=12); lathe([(0,0),(r*.6,0),(r*.12,r*.9)],g,T(0,0,h*1.2),20); sph(r*.19,himb,T(0,0,h*1.22+r*1.17),16,12); tube(curve([(0,0,h*1.22+r*1.32),(r*.05,0,h*1.22+r*1.5),(r*.2,0,h*1.22+r*1.62)],4),.12,gruend,seg=6)
    for i in range(16): a=R()*6.28; t=R()*.6; q=r*(.95-.7*t); box(.9,.28,.28,bunt[i%6],T(math.cos(a)*q,math.sin(a)*q,h*1.3+r*t*.9,rz=R()*3,ry=R()),.1,1)
def macaron(r):
    m=(mint,gelb,rosah,lila)[int(R()*4)]; 
    def one(M1): 
        for s in(0,1): c=M1@T(0,0,r*.38 if s==0 else r*.52)@(T(rx=math.pi) if s==0 else T()); lathe(curve([(r*.86,0),(r*.9,r*.07),(r*.84,r*.13)],3),m,c,40,.018,20); lathe(curve([(r*.85,r*.12),(r*.8,r*.24),(r*.5,r*.35),(0,r*.38)],4),m,c,36)
        lathe(curve([(r*.7,r*.36),(r*.82,r*.45),(r*.7,r*.54)],3),creme,M1,32)
    one(T()); 
def lolly(r):
    tube([(0,0,0),(0,0,r*3)],r*.09,weiss,seg=10); c=T(0,0,r*4.0,rx=math.pi/2); f=(himb,bunt[2],bunt[4])[int(R()*3)]
    for k in range(2):
        pts=[];
        for j in range(74): t=j/73; a=t*6.28*2.6+k*math.pi; q=r*(1.12*t+.04); pts.append((math.cos(a)*q,math.sin(a)*q,0))
        tube(pts,r*.135,(f,weiss)[k],c,9)
    lathe([(0,-r*.09),(r*1.1,-r*.09),(r*1.1,r*.09),(0,r*.09)],rosah,c,36); [sph(r*.2,gelb,T(s*r*.2,0,r*2.75,s=(1.2,.5,.8)),12,8) for s in(-1,1)]
def balloon(r):
    for k,(dx,dy,h) in enumerate(((0,0,r*7.2),(r*1.7,r*.6,r*6.0),(-r*1.3,-r*.9,r*5.6))): m=bunt[(k*2+int(R()*6))%6]; q=r*1.25; lathe(curve([(0,-q*1.32),(q*.34,-q*1.1),(q*.86,-q*.3),(q*.98,q*.3),(q*.7,q*.9),(0,q*1.16)],5),M('ba'+m.name,'#fff') if 0 else m,T(dx,dy,h),30); lathe([(q*.02,-q*1.3),(q*.13,-q*1.46),(0,-q*1.4)],m,T(dx,dy,h),10); tube(curve([(0,0,r*.8),(dx*.5,dy*.5,h*.45),(dx,dy,h-q*1.4)],5),.11,weiss,seg=5)
    lathe(curve([(0,.1),(r*.7,.1),(r*.78,.5),(r*.6,r*.7),(r*.2,r*.95),(0,r*.95)],4),gelb,None,24,.03,8)
def icecream(r):
    lathe(curve([(0,.2),(r*.5,.2),(r*.52,.5),(r*.14,r*.25),(r*.14,r*.6),(r*.55,r*.85),(r*.9,r*1.45),(r*.92,r*1.5),(r*.84,r*1.45),(r*.5,r*.95)],4),mint,None,36)
    for m,x,y,z in((creme,-.36,-.2,1.62),(rosah,.36,-.16,1.62),(schoko,0,.36,1.62),(creme,0,0,2.1)): sph(r*.46,m,T(x*r,y*r,z*r),24,16,r*.05,1.2); lathe([(r*.4,-.1),(r*.5,-r*.08),(r*.42,-r*.2)],m,T(x*r,y*r,z*r-r*.1),24,.06,9)
    lathe(curve([(0,r*.5),(r*.3,r*.42),(r*.47,r*.12),(r*.46,-.1)],3),schoko,T(0,0,r*2.1),36,.12,5); sph(r*.15,himb,T(0,0,r*2.68),14,10); heli([(r*.3,-r*.25,r*1.9),(r*.62,-r*.5,r*3.1)],r*.09,(teig,schoko),.9,12); box(r*.5,.35,r*.8,pan,T(-r*.45,r*.1,r*2.35,ry=-.35),.1,1)
def candy(r): m=(himb,bunt[2],bunt[1],lila)[int(R()*4)]; sph(r*.62,m,T(0,0,r*.62,s=(1.1,1,1)),24,16); [torus(r*.6*c,r*.05,weiss,T(x*r,0,r*.62,ry=math.pi/2),30,8) for x,c in((-.25,.95),(0,1.03),(.25,.95))]; [lathe([(r*.08,0),(r*.4,r*.45),(r*.46,r*.55),(r*.38,r*.52),(r*.05,r*.1)],m,T(s*r*.62,0,r*.62,ry=s*math.pi/2),40,.12,8) for s in(-1,1)]
MK.update(keys=keys,pens=pens,calc=calc,notes=notes,globe=globe,eraser=eraser,tape=tape,lamp=lamp,books=books,ball=ball,cactus=cactus,can=can,nut=nut,screw=screw,hammer=hammer,spool=spool,measure=measure,blocks=blocks,glue=glue,brushes=brushes,cake=cake,gift=gift,cupcake=cupcake,macaron=macaron,lolly=lolly,balloon=balloon,icecream=icecream,candy=candy)
