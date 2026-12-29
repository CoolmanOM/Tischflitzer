# Gebäude, Tribünen, Fahrzeuge und Streckenmöbel. Örtlich: x = Länge, -y = zur Strecke, z = hoch
from landlib import *
from PIL import Image, ImageDraw, ImageFont
import os, glob
FARBEN={'spielberg':dict(a='#3f66ad',b='#dfe5ec',akz='#d8322f',dach='#eef1f3'),'spa':dict(a='#e0b431',b='#565d66',akz='#c2402f',dach='#c2402f'),'zandvoort':dict(a='#ee7a26',b='#f1ece2',akz='#2f5fae',dach='#f2f3f3'),'portimao':dict(a='#2f6fd0',b='#f2f4f6',akz='#e0a52a',dach='#f5f4ef')}
MARKEN=[('KORKI','#e2412e','#fff6e3'),('SARDINO','#1f5f8f','#ffffff'),('KRONKORK','#ffcf4a','#2a1a12'),('FLITZER','#17636a','#fff6e3'),('OLIVIA ÖL','#4fa83d','#fffdf0'),('KNACKS','#f08a24','#fffdf0'),('RADI','#2f7fd0','#ffffff'),('FIPS','#18b3a4','#ffffff'),('WILLI','#8a4fc0','#ffffff'),('TISCHFLITZER','#2a1a12','#ffcf4a')]
SCH=next(iter(glob.glob('/usr/share/fonts/**/*ubik*ld*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*Bold*.ttf',recursive=True)),None)
def tafelbild(D):
    n=len(MARKEN)+2; im=Image.new('RGB',(1024,128*n)); d=ImageDraw.Draw(im)
    for i,(t,bg,fg) in enumerate(MARKEN+[('START','#22262c','#ffffff'),('ZIEL','#22262c','#ffffff')]):
        d.rectangle((0,i*128,1024,i*128+128),fill=bg); s=104
        while True:
            f=ImageFont.truetype(SCH,s); b=d.textbbox((0,0),t,font=f)
            if b[2]-b[0]<920 and b[3]-b[1]<92: break
            s-=4
        d.text((512-(b[0]+b[2])/2,i*128+64-(b[1]+b[3])/2),t,font=f,fill=fg)
        if i>=len(MARKEN):
            for x in range(0,1024,32):
                for y in(0,1): d.rectangle((x+(16 if y else 0),i*128+y*10,x+(31 if y else 15),i*128+y*10+9),fill='#ffffff'); d.rectangle((x+(16 if y else 0),i*128+108+y*10,x+(31 if y else 15),i*128+117+y*10),fill='#ffffff')
    im.save(D); return n
class Bau:
    def __init__(s,ID): s.V=[];s.F=[];s.M=[];s.U=[];s.mats=[];s.T=Matrix.Identity(4);s.ID=ID;s.C=FARBEN[ID];s.leute=[];s.r=random.Random(3);s.tn=tafelbild(f'/tmp/tafel_{ID}.png')
    def m(s,c):
        if c not in s.mats: s.mats.append(c)
        return s.mats.index(c)
    def poly(s,p,c,uv=None):
        i=len(s.V); s.V+=[tuple(s.T@Vector(q)) for q in p]; s.F.append(tuple(range(i,i+len(p)))); s.M.append(s.m(c)); s.U.append(uv or [(0,0)]*len(p))
    def kiste(s,x0,x1,y0,y1,z0,z1,c,unten=False,oben=None):
        a=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        for f in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): s.poly([a[i] for i in f],c)
        s.poly([a[i] for i in(4,5,6,7)],oben or c)
        if unten: s.poly([a[i] for i in(3,2,1,0)],c)
    def quer(s,x0,x1,p,c,deckel=None):       # Profil p=(y,z) gegen den Uhrzeigersinn von rechts gesehen, entlang x gezogen
        n=len(p); p=list(p)
        if sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n))<0:
            p=p[::-1]
            if isinstance(c,list): c0=c; c=[c0[(n-2-i)%n] for i in range(n)]; deckel=deckel or c0[0]
        for i in range(n):
            a,b=p[i],p[(i+1)%n]; s.poly([(x0,*a),(x0,*b),(x1,*b),(x1,*a)],c if not isinstance(c,list) else c[i])
        s.poly([(x1,*q) for q in p],deckel or (c if not isinstance(c,list) else c[0])); s.poly([(x0,*q) for q in reversed(p)],deckel or (c if not isinstance(c,list) else c[0]))
    def rund(s,x,y,z0,z1,r0,r1,c,k=12,deckel=True,achse='z'):
        f=lambda w,r,h:(x+math.cos(w)*r,y+math.sin(w)*r,h) if achse=='z' else (h,x+math.cos(w)*r,y+math.sin(w)*r)
        W=[i*2*math.pi/k for i in range(k)]
        for i in range(k):
            a,b=W[i],W[(i+1)%k]; q=[f(a,r0,z0),f(b,r0,z0)]+([f(b,r1,z1),f(a,r1,z1)] if r1>.001 else [f(a,0,z1)]); s.poly(q,c)
        if deckel:
            if r1>.001: s.poly([f(w,r1,z1) for w in W],c)
            if achse!='z': s.poly([f(w,r0,z0) for w in reversed(W)],c)
    def tafel(s,x0,x1,y,z0,z1,i,hinten=False):  # Schild, Blick nach -y (hinten: +y)
        i%=s.tn; v0=1-(i+1)/s.tn; v1=1-i/s.tn; p=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]; u=[(0,v0),(1,v0),(1,v1),(0,v1)]
        if hinten: p=[p[1],p[0],p[3],p[2]]
        s.poly(p,'TAFEL',u)
    def gelaender(s,x0,x1,y,z,c='#dfe3e6',h=1.1,n=None):
        n=n or max(1,int((x1-x0)/2.5))
        for zz in(h,h*.55): s.kiste(x0,x1,y-.05,y+.05,z+zz-.05,z+zz+.05,c)
        for i in range(n+1): x=x0+(x1-x0)*i/n; s.kiste(x-.05,x+.05,y-.05,y+.05,z,z+h,c)
    def reihen(s,l,n,y0,z0,run,rise,voll=.62):   # Sitzreihen mit Aufgängen, Zuschauer merken
        a,b=s.C['a'],s.C['b']; p=[(y0,-12),(y0,z0)]
        for i in range(n): p+=[(y0+run*(i+1),z0+rise*i)]+([(y0+run*(i+1),z0+rise*(i+1))] if i<n-1 else [])
        p+=[(y0+run*n,-12)]; s.quer(-l/2+.05,l/2-.05,p[::-1],'#b9bbbb')
        g=max(1,round(l/7.5)); w=l/g
        for i in range(n):
            y=y0+run*(i+.62); z=z0+rise*i
            for k in range(g):
                x0=-l/2+k*w+.55; x1=x0+w-1.1; c=a if (k+(i//3))%2 else b; s.kiste(x0,x1,y-.25,y+.25,z+.28,z+.42,c); s.kiste(x0,x1,y+.22,y+.32,z+.40,z+.92,c)
                x=x0+.4
                while x<x1-.2:
                    if s.r.random()<voll: q=s.T@Vector((x+s.r.uniform(-.1,.1),y-.05,z+.02)); s.leute.append((q.x,q.y,q.z))
                    x+=.82
        return y0+run*n, z0+rise*(n-1)
    # ---------- Bauten ----------
    def tribuene(s,l,i,n):
        y,z=s.reihen(l,8,-6.6,1.5,1.55,.92); s.kiste(-l/2,l/2,-6.95,-6.6,-3,2.5,'#e7eaec'); s.tafel(-l/2+.4,l/2-.4,-6.97,.5,2.3,s.r.randrange(10)); s.gelaender(-l/2,l/2,-6.75,2.5)
        s.kiste(-l/2,l/2,y,y+.25,-3,z+2.6,'#8c959d'); s.kiste(-l/2,l/2,y-.05,y+.32,z+2.6,z+2.9,s.C['akz'])
        for k in range(4): x=-l/2+l*(k+.5)/4; s.kiste(x-.18,x+.18,y+.25,y+.75,-3,z+2.6,'#6f7880')
        if i in(0,n-1):
            sx=-1 if i==0 else 1; s.kiste(sx*l/2-.06,sx*l/2+.06,-6.6,y,z+1.2,z+1.32,'#dfe3e6')
            s.rund(sx*(l/2-.3),y+.1,z,z+9,.09,.07,'#e9ecee',6); s.poly([(sx*(l/2-.3),y+.1,z+6.4),(sx*(l/2-.3)+3.4,y+.5,z+6.1),(sx*(l/2-.3)+3.3,y+.4,z+8.6),(sx*(l/2-.3),y+.1,z+8.9)],s.C['a']); s.poly([(sx*(l/2-.3),y+.12,z+8.9),(sx*(l/2-.3)+3.3,y+.42,z+8.6),(sx*(l/2-.3)+3.4,y+.52,z+6.1),(sx*(l/2-.3),y+.12,z+6.4)],s.C['a'])
    def haupttribuene(s,l,i,n):
        y,z=s.reihen(l,11,-7.8,1.8,1.42,.98,.74); s.kiste(-l/2,l/2,-8.2,-7.8,-3,2.9,'#eef0f1'); s.tafel(-l/2+.5,l/2-.5,-8.22,.6,2.6,s.r.randrange(10)); s.gelaender(-l/2,l/2,-8,2.9)
        s.kiste(-l/2,l/2,y,y+.6,-3,18.6,'#c9ced2'); W=max(2,int(l/3.4))
        for k in range(W): x0=-l/2+l*(k+.12)/W; x1=-l/2+l*(k+.88)/W; s.kiste(x0,x1,y-.08,y+.02,14.6,17.4,'GLAS'); s.kiste(x0,x1,y+.58,y+.68,2,5.2,'GLAS'); s.kiste(x0,x1,y+.58,y+.68,7,10.2,'GLAS'); s.kiste(x0,x1,y+.58,y+.68,12,15.2,'GLAS')
        for x in(-l/2+.4,l/2-.4):
            s.kiste(x-.25,x+.25,y-.6,y,z,19.2,'#e3e6e8'); s.quer(x-.2,x+.2,[(y+.3,18.6),(-9.4,19.6),(-9.4,20.1),(y+.3,21.6)][::-1],'#e3e6e8'); s.kiste(x-.12,x+.12,-1,-.76,z-2.5,19.6,'#e3e6e8')
        s.quer(-l/2,l/2,[(y+1.2,21.2),(-10.2,19.9),(-10.2,20.5),(y+1.2,22)][::-1],['#d5d9dc',s.C['akz'],s.C['dach'],s.C['dach']]); s.tafel(-l/2+3,l/2-3,-10.24,19.94,20.46+.9,s.r.randrange(10))
        if i%2==0: s.rund(0,y,22,29,.1,.07,'#eceff0',6); [s.poly(q,s.C['a']) for q in([(0,y,26),(3.6,y+.4,25.7),(3.5,y+.3,28.4),(0,y,28.8)],[(0,y+.03,28.8),(3.5,y+.33,28.4),(3.6,y+.43,25.7),(0,y+.03,26)])]
    def boxen(s,l,i,n):
        weiss='#e9ebec'; s.kiste(-l/2,l/2,-4.6,5.4,-6,7.0,weiss); t=l-2.4
        s.kiste(-t/2-.25,t/2+.25,-4.72,-4.5,-.2,5.3,'#c5cacd'); s.kiste(-t/2,t/2,-4.8,-4.6,0,5,'#2c3138'); offen=i%3!=1
        if offen:
            s.kiste(-t/2,t/2,-4.86,-4.7,3.9,5,'#aab1b6'); s.kiste(-t/2+.6,-t/2+2.2,-4.95,-4.78,0,1.5,s.C['akz']); s.kiste(t/2-3,t/2-.6,-4.95,-4.78,0,2.1,s.C['a']); s.kiste(-1.4,1.3,-4.93,-4.78,2.2,3.5,'#8fc4de')
        else: [s.kiste(-t/2,t/2,-4.9,-4.78,k*.5+.04,k*.5+.46,'#b7bdc2') for k in range(10)]
        s.kiste(-l/2,l/2,-5.6,-4.6,5.7,6.7,s.C['akz']); s.tafel(-l/2+1.6,l/2-1.6,-5.62,5.76,6.64,s.r.randrange(10))
        s.kiste(-l/2,l/2,-6.4,5.4,6.95,7.25,'#d3d7da'); s.gelaender(-l/2,l/2,-6.25,7.25)
        s.kiste(-l/2,l/2,-3.6,4.6,7.2,10.9,'GLAS'); W=int(l/1.9)
        for k in range(W+1): x=-l/2+l*k/W; s.kiste(x-.09,x+.09,-3.72,-3.55,7.2,10.9,'#eef0f1')
        s.kiste(-l/2,l/2,-3.7,-3.56,8.1,8.25,'#eef0f1'); s.kiste(-l/2-.02,l/2+.02,-6.6,5.8,10.9,11.5,s.C['akz'] if s.ID=='spa' else '#f3f4f4',True)
        for k in range(3): s.kiste(-l/2+l*(k+.3)/3,-l/2+l*(k+.62)/3,.4,2.6,11.5,12.4,'#aeb5ba')
        q=s.r.random; [s.leute.append(tuple(s.T@Vector((-l/2+1+(l-2)*q(),-5.6+q()*.5,7.27)))) for _ in range(4)]
        if i==n-1:
            s.kiste(l/2-7.5,l/2-.5,-3.5,3.5,10,18.2,'#eceeef'); s.kiste(l/2-8.2,l/2+.2,-4.3,4.3,17.9,21.6,'GLAS'); s.kiste(l/2-8.5,l/2+.5,-4.6,4.6,21.6,22.3,'#f7f8f8',True); s.kiste(l/2-8.5,l/2+.5,-4.6,4.6,17.6,18,'#f7f8f8',True)
            for k in range(6): [s.kiste(l/2-8.28+k*1.68,l/2-8.16+k*1.68,yy-.05,yy+.05,18,21.6,'#eef0f1') for yy in(-4.32,4.32)]
            s.tafel(l/2-7.2,l/2-.8,-3.53,13.2,15.4,3); s.rund(l/2-4,0,22.3,27,.16,.05,'#dfe3e6',6)
    def haupthaus(s,l,i,n):
        y,z=s.reihen(l,6,-6.9,2.0,1.3,.95,.75); s.kiste(-l/2,l/2,-7.3,-6.9,-3,3.1,'#dfe3e6'); s.tafel(-l/2+.5,l/2-.5,-7.32,.8,2.8,s.r.randrange(10)); s.gelaender(-l/2,l/2,-7.1,3.1)
        s.kiste(-l/2,l/2,y,8,-6,12.6,'#c4cad0'); s.kiste(-l/2,l/2,y-.1,y,z+.3,12.2,'GLAS'); s.kiste(-l/2,l/2,8,8.1,1,11.6,'GLAS'); W=int(l/2.1)
        for k in range(W+1): x=-l/2+l*k/W; [s.kiste(x-.1,x+.1,a,b,1,12.2,'#aeb7bf') for a,b in((y-.25,y-.08),(8.08,8.25))]
        for zz in(8.6,): s.kiste(-l/2,l/2,y-.3,y-.08,zz,zz+.5,'#e6eaed'); s.kiste(-l/2,l/2,8.08,8.3,zz-4,zz-3.5,'#e6eaed')
        s.quer(-l/2,l/2,[(9.4,13.4),(-8.6,12.4),(-8.6,12.9),(9.4,14.2)][::-1],['#c9cfd4','#3b4a5c','#e8ebee','#e8ebee'])
        if abs(i-(n-1)/2)<2:
            s.kiste(-l/2,l/2,-5.4,7,13.6,19.6,'GLAS'); s.kiste(-l/2,l/2,-7.4,8.2,19.6,20.5,'#f1f3f4',True); s.kiste(-l/2,l/2,-7.2,-5.4,13.4,13.8,'#e6eaed'); s.gelaender(-l/2,l/2,-7.1,13.8)
            for k in range(W+1): x=-l/2+l*k/W; s.kiste(x-.1,x+.1,-5.55,-5.38,13.6,19.6,'#dfe5e9'); s.kiste(x-.1,x+.1,6.98,7.15,13.6,19.6,'#dfe5e9')
        else:
            s.kiste(-3,2,2,5,13.6,15.3,'#aab2b9')
    def rad(s,x,y,r,b): s.rund(y,r,x-b/2,x+b/2,r,r,'#24262a',12,True,'x'); s.rund(y,r,x-b/2-.03,x+b/2+.03,r*.55,r*.55,'#c4cacf',8,True,'x')
    def lkw(s,l,i,n):
        c=['#f2f3f4','#d8342f','#2f5fae','#f0b428','#2e343c'][i%5]; e=['#d8342f','#f2f3f4','#f0b428','#2e343c','#18b3a4'][i%5]
        s.kiste(-1.5,1.5,-5,6.6,1.2,5,c,True); [s.kiste(a-.02,a+.02,-4.4,6,2.5,3.1,e) for a in(-1.51,1.51)]; [s.poly([(sx*1.53,2 if sx>0 else 4.8,3.3),(sx*1.53,4.8 if sx>0 else 2,3.3),(sx*1.53,4.8 if sx>0 else 2,4.5),(sx*1.53,2 if sx>0 else 4.8,4.5)],e) for sx in(-1,1)]
        s.quer(-1.4,1.4,[(-8.0,.7),(-5.5,.7),(-5.5,4.4),(-7.2,4.4),(-7.9,2.6)],c); s.poly([(-1.2,-7.95,2.75),(1.2,-7.95,2.75),(1.2,-7.32,4.1),(-1.2,-7.32,4.1)],'GLAS'); s.kiste(-1.42,1.42,-7,-6,2.7,3.8,'GLAS'); s.kiste(-1.42,1.42,-8.12,-7.9,.6,1.3,'#3a3f46')
        for x in(-1.25,1.25): [s.rad(x,y,.62,.45) for y in(-7,-3.9,3.6,5)]
    def auto(s,x,y,c,h=0):
        T=s.T; s.T=T@Matrix.Translation((x,y,0))@Matrix.Rotation(h,4,'Z')
        s.quer(-.95,.95,[(-2.15,.4),(2.1,.4),(2.15,1.05),(1.5,1.2),(-1.0,1.2),(-2.1,.95)],c); s.quer(-.82,.82,[(-1.05,1.2),(1.5,1.2),(1.05,1.85),(-.45,1.85)],['GLAS','GLAS',c,'GLAS'],'GLAS'); s.kiste(-.78,-.4,-2.18,-2.08,.7,.88,'#fff6d8'); s.kiste(.4,.78,-2.18,-2.08,.7,.88,'#fff6d8'); s.kiste(-.8,.8,2.1,2.2,.75,.9,'#a8271f')
        [s.rad(a,b,.38,.26) for a in(-.86,.86) for b in(-1.35,1.35)]; s.T=T
    def autos(s,l,i,n):
        for z in(-7,0,7):
            if s.r.random()<.2: continue
            s.auto(s.r.uniform(-.2,.2),z,s.r.choice(['#f1f1ee','#c9372f','#30507f','#8b9096','#2e3136','#dfe3e6','#4f8f78','#e0a52a']),s.r.choice([0,math.pi]))
    def camper(s,l,i,n,tief=18):
        y=-tief/2+4
        while y<tief/2:
            if s.r.random()<.85:
                q=s.T@Vector((0,y,0)); T=s.T; s.T=Matrix.Translation((0,0,s.boden(q.x,q.y)-q.z))@T@Matrix.Translation((s.r.uniform(-.5,.5),y,0))@Matrix.Rotation(s.r.uniform(-.12,.12),4,'Z'); a=s.r.choice(['#4a7fae','#d86a3a','#5b6670','#4faa6a','#d9b23a'])
                if s.r.random()<.75: s.quer(-1.3,1.3,[(-3,.7),(2.9,.7),(3.1,2.2),(2.6,3.3),(-2.6,3.3),(-3.1,2.2)],'#f7f6f0'); [s.kiste(x-.02,x+.02,-2.9,2.8,1.25,1.5,a) for x in(-1.31,1.31)]; [s.kiste(x-.02,x+.02,b,b+1.3,1.9,2.7,'GLAS') for x in(-1.31,1.31) for b in(-2.2,.7)]; [s.rad(x,.2,.42,.26) for x in(-1.15,1.15)]; s.poly([(1.35,-2.3,2.9),(3.6,-2.3,2.35),(3.6,2,2.35),(1.35,2,2.9)],a); s.poly([(1.35,2,2.88),(3.6,2,2.33),(3.6,-2.3,2.33),(1.35,-2.3,2.88)],a); [s.kiste(3.5,3.6,b,b+.1,0,2.35,'#c9ced2') for b in(-2.3,1.9)]
                else: s.rund(0,0,0,2.3,2.4,.0,a,6)
                s.T=T
            y+=9
    def fenster(s,x,y,z,w,h,rahmen='#fffdf6',seite=-1): s.kiste(x-w/2-.12,x+w/2+.12,min(y,y+seite*.08),max(y,y+seite*.08),z-.12,z+h+.12,rahmen); s.kiste(x-w/2,x+w/2,min(y,y+seite*.13),max(y,y+seite*.13),z,z+h,'GLAS')
    def giebel(s,w,t,z0,z1,h,wand,dach,ue=.6):
        s.quer(-w/2,w/2,[(-t/2,z0),(t/2,z0),(t/2,z1),(0,z1+h),(-t/2,z1)],wand); k=h/(t/2)
        for sx in(-1,1): e=(sx*(t/2+ue),z1-k*ue); s.quer(-w/2-ue,w/2+ue,([(0,z1+h),(0,z1+h+.35),(e[0],e[1]+.35),e] if sx<0 else [(0,z1+h),e,(e[0],e[1]+.35),(0,z1+h+.35)]),dach)
    def hof(s,l,i,n):
        s.giebel(11,7,-4,4.6,3.6,'#f4ecd9','ZIEGEL'); [s.fenster(x,-3.5,z,1.1,1.3) for x in(-3.6,-1.2,3.6) for z in(.9,3.0)]; s.kiste(.7,2,-3.62,-3.5,0,2.4,'#7a4a2c'); s.kiste(2.6,3.5,.6,1.5,7,9.6,'#b0563c'); [s.fenster(x,3.5,1.2,1.1,1.3,seite=1) for x in(-3.6,0,3.6)]
        T=s.T; s.T=T@Matrix.Translation((11,2,0))@Matrix.Rotation(math.pi/2,4,'Z'); s.giebel(12,7,-4,4,3.4,'HOLZ','ZIEGEL2'); s.T=T; s.kiste(9.4,12.6,-4.16,-4.0,0,3.2,'#6d4527')
        for k in range(5): s.rund(-6+k*1.7,.75,-7,-5.6,.75,.75,'#d9b95a',12,True,'x') if k%2 else s.rund(-7.5,-6.2,k*0,.0+1.4,.75,.75,'#d9b95a',12)
    def kirche(s,l,i,n):
        T=s.T; s.T=T@Matrix.Rotation(math.pi/2,4,'Z'); s.giebel(13,7,-5,6.2,4.4,'#f7f2e6','ZIEGEL'); [s.kiste(x-.45,x+.45,y,y+.12,2,5,'GLAS') for x in(-4,-1,2,5) for y in(-3.6,3.48)]; s.T=T
        s.kiste(-2.2,2.2,-10,-5.6,-5,15,'#fbf7ec'); [s.kiste(-.6,.6,-10.06,-9.98,z,z+2,'#39424a') for z in(11.5,)]; s.rund(0,-10.05,0,0,0,0,'#fff',3,False) if 0 else None; s.kiste(-2.5,2.5,-10.3,-5.3,15,15.5,'#e5ddca'); s.rund(0,-7.8,15.5,25,3.2,0,'#5d7f76',8); s.kiste(-.06,.06,-7.86,-7.74,25,27,'#d8b25a'); s.kiste(-.5,.5,-7.86,-7.74,26,26.15,'#d8b25a')
    def schule(s,l,i,n):
        s.kiste(-7,7,-5.5,5.5,-5,5.8,'#e8e4da'); s.kiste(-7.5,7.5,-6.5,6,5.8,6.4,'#5f6871',True); s.kiste(-6,6,-5.6,-5.5,.4,4.6,'GLAS'); [s.kiste(-6.05+k*1.5,-5.95+k*1.5,-5.7,-5.55,.4,4.6,'#fff') for k in range(9)]; s.tafel(-4,4,-6.52,5.86,6.34+1.1,3)
    def windmuehle(s,l,i,n):
        s.rund(0,0,-4,2.8,5,4.8,'#f3eee2',16); s.rund(0,0,2.8,13.6,4.5,2.6,'REET',16); s.rund(0,0,3.6,3.9,6.2,6.2,'#7a4a2c',16); [s.kiste(6*math.cos(a)-.06,6*math.cos(a)+.06,6*math.sin(a)-.06,6*math.sin(a)+.06,3.9,4.9,'#fff') for a in np.arange(16)*math.pi/8]
        for k,(r0,r1,z0,z1) in enumerate([(2.9,2.7,13.4,14.6),(2.7,1.6,14.6,15.9),(1.6,0,15.9,16.6)]): s.rund(0,0,z0,z1,r0,r1,'#3f4a45',12)
        s.kiste(-.3,.3,-4,0,14,14.6,'#7a4a2c'); T=s.T
        for k in range(4):
            s.T=T@Matrix.Translation((0,-3.9,14.3))@Matrix.Rotation(k*math.pi/2+.5,4,'Y'); s.kiste(-.14,.14,-.1,.1,0,11,'#6d4527',True); s.kiste(.14,2,-.03,.03,2,10.8,'#f4efe2',True); [s.kiste(.14,2,-.06,-.03,z,z+.12,'#6d4527') for z in np.arange(2.4,10.8,1.2)]
        s.T=T; s.kiste(-.8,.8,-5.05,-4.8,0,2.4,'#2f6b4a')
    def leitstand(s,l,i,n):
        s.rund(0,0,-4,12,6,6,'GLAS',28); [s.rund(0,0,z,z+.6,6.5,6.5,'#f3f5f6',28) for z in(0,3.8,7.6)]; s.rund(0,0,11.4,12.2,7.8,7.8,'#fbfcfc',28); s.rund(0,0,12.2,12.8,6.4,6.2,'#e3e6e8',28)
        for k in range(28): a=k*2*math.pi/28; T=s.T; s.T=T@Matrix.Rotation(a,4,'Z'); s.kiste(6,6.14,-.07,.07,0,11.6,'#f3f5f6'); s.T=T
        s.rund(0,0,12.8,18,.16,.05,'#dfe3e6',6)
    # ---------- Streckenmöbel ----------
    def reifen(s,r):
        for k in range(26):
            a=k*2.4; q=r*.86*math.sqrt((k+.5)/26); h=s.r.choice([2,3,3]); x,y=math.cos(a)*q,math.sin(a)*q
            for j in range(h): s.rund(x,y,j*.62+.03,j*.62+.58,.78,.78,s.r.choice(['#26272b','#26272b','#2f3136','#e9e9e4',s.C['akz']]) if j==h-1 else '#26272b',12)
    def werbung(s,r):
        w=r*1.55; [s.kiste(x-.22,x+.22,-.22,.22,-3,6.6,'#5b636b') for x in(-w*.62,w*.62)]; s.kiste(-w,w,-.3,.3,2.7,7.1,'#e9ecee',True); i=s.r.randrange(10); s.tafel(-w+.2,w-.2,-.33,2.9,6.9,i); s.tafel(-w+.2,w-.2,.33,2.9,6.9,i+3,True)
    def posten(s,r):
        s.kiste(-1.7,1.7,-1.4,1.4,-2,2.8,'#f28c28'); s.kiste(-2,2,-1.9,1.7,2.8,3.05,'#e9ecee',True); s.kiste(-1.3,1.3,-1.46,-1.38,1.2,2.4,'GLAS'); s.rund(2.4,0,0,8,.08,.06,'#e9ecee',6)
        for i in range(6):
            for j in range(4): x=2.45+i*.55; z=5.7+j*.55; c='#1c1e22' if(i+j)%2 else '#f6f6f2'; w=lambda q:.18*math.sin(q*1.7); p=[(x,w(i),z),(x+.55,w(i+1),z),(x+.55,w(i+1),z+.55),(x,w(i),z+.55)]; s.poly(p,c); s.poly([(a,b+.02,d) for a,b,d in p[::-1]],c)
        s.leute.append(tuple(s.T@Vector((-2.5,-1.6,0))))
    def startbruecke(s,H,tb):
        for x in(-H-3,H+3):
            for a in(-.6,.6):
                for b in(-.6,.6): s.kiste(x+a-.12,x+a+.12,b-.12,b+.12,-3,14.6,'#dfe3e6')
            for z in np.arange(0,14.4,1.6): [s.kiste(x-.6,x+.6,b-.07,b+.07,z,z+.14,'#c9ced2') for b in(-.6,.6)]; [s.kiste(x+a-.07,x+a+.07,-.6,.6,z+.8,z+.94,'#c9ced2') for a in(-.6,.6)]
            s.kiste(x-1,x+1,-1,1,-3,1.0,s.C['akz'])
        s.kiste(-H-3.6,H+3.6,-.75,.75,10.2,14.8,'#22262c',True); s.tafel(-H-1,H+1,-.78,10.9,14.4,10); s.tafel(-H-1,H+1,.78,10.9,14.4,11,True); s.kiste(-H-3.7,H+3.7,-.85,.85,14.8,15.1,s.C['akz'])
        for x in range(-2,3): s.kiste(x*1.5-.5,x*1.5+.5,.4,.9,8.5,10.2,'#14161a',True); s.rund(0,0,0,0,0,0,'#fff',3,False) if 0 else None; [s.kiste(x*1.5-.3,x*1.5+.3,(-.0+.9),(.96),z,z+.5,'#e2362b') for z in(8.75,9.45)]
    def fertig(s,name):
        me=bpy.data.meshes.new(name); me.from_pydata(s.V,[],s.F); me.polygons.foreach_set('material_index',s.M); u=me.uv_layers.new(name='bild'); u.data.foreach_set('uv',np.array([c for q in s.U for c in q],np.float32).ravel()); me.validate(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
        for c in s.mats: me.materials.append(s.material(c))
        return o
    def material(s,c):
        m=bpy.data.materials.new('w'+c); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; p.inputs['Specular IOR Level'].default_value=.3
        def rausch(a,b,sc,streck=(1,1,1),n='ShaderNodeTexNoise'):
            t=nt.nodes.new(n); t.inputs['Scale'].default_value=sc; g=nt.nodes.new('ShaderNodeTexCoord'); k=nt.nodes.new('ShaderNodeMapping'); k.inputs['Scale'].default_value=streck; nt.links.new(g.outputs['Object'],k.inputs[0]); nt.links.new(k.outputs[0],t.inputs['Vector']); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].color=(*b,1); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7; nt.links.new(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],p.inputs['Base Color'])
        if c=='TAFEL': t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'/tmp/tafel_{s.ID}.png'); u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='bild'; nt.links.new(u.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],p.inputs['Base Color'])
        elif c=='GLAS': p.inputs['Base Color'].default_value=(*{'zandvoort':(.10,.075,.07)}.get(s.ID,(.045,.095,.135)),1); p.inputs['Roughness'].default_value=.12
        elif c=='ZIEGEL': rausch(lin('#a8432c'),lin('#cf6a43'),1.6)
        elif c=='ZIEGEL2': rausch(lin('#7f3d2b'),lin('#a75a3d'),1.6)
        elif c=='HOLZ': rausch(lin('#8a5d38'),lin('#b98553'),1.5,(3,3,.3))
        elif c=='REET': rausch(lin('#7a4f36'),lin('#a06f4c'),2.,(2,2,.5))
        else:
            q=lin(c); rausch([x*.90 for x in q],[min(1,x*1.05) for x in q],.8)
        return m
