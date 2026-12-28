ID=globals().get('ID') or sys.argv[1]
import re
BL='/home/claude/kart/bl/'; exec(open(BL+'basis.py').read()); exec(open(BL+'dinge.py').read())
alt=open(BL+'_raum_alt.txt').read(); ganz=open(BL+'szene.py').read()
def teil(a,b=None,t=alt): i=t.index(a); return t[i:t.index(b,i) if b else len(t)]
# ===== Themen =====
if ID=='schreibtisch':
    M('wand','#4f7280','#5b7f8c',.012,.9); M('wandg','#c99a68','#d8ae7e',.012,.9); M('diele','#7d5231','#a06d42',.05,.5,(1,.12,1)); M('rahm','#e9dcc2','#f4ead4',.05,.4); M('vorh','#c9793f','#dd9150',.03,.9); M('decke','#ddd2bd','#e8dec9',.02,.9)
    BED=M('stapel','#c9b893','#fbf3dd',1.1,.9,(.02,.02,1),lo=.42,hi=.58); PF=M('pfeiler','#c7803f','#dda05c',.5,.5); BR=40; TIEF=7; KANTE=M('tkante','#8a5830','#b07a48',.2,.45,(.12,.12,1))
    LI=dict(sonne=[-215,200,165],licht=[1,.72,.44],kraft=7.2,winkel=.03,himmel=(.55,.68,1),fuell=.46)
elif ID=='werkbank':
    M('wand','#b7a68a','#c9b99c',.012,.9); M('wandg','#8c5a42','#a66f52',.05,.9,(1,1,2.2)); M('diele','#8f8a83','#a7a29a',.02,.85); M('rahm','#5d6d63','#6d7d72',.05,.5); M('vorh','#a89468','#bba878',.03,.9); M('decke','#a98a64','#bb9c74',.03,.9)
    BED=M('stapel','#a8713f','#e3bd85',1.0,.8,(.015,.015,1),lo=.44,hi=.56); PF=stahl; BR=40; TIEF=12; KANTE=M('tkante','#6e4728','#94673e',.2,.6,(.12,.12,1))
    LI=dict(sonne=[-175,210,215],licht=[1,.82,.58],kraft=7.6,winkel=.028,himmel=(.70,.82,1),fuell=.42)
else:
    M('wand','#f3b8bd','#f8c9cc',.012,.9); M('wandg','#a9d9d3','#b9e3dd',.012,.9); M('diele','#c79a68','#ddb584',.05,.5,(1,.12,1)); M('rahm','#fffaf2','#ffffff',.05,.4); M('vorh','#fff0d8','#fffaf0',.03,.9); M('decke','#fff3e6','#fffaf2',.02,.9); M('hang','#63bdb5','#8ad4cc',.12,.95,(1,1,.02))
    BED=M('stapel','#c98d4e','#fbe6bb',.62,.85,(.012,.012,1),lo=.46,hi=.54,detail=1); PF=None; BR=32; TIEF=0; KANTE=None
    LI=dict(sonne=[-190,200,225],licht=[1,.86,.68],kraft=6.6,winkel=.034,himmel=(.86,.88,1),fuell=.56)
THEMA=dict(sonne=LI['sonne'],licht=LI['licht'])
cur='atlas'
for i,p in enumerate(D['PROPS']): X=T(p[1],-p[2],0,rz=(i*1.7)%6.28); MK[p[0]](p[3])
X=Matrix()
# ===== Strecke =====
P=D['pts']; q=lambda i:P[int(i)%N]
def at(i,s,dy=0): p=q(i); return Vector((p[0]+math.cos(p[3])*s, -(p[2]-math.sin(p[3])*s), p[1]+s*p[4]+dy))
gap=lambda i:q(i)[8]; bri=lambda i:q(i)[9]
cur='strasse'; bm=bmesh.new(); ut=bm.loops.layers.uv.new('tile'); ul=bm.loops.layers.uv.new('licht'); ROWS=10; per=N/round(N/20)
for r in range(ROWS):
    a0=N*r//ROWS; a1=N*(r+1)//ROWS; prev=None
    for i in range(a0,a1+1):
        c=[bm.verts.new(at(i,H*s,.05)) for s in(1,0,-1)]
        if prev and not(gap(i) and gap(i-1)):
            for k in(0,1):
                f=bm.faces.new((prev[k],prev[k+1],c[k+1],c[k]))
                for l,(s,j) in zip(f.loops,((k/2,i-1),(k/2+.5,i-1),(k/2+.5,i),(k/2,i))): l[ut].uv=(s,j/per); l[ul].uv=(.004+.992*(j-a0)/(a1-a0),(r+.03+.94*s)/ROWS)
        prev=c
o=bm2(bm,M('road','#fff',img=BL+'r_%s.png'%ID)); 
if o.data.polygons[0].normal.z<0: o.data.flip_normals()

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
STREIF,RANDR=(6.4,.45) if ID=='werkbank' else (6.8,.22)
cur='atlas'
def strip(rows,mat,smooth=False,nach=None):
    bm=bmesh.new(); pv=None
    for r in rows:
        c=[bm.verts.new(v) for v in r]
        if pv:
            for a,b,d,e in zip(pv,pv[1:],c[1:],c): bm.faces.new((a,b,d,e))
        pv=c
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=bm2(bm,mat,smooth)
    if nach is not None and o.data.polygons[len(o.data.polygons)//2].normal.dot(nach)<0: o.data.flip_normals()
    return o
def laufe(cond):   # zusammenhängende Abschnitte
    out=[];cu=[]
    for i in range(N+1):
        if cond(i): cu.append(i)
        elif cu: out.append(cu); cu=[]
    if cu: out.append(cu)
    return [c for c in out if len(c)>1]
aus=lambda i,s:(lambda v:Vector((v.x,v.y,0)))(at(i,s*H)-at(i,0))
for s in(1,-1):
    h=lambda i:q(i)[1]+s*H*q(i)[4]
    for c in laufe(lambda i:h(i)>.1 and not gap(i) and not bri(i)): strip([(at(i,s*H,.03),at(i,s*(H+.25),-.3),Vector((*at(i,s*(H+.25)).xy,h(i)*.5)),Vector((*at(i,s*(H+.25)).xy,0))) for i in c],BED,nach=aus(c[len(c)//2],s))
    for c in laufe(lambda i:bri(i) and not gap(i)): c=[c[0]-1]+c+[c[-1]+1]; strip([(at(i,s*H,.03),at(i,s*(H+.25),-.3),at(i,s*(H+.25),-1.1)) for i in c],BED,nach=aus(c[len(c)//2],s))
    for c in laufe(lambda i:q(i)[6 if s>0 else 7] and not gap(i)):
        if len(c)<4: continue
        L=[at(i,s*(H+.15),.78) for i in c]
        if ID=='schreibtisch':   # Buntstifte, Ende an Ende
            k=0; j=0
            while k<len(L)-3:
                w=L[k:min(len(L),k+27)]; m=bunt[j%6]; tube(w[1:-2] if len(w)>6 else w,.8,m,None,6); lathe([(.78,0),(.24,2.0)],teig,Matrix.Translation(w[-3] if len(w)>6 else w[-1])@(w[-1]-w[-2]).to_track_quat('Z','Y').to_matrix().to_4x4(),6); lathe([(.25,1.95),(0,2.6)],m,Matrix.Translation(w[-3] if len(w)>6 else w[-1])@(w[-1]-w[-2]).to_track_quat('Z','Y').to_matrix().to_4x4(),6); tube(w[0:2],.86,messing,None,10); k+=26; j+=1
        elif ID=='werkbank': rand(L,.8); [sph(.78,dunkel,Matrix.Translation(e),14,9) for e in(L[0],L[-1])]; [torus(.95,.2,stahl,Matrix.Translation(L[k])@(L[k+1]-L[k]).to_track_quat('Z','Y').to_matrix().to_4x4(),12,6) for k in range(4,len(L)-2,22)]
        else: (rand(L,.84),[sph(.82,himb,Matrix.Translation(e),14,9) for e in(L[0],L[-1])])
bau_rand()
for c in laufe(lambda i:bri(i) and not gap(i)): c=[c[0]-1]+c+[c[-1]+1]; strip([(at(i,H+.25,-1.1),at(i,-H-.25,-1.1)) for i in c],BED,nach=Vector((0,0,-1)))
for i in range(N):   # Stirnseiten: Brückenkopf und Lücke
    for a,b,rich in((i,i+1,1),(i+1,i,-1)):
        if (bri(b) and not bri(a) and not gap(a)) or (gap(b) and not gap(a)):
            t=(at(b,0)-at(a,0)); lo=[Vector((*at(a,s*(H+.2)).xy,0 if not bri(a) else at(a,s*H).z-1.1)) for s in(1,-1)]; strip([(at(a,H+.2,-.02),lo[0]),(at(a,0,-.02),(lo[0]+lo[1])/2),(at(a,-H-.2,-.02),lo[1])],BED,nach=t)
for i in range(0,N,15):   # Pfeiler
    if bri(i) and not gap(i):
        for s in(1,-1):
            b=at(i,s*(H+1.5)); 
            if all((p[0]-b.x)**2+(p[2]+b.y)**2>(H+1.4)**2 or p[1]>q(i)[1]-4 for p in P):
                z=at(i,s*H).z+.2
                if ID=='torte': heli([(b.x,b.y,0),(b.x,b.y,z)],1.05,(rosah,weiss),.3); sph(1.5,himb,T(b.x,b.y,z+.6),16,10)
                elif ID=='werkbank': tube([(b.x,b.y,0),(b.x,b.y,z)],.8,stahl,seg=14); lathe([(0,0),(1.7,0),(1.7,1),(0,1)],stahl,T(b.x,b.y,0),6); lathe([(0,0),(1.7,0),(1.7,1),(0,1.3)],stahl,T(b.x,b.y,z-.4),6); tube([(b.x+math.cos(a)*.82,b.y+math.sin(a)*.82,1+a*.16) for a in[k*.7 for k in range(int(z*8.2))]],.14,grau,seg=4)
                else: hexa(1.0,z,bunt[(i//15)%6],T(b.x,b.y,1.5),True,bunt[(i//15)%6])
# Sprungschanzen
for rp in D['RAMPS']:
    p=q(rp['i']); X=Matrix.Translation(at(rp['i'],0,.06))@Matrix.Rotation(p[3]-math.pi/2,4,'Z')@Matrix.Rotation(-math.atan(p[5]),4,'Y')@Matrix.Rotation(math.atan(p[4]),4,'X'); L,hh,w=rp['len'],rp['h'],rp['half']; sl=math.atan(hh/L); K=T(L/2,0,hh/2,ry=-sl); LL=math.hypot(L,hh)
    if ID=='schreibtisch':   # Lineal auf Heft
        box(LL,w*2,.55,gelb,K@T(0,0,-.27),.12,2)
        for k in range(26): box(.16,2.6 if k%5==0 else 1.5,.06,tinte,K@T(-LL/2+.5+k*LL/26.5,w-(1.4 if k%5==0 else .85),.03),0)
        for k in range(5): text(str(k*5),1.3,tinte,K@T(-LL/2+.5+k*5*LL/26.5+.2,w-3.7,.03,rz=0),.01)
        for k in range(3): box(.9,4.4,.05,bunt[0],K@T(-1.6+k*2.6,-.9,.03,rz=.0),0)
        fuss=bunt[2]
    elif ID=='werkbank':
        for k in range(4): box(LL,w*.485,.7,(holzh,teig,holzh,holz)[k],K@T(0,(k-1.5)*w*.5,-.35),.14,2); [lathe([(0,0),(.32,.0),(.3,.1),(0,.16)],stahl,K@T(x,(k-1.5)*w*.5+y,0),8) for x in(-LL*.42,LL*.42) for y in(-.9,.9)]
        for k in range(3): 
            for s in(1,-1): box(3.4,.8,.06,gelb,K@T(-2.4+k*2.6,s*1.05,.03,rz=-s*.72),0)
        fuss=holz
    else:   # Waffel mit Sahne
        box(LL,w*2,.8,pan,K@T(0,0,-.42),.35,3); [box(LL*.97,.3,.3,teig,K@T(0,-w+1+k*(2*w-2)/7,.0),.1,1) for k in range(8)]; [box(.3,w*1.95,.3,teig,K@T(-LL/2+.8+k*(LL-1.6)/7,0,0),.1,1) for k in range(8)]
        for s in(1,-1): [sph(.95,(weiss,rosah)[k%2],K@T(-LL/2+.9+k*1.5,s*(w-.2),.2,s=(1,1,.8)),12,8) for k in range(int(LL/1.5))]
        fuss=teig
    bm=bmesh.new(); v=[bm.verts.new(c) for c in((1.6,-w*.84,0),(L-.5,-w*.84,0),(L-.5,w*.84,0),(1.6,w*.84,0),(L-.5,-w*.84,hh-.7),(L-.5,w*.84,hh-.7))]
    for f in((0,1,4),(3,5,2),(1,2,5,4),(0,4,5,3)): bm.faces.new([v[k] for k in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm2(bm,fuss,False)
# Startbogen
X=Matrix.Translation(at(D['START'],0))@Matrix.Rotation(q(D['START'])[3]-math.pi/2,4,'Z'); BY=H+2.4
for s in(1,-1):
    if ID=='schreibtisch': box(4,4,2.4,pinkg,T(0,s*BY,1.2),.4,3); hexa(.95,14.5,gelb if s>0 else bunt[0],T(0,s*BY,3.4))
    elif ID=='werkbank': lathe(curve([(0,0),(1.5,.2),(1.7,1),(1.25,3),(1.6,4.6),(1.5,5.6),(.7,6.2)],4),bunt[0] if s>0 else gelb,T(0,s*BY,0),12); tube([(0,s*BY,6),(0,s*BY,16.6)],.5,stahl,seg=14); box(.35,1.5,1.7,stahl,T(0,s*BY,17),.1,1)
    else: heli([(0,s*BY,0)]+[(0,s*BY,z) for z in range(1,14)]+[(0,s*BY-s*(1.9-1.9*math.cos(a)),13.4+1.9*math.sin(a)) for a in[k/12*math.pi for k in range(13)]],.75,(himb,weiss),.34); sph(1.6,mint,T(0,s*BY,.6,s=(1,1,.7)),16,10)
bw=(papier,gelb,weiss)[['schreibtisch','werkbank','torte'].index(ID)]; ban=[]
for k in range(25): t=k/24*2-1; e=0 if ID=='werkbank' else 1; ban.append((Vector((e*math.sin(t*7)*.12,t*(BY-.7),14.3-e*(1-t*t)*.7)),Vector((e*math.sin(t*7+.5)*.18,t*(BY-.7),10.8-e*(1-t*t)*.7))))
strip(ban,bw,ID!='werkbank').modifiers.new('s','SOLIDIFY').thickness=.2
for sd in(1,-1): text('START',2.7,(rot,dunkel,himb)[['schreibtisch','werkbank','torte'].index(ID)],T(-.3*sd,0,12.0 if ID!='werkbank' else 12.55,rx=math.pi/2,rz=-sd*math.pi/2),.05)
for k in range(11):
    t=(k+.5)/11*2-1; y=t*(BY-.7); z=10.8-(0 if ID=='werkbank' else (1-t*t)*.7)
    if ID=='werkbank': [box(.3,.7,1.0,dunkel,T(0,y+dy,z+.45 if dy<0 else z+3.05,rx=.5),.05,1) for dy in(-.35,.35)]
    else: bm=bmesh.new(); v=[bm.verts.new(c) for c in((0,y-.72,z),(0,y+.72,z),(0,y,z-1.6))]; bm.faces.new(v); bm2(bm,bunt[k%6],False).modifiers.new('s','SOLIDIFY').thickness=.12
X=Matrix()
# ===== Kleinkram =====
free=lambda x,y,d:abs(x)<TX-d and abs(y)<TZ-d and all((p[0]-x)**2+(p[2]+y)**2>(H+d)**2 for p in P[::3]) and all((p[1]-x)**2+(p[2]+y)**2>(p[3]+d)**2 for p in D['PROPS'])
def scat(n,d,f):
    c=0;t=0
    while c<n and t<n*40:
        t+=1; x=(R()*2-1)*(TX-3); y=(R()*2-1)*(TZ-3)
        if free(x,y,d): f(x,y); c+=1
def gerade(x,y,a,l): return all(free(x+math.cos(a)*t,y+math.sin(a)*t,2) for t in range(0,int(l)+3,2))
def liegt(n,l,f):
    c=0
    for _ in range(4000):
        x=(R()*2-1)*(TX-4); y=(R()*2-1)*(TZ-4); a=R()*6.28
        if gerade(x,y,a,l): f(x,y,a); c+=1
        if c>=n: break
if ID=='schreibtisch':
    def klammer(x,y): w=1.0; tube([(0,0,0),(3.0,0,0),(3.5,.5,0),(3.0,1.0,0),(.4,1.0,0),(-.1,.55,.1),(.4,.2,.18),(2.5,.2,.18),(2.8,.5,.18),(2.5,.78,.18),(.9,.78,.1)],.13,bunt[int(R()*6)] if R()<.6 else stahl,T(x,y,.16,rz=R()*6.28),6)
    def pin(x,y): m=bunt[int(R()*6)]; c=T(x,y,.75,rx=1.2,rz=R()*6); lathe(curve([(0,.0),(.75,.05),(.8,.3),(.42,.5),(.38,1.3),(.62,1.6),(.6,1.85),(0,1.9)],3),m,c,16); tube([(0,0,0),(0,0,-1.5)],.08,stahl,c,6)
    scat(44,2.4,klammer); scat(26,2,pin); scat(90,1,lambda x,y:box(.3+R()*.6,.25,.2,pinkg,T(x,y,.12,rz=R()*3),.06,1)); scat(40,1.4,lambda x,y:tube([(math.cos(a)*(.5+a*.05),math.sin(a)*(.5+a*.05),.3+a*.05) for a in[k*.5 for k in range(9)]],.16,[teig,holzh][int(R()*2)],T(x,y,0,rz=R()*6),4))
    liegt(9,17,lambda x,y,a:hexa(.8,14,bunt[int(R()*6)],T(x,y,.78,ry=math.pi/2,rz=0)@Matrix() if 0 else T(x,y,.78,rz=a)@T(ry=math.pi/2),True,None)); scat(5,5,lambda x,y:box(6,6,.35,(gelb,rosa,mint)[int(R()*3)],T(x,y,.18,rz=R()*3),.05,1))
elif ID=='werkbank':
    def sch(x,y): c=T(x,y,.5,rz=R()*6)@T(ry=math.pi/2); lathe([(0,-.1),(.62,0),(.62,.35),(.28,.5),(.26,2.6),(0,3.1)],[messing,stahl][int(R()*2)],c,12); tube([(math.cos(a)*.28,math.sin(a)*.28,.7+a*.05) for a in[k*.8 for k in range(46)]],.07,grau,c,4)
    def mutter(x,y): o=lathe([(.45,0),(1,0),(1,.75),(.45,.75),(.45,0)],[messing,stahl][int(R()*2)],T(x,y,.02,rz=R()*3),6)
    scat(52,2,sch); scat(34,1.6,mutter); scat(26,1.4,lambda x,y:torus(.8,.22,stahl,T(x,y,.12,s=(1,1,.4)),16,6)); scat(190,.8,lambda x,y:sph(.12+R()*.24,[teig,holzh,holz][int(R()*3)],T(x,y,.1),5,4)); scat(36,1.6,lambda x,y:tube([(math.cos(a)*.75,math.sin(a)*.75,.4+a*.16) for a in[k*.5 for k in range(16)]],[.26]*16,holzh,T(x,y,.1,rx=1.3,rz=R()*6),4))
    def sdr(x,y,a): c=T(x,y,1.2,rz=a)@T(ry=math.pi/2); lathe(curve([(0,0),(1.0,.2),(1.15,1),(.85,2.6),(1.1,4.2),(.9,5.2),(.45,5.6)],4),bunt[int(R()*6)],c,10); tube([(0,0,5.4),(0,0,14)],.32,stahl,c,10); box(.9,.2,1.2,stahl,c@T(0,0,14.3),.05,1)
    liegt(6,17,sdr); liegt(5,19,lambda x,y,a:hexa(.8,15,bunt[1],T(x,y,.78,rz=a)@T(ry=math.pi/2),True,None))
else:
    scat(300,.8,lambda x,y:lathe([(0,0),(.42,0),(.42,.07),(0,.07)],bunt[int(R()*6)],T(x,y,.05+R()*.1,rx=(R()-.5)*.4),8)); scat(120,.8,lambda x,y:box(1.3,.3,.3,bunt[int(R()*6)],T(x,y,.16,rz=R()*3),.12,1)); scat(26,2,lambda x,y:sph(1.0,bunt[int(R()*6)],T(x,y,.6,s=(1,1,.62)),16,10)); scat(16,2.6,lambda x,y:candy(1.7) if 0 else sph(.9,himb,T(x,y,.85),14,10))
    def schl(x,y,a): m=bunt[int(R()*6)]; strip2([[Vector((k*.55,math.sin(k*.9)*.0-.45,.9+math.sin(k*.9)*.75)),Vector((k*.55,.45,.9+math.sin(k*.9)*.75))] for k in range(26)],m).data.transform(Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z'))
    liegt(12,15,schl); liegt(5,12,lambda x,y,a:(tube([(0,0,.45),(5,0,.6),(12,0,.5)],[.4,.35,.6],metall,T(x,y,0,rz=a),8),sph(2,metall,T(x,y,.6,rz=a)@T(13.4,0,0,s=(1.3,.8,.25)),18,10)))
# ===== Tischplatte =====
cur='tisch'; bm=bmesh.new(); ut=bm.loops.layers.uv.new('tile'); ul=bm.loops.layers.uv.new('licht'); f=bm.faces.new([bm.verts.new(v) for v in((-TX,-TZ,0),(TX,-TZ,0),(TX,TZ,0),(-TX,TZ,0))])
for l in f.loops: c=l.vert.co; l[ut].uv=(c.x/BR,c.y/BR); l[ul].uv=((c.x+TX)/2/TX,(c.y+TZ)/2/TZ)
bm2(bm,M('cloth','#fff',img=BL+'t_%s.png'%ID),False)
# ===== Raum =====
exec(teil('# --- Küche ---','# Küchenzeile')); exec(teil('def regal(','for z in(70,130,190)')); exec(teil('def bild(','bild(-Wx+8,-120')); exec(teil('def stuhl(','back=[]')); back=[]
if TIEF:
    box(2*TX+1.2,2*TZ+1.2,TIEF,KANTE,T(0,0,-TIEF/2-.05),.6,2)
else:
    box(2*TX-10,2*TZ-10,8,holz,T(0,0,-6),2,2); exec(teil('hang=M(').replace("(TX,-TZ)","(TX,-TZ)"))
def beine(m,d=16):
    for x in(-1,1):
        for y in(-1,1): box(d,d,170,m,T(x*(TX-26),y*(TZ-26),-95),3,2)
def sofa(x,m,k): 
    s=M('sofa',*m,.03,.95); box(330,96,60,s,T(x,Wf+62,F+45),16,5); box(340,40,96,s,T(x,Wf+34,F+92),18,5); [box(40,100,74,s,T(x+e*165,Wf+62,F+62),16,5) for e in(-1,1)]; [box(64,26,60,c,T(x-100+i*66,Wf+82,F+108,rx=-.25,rz=(i-1.5)*.14),11,4) for i,c in enumerate(k)]
if ID=='schreibtisch':
    for x in(-1,1): 
        box(96,2*TZ-24,F*-1-10,holz,T(x*(TX-60),0,(F-7)/2),4,2)
        for z in(-45,-92,-139): box(84,6,40,holzh,T(x*(TX-60),TZ-12,z),3,2); box(84,6,40,holzh,T(x*(TX-60),-TZ+12,z),3,2); [sph(4,messing,T(x*(TX-60),s*(TZ-7),z),12,8) for s in(-1,1)]
    for z in range(-150,260,62): regal(330,Wb-26,z,420,was=1 if z%4 else 0)
    for x in(114,330,546): box(8,40,F*-1+250,holzd,T(x,Wb-26,(F+250)/2),2,1)
    for z in(40,104,168): regal(Wx-24,-20,z,300,-math.pi/2,was=0)
    bk=T(Wx-8,240,70,rz=-math.pi/2); X=bk; box(210,6,150,holzd,None,3,2); box(194,4,134,kork,T(0,-2.5,0),1,1); [box(30+R()*16,1.4,30+R()*18,[gelb,rosa,mint,papier,papier][int(R()*5)],T(-76+(i%5)*38,-5,40-(i//5)*42,ry=(R()-.5)*.3),.2,1) for i in range(14)]; [sph(2.6,bunt[i%6],T(-76+(i%5)*38,-7,54-(i//5)*42),10,7) for i in range(14)]; X=Matrix()
    sofa(-250,('#7d8f5a','#8fa06a'),(gelb,creme,rot)); bild(-140,Wf+8,110,170,120,math.pi,orange,teal); bild(-340,Wf+8,120,110,140,math.pi,gelb,blau); bild(-Wx+8,-220,110,130,160,math.pi/2,rot,gelb); bild(-Wx+8,60,120,180,120,math.pi/2,gruen,orange)
    for z in range(-150,200,64): regal(300,Wf+26,z,360,math.pi,was=1)
    topf(-480,Wb-70,F,60,0); topf(470,Wf+90,F,66,1); topf(-500,-420,F,52,1)
    back+=stuhl(-20,-TZ-70,math.pi); X=T(-470,300,F); lathe(curve([(0,0),(34,0),(36,4),(6,8),(4,12)],3),messing,None,30); tube([(0,0,8),(0,0,300)],3,messing,seg=10); lathe(curve([(30,350),(56,290),(54,290),(28,348)],3),creme,None,36); sph(15,licht,T(0,0,312),14,10); X=Matrix()
elif ID=='werkbank':
    beine(holzd,26); box(2*TX-60,2*TZ-60,8,holzd,T(0,0,-140),2,1); [box(60+R()*50,50,40+R()*26,[bunt[0],bunt[2],holz,gruen][i%4],T(-TX+110+i*88,20-R()*60,-114),4,2) for i in range(5)]
    lb=M('loch','#c49a63','#d3ab75',.02,.8); X=T(320,Wb-10,110); box(450,8,250,lb,None,3,1); [sph(2.2,dunkel,T(-210+i*30,-4,-110+j*30,s=(1,.3,1)),8,5) for i in range(15) for j in range(8)]
    def haken(x,z): tube([(x,-4,z),(x,-14,z),(x,-16,z+5)],1.4,stahl,seg=6)
    for k,(x,z) in enumerate(((-185,85),(-130,85),(-80,85))): haken(x,z); tube([(x,-14,z),(x,-14,z-80)],[5,6.5],holz,seg=10); box(46,13,16,grau,T(x,-14,z+4),3,2)
    for k in range(6): x=-30+k*30; l=60+k*9; haken(x,88); box(8,4,l,stahl,T(x,-12,88-l/2),1.5,1); torus(9,3,stahl,T(x,-12,88,rx=math.pi/2),16,6); torus(9,3,stahl,T(x,-12,88-l,rx=math.pi/2),16,6)
    for k in range(7): x=-190+k*24; haken(x,-30); lathe(curve([(0,0),(5,2),(6,14),(5,26),(2.4,30)],3),bunt[k%6],T(x,-14,-62),10); tube([(x,-14,-62),(x,-14,-104)],1.7,stahl,seg=8)
    bm=bmesh.new(); v=[bm.verts.new(c) for c in((0,-12,-20),(150,-12,-52),(150,-12,-60),(0,-12,-78))]; bm.faces.new(v); bm2(bm,stahl,False).modifiers.new('s','SOLIDIFY').thickness=2; box(40,9,62,holz,T(-14,-12,-48),9,4); X=Matrix()
    for z in(-140,-80,-24): regal(330,Wb-28,z,440,was=0)
    X=T(-Wx+60,140,F); box(100,300,230,M('schrank','#b5422f','#c4513b',.03,.35),T(0,0,115),5,3); [box(6,280,38,M('schub','#c9543e','#d6614a',.03,.3),T(52,0,28+i*44),3,2) for i in range(5)]; [tube([(58,-60,32+i*44),(58,60,32+i*44)],3,stahl,seg=8) for i in range(5)]; X=Matrix(); 
    for i in range(4): X=T(-Wx+60+(i%2)*6,60+i*62,45,rz=R()); (can(26) if i%2 else brushes(24)); X=Matrix()
    for i in range(9): box(12+R()*14,7,300+R()*130,[holz,holzh,teig][i%3],T(Wx-46-(i%3)*9,-300+i*34,-20,ry=.16),1.5,1)
    for i,(x,r) in enumerate(((Wx-120,58),(Wx-120,58),(Wx-120,58))): torus(r*.72,r*.3,dunkel,T(x,220,F+18+i*34),36,12); torus(r*.42,r*.06,stahl,T(x,220,F+18+i*34),30,6)
    tor=M('tor','#8fa79a','#9db4a7',.03,.6); [box(540,8,62,tor,T(-120,Wf+8,F+34+i*66),4,2) for i in range(6)]; [box(70,4,34,M('scheibe','#dfeef0',rough=.1),T(-330+i*105,Wf+13,F+298),3,1) for i in range(5)]; tube([(-120,Wf+18,F+60),(-60,Wf+18,F+60)],4,stahl,seg=8)
    for z in(-60,20,100): regal(390,Wf+28,z,300,math.pi,was=0)
    bild(-Wx+8,-250,80,150,190,math.pi/2,bunt[1],bunt[0]); 
    for x in(-110,110): tube([(x,0,Wt),(x,0,262)],1,dunkel,seg=6); lathe(curve([(5,30),(12,28),(40,4),(44,0),(41,0),(36,5),(8,25)],4),gruend,T(x,0,232),32); sph(11,licht,T(x,0,238),14,10)
    def hocker(x,y): X0=T(x,y,F); lathe([(0,118),(44,118),(47,122),(47,128),(42,132),(0,132)],holz,X0,30); [tube([(math.cos(a)*50,math.sin(a)*50,0),(math.cos(a)*32,math.sin(a)*32,120)],4.5,holzd,X0,8) for a in(.8,2.37,3.94,5.5)]; torus(42,2.6,holzd,X0@T(0,0,50),28,6)
    hocker(-150,-TZ-80); hocker(90,-TZ-90); hocker(TX+90,40)
else:
    beine(weiss); sofa(60,('#e58a9a','#ef9fac'),(gelb,mint,creme,lila)); 
    for i in range(9): X=T(-440+(i%4)*62+R()*10,Wf+70+(i//4)*34,F+(0 if i<8 else 60),rz=R()*.5); gift(34+R()*16); X=Matrix()
    for z in(20,84,148,212): regal(330,Wb-26,z,400,was=0)
    for z in(-20,50,120): regal(Wx-24,40,z,340,-math.pi/2,was=0)
    kom=M('komm','#8fcfc6','#a0dbd2',.03,.35); box(430,80,130,kom,T(330,Wb-48,F+68),5,3); [box(126,5,48,M('kom2','#a5ded6','#b4e6df',.03,.35),T(330+(i-1)*138,Wb-90,F+38+j*56),3,2) for i in range(3) for j in range(2)]; [sph(4.5,messing,T(330+(i-1)*138,Wb-95,F+38+j*56),12,8) for i in range(3) for j in range(2)]
    def girl(a,b,n,d,m2=None):
        a,b=Vector(a),Vector(b); g=[a.lerp(b,k/40)-Vector((0,0,d*4*(k/40)*(1-k/40))) for k in range(41)]; tube(g,.9,weiss,seg=5)
        for k in range(n):
            t=(k+.5)/n; p=a.lerp(b,t)-Vector((0,0,d*4*t*(1-t))); u=(b-a).normalized()
            if m2: sph(3.4,licht,T(p.x,p.y,p.z-4),10,7); continue
            bm=bmesh.new(); v=[bm.verts.new(c) for c in(p-u*11,p+u*11,p-Vector((0,0,30)))]; bm.faces.new(v); bm2(bm,bunt[k%6],False).modifiers.new('s','SOLIDIFY').thickness=.8
    girl((-Wx,Wb-60,300),(Wx,Wb-60,300),42,34); girl((-Wx,Wf+30,290),(Wx,Wf+30,290),42,40); girl((-Wx,Wb-60,310),(Wx,Wf+30,310),52,70); girl((-Wx,Wf+30,310),(Wx,Wb-60,310),52,70); girl((-Wx+14,-480,200),(-Wx+14,420,200),40,26,1); girl((Wx-14,-480,230),(Wx-14,420,230),40,26,1)
    def traube(x,y,z,n): [lathe(curve([(0,-30),(8,-25),(20,-7),(22.5,7),(16,20),(0,26)],4),bunt[int(R()*6)],T(x+math.cos(k*2.4)*(12+k*4),y+math.sin(k*2.4)*(12+k*4),z+R()*50),22) or tube([(x+math.cos(k*2.4)*(12+k*4),y+math.sin(k*2.4)*(12+k*4),z-28),(x,y,F)],.5,weiss,seg=4) for k in range(n)]
    traube(-470,330,110,9); traube(500,-420,120,9); traube(-480,-390,130,8); traube(120,380,150,6)
    bild(-Wx+8,-60,60,190,130,math.pi/2,himb,gelb); bild(-Wx+8,190,70,110,140,math.pi/2,lila,mint); bild(330,Wf+8,110,150,120,math.pi,bunt[2],bunt[4]); bild(-200,Wf+8,120,170,120,math.pi,bunt[3],himb)
    for x in(-110,95): back+=stuhl(x,TZ+58,0)
    for x in(-90,100): stuhl(x,-TZ-58,math.pi)
    stuhl(TX+64,6,-math.pi/2); stuhl(-TX-64,-10,math.pi/2)
# ===== Garten und Licht =====
exec(teil('# --- Garten','# --- Licht ---',ganz).replace('g_kueche.png','g_%s.png'%ID))
li=teil('# --- Licht ---',"print('Objekte'",ganz); li=li.replace("THEMA=dict(sonne=[-190,205,205],licht=[1,.79,.53])\n","")
for a,b in(("S=Vector((-190,205,205))","S=Vector(LI['sonne'])"),("l.energy=7.2; l.color=(1,.79,.53); l.angle=.034","l.energy=LI['kraft']; l.color=LI['licht']; l.angle=LI['winkel']"),("default_value=(.74,.82,1,1)","default_value=(*LI['himmel'],1)"),("bg.inputs[1].default_value=.40","bg.inputs[1].default_value=LI['fuell']")): assert a in li,a; li=li.replace(a,b)
exec(li)
for p in LAMPEN: l=bpy.data.lights.new('b','POINT'); l.energy=60000; l.color=(1,.70,.38); l.shadow_soft_size=2.5; o=bpy.data.objects.new('b',l); o.location=p; sc.collection.objects.link(o)
print('Objekte',ID,{k:(len(v),sum(len(o.data.polygons) for o in v)) for k,v in G.items()},'Lampen',len(LAMPEN))
