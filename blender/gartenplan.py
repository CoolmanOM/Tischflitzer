# Entwurf Garten: Geländepläne mit Prüfung. Einheiten = Spieleinheiten, Kart = 3,9 lang, B = Fahrbahnbreite wie Aktenberg
import numpy as np, math, json, sys
B=23.4; K=3.9
def bogen(cx,cz,R,a0,a1,y0,y1,s=30):
    n=max(2,int(abs(a1-a0)/s)); return [(cx+R*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+R*math.sin(math.radians(a0+(a1-a0)*i/n)),y0+(y1-y0)*i/n) for i in range(n+1)]
G=[
 dict(name='Baumhaus',info='Um den Stamm hinauf, über die Rutsche hinunter',tisch=(392,240),
  deko=[('baum',-150,-20,41)],
  punkte=[(-250,206),(-100,206),(60,206),(200,206),(310,196),(362,140,4),(326,84,10),(240,96,18),(160,122,9),(70,108,18),(0,64,10),(-70,36,15)]+bogen(-150,-20,56,90,990,20,70)+[(-60,-76,70),(20,-66,70),(110,-62,70),(205,-72,58),(292,-104,36),(350,-160,16),(312,-214,5),(210,-212,0),(80,-180,10),(-20,-214,0),(-125,-172,14),(-240,-212,0),(-330,-186,2),(-366,-96,12),(-352,-10,20),(-364,80,6),(-350,170,0)],
  wege=[('doppel','Blumenbeet',(-105,206,0),(185,206,0),[(-50,170,5),(40,160,0),(125,170,6)],[15,13,17]),
        ('doppel','Wurzelweg',(-250,-212,0),(-360,115,4),[(-298,-176,9),(-294,-110,19),(-268,-30,26),(-300,40,15)],[17,14,20]),
        ('kurz','Rutsche',(190,-70,60),(175,-206,1),[(240,-98,46),(262,-140,27),(236,-184,10)],[13,12,13]),
        ('kurz','Maulwurfsgang',(235,206,0),(222,103,17),[(290,184,2),(302,140,8),(268,106,14)],[11,10,11])],
  start=(-150,206,0),schanzen=[(30,206,0),(-50,-206,3)],pads=[(-225,206,0),(-60,-76,70),(255,-88,46),(150,-203,3),(-358,30,14)],luecken=[(40,-65,70,19)],cp=[(-85,40,16),(150,-65,67),(-150,-182,11)]),
 dict(name='Gartenteich',info='Über den Wasserfall und die Seerosen',tisch=(396,240),
  deko=[('teich',60,-15,215,82),('stein',-215,-150,60,34)],
  punkte=[(210,208),(60,208),(-100,208),(-220,204),(-325,186,2),(-366,120,8),(-318,62,18),(-262,18,27),(-300,-48,36),(-354,-110,46),(-322,-190,55),(-230,-206,60),(-130,-196,52),(-30,-168,60),(70,-204,46),(170,-178,54),(265,-206,42),(350,-160,26),(318,-98,12),(215,-104,4),(110,-128,8),(10,-100,2),(-90,-78,8),(-146,-10,3),(-108,62,10),(-20,92,3),(80,72,6)]+bogen(180,8,54,90,-630,8,44)+[(250,64,46),(310,84,40),(362,130,20),(340,192,5)],
  wege=[('doppel','Kiesweg',(70,208,0),(-205,206,1),[(18,171,5),(-60,160,0),(-145,170,7)],[16,13,18]),
        ('doppel','Steilufer',(-366,122,8),(-338,-165,52),[(-376,66,18),(-374,0,29),(-374,-60,38),(-366,-112,46)],[14,12,14]),
        ('kurz','Wasserrutsche',(225,-193,48),(225,-103,4),[(275,-184,38),(292,-150,24),(268,-116,10)],[12,11,12]),
        ('kurz','Seerosen',(122,-127,8),(-40,86,4),[(62,-86,1),(10,-28,1),(-42,24,1),(-70,60,3)],[13,15,15,12])],
  start=(110,208,0),schanzen=[(-60,208,0),(20,-184,53),(-125,-44,5)],pads=[(180,208,0),(-292,-36,34),(-280,-203,58),(312,-190,35),(282,73,44)],luecken=[(318,88,38,30),(-88,-200,55,20)],cp=[(-285,-205,57),(170,-116,6),(80,72,6)]),
 dict(name='Gartenhaus',info='Übers Dach und durchs Regal',tisch=(396,246),
  deko=[('haus',30,-112,205,92),('trommel',-240,-118,33)],
  punkte=[(-190,212),(-60,212),(90,212),(230,210),(306,192,3),(338,142,9),(324,94,17),(290,70,22),(290,34,29),(326,8,35),(352,-26,39),(360,-70,43),(318,-130,51),(222,-172,58),(130,-136,68),(40,-180,76),(-50,-138,68),(-130,-174,70)]+bogen(-240,-118,54,270,-270,68,26)+[(-160,-66,20),(-90,-70,13),(-10,-92,24),(80,-90,26),(160,-58,17),(236,-20,10),(238,54,3),(170,92,7),(90,72,17),(5,104,5),(-80,70,17),(-165,104,5),(-250,66,16),(-330,40,27),(-364,100,16),(-344,180,3),(-270,212)],
  wege=[('kurz','Rankgitter',(300,198,1),(362,-60,42),[(360,160,6),(378,110,15),(379,50,27),(376,0,36)],[12,12]),
        ('doppel','Dachrinne',(236,-170,58),(-246,-172,67),[(170,-206,54),(60,-228,58),(-60,-226,66),(-150,-206,70)],[13,11,14]),
        ('doppel','Werkbank',(-122,-68,16),(180,-48,15),[(-60,-26,5),(20,-14,0),(110,-18,6)],[19,16,19]),
        ('kurz','Katzenklappe',(190,-48,14),(95,73,16),[(214,4,6),(176,46,8)],[12,11,12]),
        ('doppel','Gartenschlauch',(150,86,9),(-215,84,11),[(80,138,8),(0,156,3),(-80,152,6),(-150,130,8)],[13,10,12])],
  start=(-110,212,0),schanzen=[(120,212,0),(200,72,5),(-5,-90,24)],pads=[(-160,212,0),(340,-10,37),(85,-156,72),(-205,-64,23),(-358,120,12)],luecken=[(-92,-154,69,19)],cp=[(330,-120,50),(-292,-100,56),(-305,48,23)]),
 dict(name='Sandburg',info='Achterbahn durch den Sandkasten',tisch=(396,240),
  deko=[('burg',206,-20,30)],
  punkte=[(-364,110),(-366,10),(-364,-90),(-338,-178,3),(-262,-212,12),(-185,-190,1),(-110,-212,16),(-30,-194,2),(50,-212,18),(125,-192,6),(200,-206,16),(282,-190,26),(300,-120,34),(268,-60,40)]+bogen(206,-20,56,0,630,44,78)+[(270,-84,78),(334,-62,70),(368,10,50),(362,92,28),(318,162,12),(236,194,3),(165,180,0),(92,140,14),(20,170,1),(-62,140,17),(-66,64,26),(-2,18,32),(-14,-56,20),(-90,-92,6),(-172,-90,2),(-226,-36,16),(-192,34,28),(-160,104,16),(-200,176,2),(-290,212),(-350,178)],
  wege=[('doppel','Baggergraben',(-232,-206,8),(170,-199,11),[(-180,-152,2),(-90,-140,10),(10,-150,0),(80,-162,6),(128,-180,8)],[17,14,20,15]),
        ('kurz','Burgmauer',(352,-34,62),(185,186,1),[(330,24,46),(290,78,26),(238,130,10)],[12,11,12]),
        ('doppel','Förmchenweg',(-220,-52,13),(-278,211,0),[(-272,20,24),(-272,85,14),(-250,128,7)],[18,13,18]),
        ('kurz','Eimertunnel',(42,162,3),(-12,-2,30),[(4,130,8),(2,84,18),(4,40,29)],[12,11,12])],
  start=(-366,40,0),schanzen=[(-364,-60,0),(-68,-203,10),(-125,-93,3)],pads=[(-364,90,0),(300,-120,34),(352,60,34),(-178,140,8),(-216,-14,20)],luecken=[(306,-76,75,26)],cp=[(282,-190,26),(92,140,14),(-90,-92,6)]),
]
def spline(P,zu,schritt=1.0):
    P=[tuple(p)+(0,)*(3-len(p)) for p in P]; n=len(P); out=[]; rng=range(n) if zu else range(n-1); g=lambda i:np.array(P[i%n] if zu else P[min(n-1,max(0,i))],float)
    for i in rng:
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); L=np.hypot(*(c-b)[:2]); m=max(4,int(L/2))
        t0=0; dd=lambda p,q:max(1e-3,np.linalg.norm((p-q)[:2]))**.5; t1=t0+dd(a,b); t2=t1+dd(b,c); t3=t2+dd(c,d)
        if not zu and i==0: a=2*b-c; t1=t0+dd(a,b); t2=t1+dd(b,c); t3=t2+dd(c,d)
        if not zu and i==n-2: d=2*c-b; t3=t2+dd(c,d)
        for t in np.linspace(t1,t2,m,endpoint=False):
            A1=(t1-t)/(t1-t0)*a+(t-t0)/(t1-t0)*b; A2=(t2-t)/(t2-t1)*b+(t-t1)/(t2-t1)*c; A3=(t3-t)/(t3-t2)*c+(t-t2)/(t3-t2)*d; B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2; B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3; out.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    if not zu: out.append(np.array(P[-1],float))
    return neu(np.array(out),zu)
def neu(p,zu):
    q=np.vstack([p,p[:1]]) if zu else p; s=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; N=int(round(s[-1])); t=np.linspace(0,s[-1],N,endpoint=False) if zu else np.linspace(0,s[-1],N+1); return np.stack([np.interp(t,s,q[:,k]) for k in range(q.shape[1])],1)
def glatt(p,zu,n):
    for _ in range(n):
        if zu: p=(np.roll(p,1,0)+2*p+np.roll(p,-1,0))/4
        else: p[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4
    return p
def dreh(p,zu,h=5):
    if zu: d=np.roll(p,-h,0)-np.roll(p,h,0); 
    else: i=np.arange(len(p)); d=p[np.minimum(i+h,len(p)-1)]-p[np.maximum(i-h,0)]
    w=np.unwrap(np.arctan2(d[:,1],d[:,0])); return w
def baue(t):
    m=neu(glatt(spline(t['punkte'],True),True,60),True); i0=nah(m,t['start']); m=np.roll(m,-i0,0); m[:,2]=np.maximum(0,m[:,2]); W=[]; wh=dreh(m,True)
    for art,name,a,b,pts,br in t['wege']:
        ia,ib=nah(m,a),nah(m,b); v=lambda i,s:m[(i+s)%len(m)]
        q=spline([v(ia,0),v(ia,16)]+pts+[v(ib,-16),v(ib,0)],False); q=neu(glatt(q,False,60),False); u=np.linspace(0,1,len(q)); w=np.interp(u,np.linspace(.12,.88,len(br)),br); q[:,2]=np.maximum(0,q[:,2]); W.append(dict(art=art,name=name,ia=ia,ib=ib,p=q,w=w,spar=((ib-ia)%len(m))-len(q)))
    return m,W
def nah(m,p): p=tuple(p)+(0,)*(3-len(p)); return int(np.argmin((m[:,0]-p[0])**2+(m[:,1]-p[1])**2+6*(m[:,2]-p[2])**2))
def pruefe(t,m,W):
    o=[]; N=len(m)
    def bahn(p,zu,br,n):
        h=5; w=dreh(p,zu); k=(np.roll(w,-h)-np.roll(w,h)); 
        if zu: k=(k+math.pi)%(2*math.pi)-math.pi
        else: k[:h]=k[-h:]=0
        r=2*h/np.maximum(1e-4,abs(k)); j=int(np.argmin(r)); s=(np.roll(p[:,2],-3)-np.roll(p[:,2],3))/6
        if not zu: s[:4]=s[-4:]=0
        l=int(np.argmax(abs(s))); o.append(f"{n}: Radius min {r[j]:.0f} bei {p[j].round()} | steil {abs(s[l]):.2f} bei {p[l].round()}"+('  <<<' if r[j]<br/2+6 or abs(s[l])>.47 else ''))
    bahn(m,True,B,'Haupt'); [bahn(w['p'],False,w['w'].max(),w['name']+f" spart {w['spar']}") for w in W]
    teile=[(m,np.full(N,B),None)]+[(w['p'],w['w'],w) for w in W]
    for a in range(len(teile)):
        for b in range(a,len(teile)):
            p,wa,A=teile[a]; q,wb,Q=teile[b]; I=np.arange(0,len(p),5); J=np.arange(0,len(q),5); d=np.hypot(p[I,None,0]-q[None,J,0],p[I,None,1]-q[None,J,1]); hh=abs(p[I,None,2]-q[None,J,2]); bad=(d<(wa[I,None]+wb[None,J])/2+2)&(hh<14)
            if a==b: D=abs(I[:,None]-J[None]); D=np.minimum(D,N-D) if a==0 else D; bad&=D>60
            elif a==0:
                R=95; bad&=~((J[None]<R)&(np.abs((I[:,None]-Q['ia']+N//2)%N-N//2)<R+10)); bad&=~((len(q)-J[None]<R)&(np.abs((I[:,None]-Q['ib']+N//2)%N-N//2)<R+10))
            if bad.any(): x=np.argwhere(bad); y=x[len(x)//2]; o.append(f"  ENG {('Haupt' if A is None else A['name'])}/{('Haupt' if Q is None else Q['name'])}: {len(x)}x, z.B. {p[I[y[0]]].round()} {q[J[y[1]]].round()} <<<")
    X,Z=t['tisch']; 
    for p,w,_ in teile:
        r=np.maximum(abs(p[:,0])+w/2-X,abs(p[:,1])+w/2-Z)
        if r.max()>0: o.append(f"  RAND {r.max():.0f} bei {p[int(r.argmax())].round()} <<<")
    for c in t['cp']:
        i=nah(m,c)
        for w in W:
            if 0<(i-w['ia'])%N<(w['ib']-w['ia'])%N: o.append(f"  CHECKPOINT {c} liegt neben {w['name']} <<<")
    return o
if __name__=='__main__':
    for t in G: m,W=baue(t); print('==',t['name'],'Länge',len(m),'hoch',round(m[:,2].max())); print('\n'.join(pruefe(t,m,W)))
