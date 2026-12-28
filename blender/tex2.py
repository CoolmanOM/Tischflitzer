# Oberflächen für Schreibtisch, Werkbank und Geburtstagstafel
exec(open('bl/tex.py').read().split('# Tischdecke')[0])
sm=lambda a,b,t: np.clip((t-a)/(b-a),0,1)
paint=lambda im,m,c,op=1: im*(1-(m*op)[...,None])+(c if isinstance(c,np.ndarray) and c.ndim==3 else hexc(c))*(m*op)[...,None]
def fibers(n,cnt,l0,l1,amp,ang=None):
    f=np.zeros((n,n),np.float32)
    for i in range(cnt):
        px,py=rng.integers(0,n,2); a=(rng.random()*6.28 if ang is None else rng.normal(ang,.05)); l=rng.integers(l0,l1); c=float(rng.choice([-1,1])*rng.random()*amp)
        for ox in(0,-n,n):
            for oy in(0,-n,n): cv2.line(f,(int(px+ox),int(py+oy)),(int(px+ox+np.cos(a)*l),int(py+oy+np.sin(a)*l)),c,1,cv2.LINE_AA)
    return f
def planks(n,k,c1,c2,gap,rough,knots=5):
    # Bretter, waagerecht gemasert, kachelbar
    im=np.zeros((n,n,3),np.float32); y,x=np.mgrid[0:n,0:n]; h=n//k
    for b in range(k):
        g=noise(n,4,5); g=cv2.resize(np.roll(g,int(rng.integers(0,n)),0)[:h//6+2],(n,h),interpolation=cv2.INTER_CUBIC); w=noise(n,3,3)[:h]*40; yy=np.arange(h)[:,None]
        ring=.5+.5*np.sin((yy*.16+w+g*9)); t=np.clip(.45+g*.9+(ring-.5)*.28+rng.normal(0,.09),0,1)[...,None]; im[b*h:(b+1)*h]=hexc(c1)*(1-t)+hexc(c2)*t
        for _ in range(int(rng.integers(0,knots))):
            cx,cy=int(rng.integers(60,n-60)),b*h+int(rng.integers(h*.25,h*.75)); d=np.sqrt(((x-cx)/2.0)**2+(y-cy)**2); q=np.exp(-(d/(n*.007))**2); im*=1-(.5*q+.12*np.exp(-(d/(n*.02))**2)*(.5+.5*np.sin(d*.6)))[...,None]
    im*=1+(fibers(n,n*3,20,160,rough,0)+noise(n,128,2)*rough)[...,None]
    e=np.minimum(y%h,h-1-y%h); im*=(1-.75*(1-sm(0,gap,e)))[...,None]*(1+.10*(np.exp(-((e-gap*2)/gap)**2)))[...,None]; return im
def lines(n,wob,red,c1,c2,a,b,wear,k=4,slant=0):
    # Randstreifen + Mittellinie
    y,x=np.mgrid[0:n,0:n]; u=x/n; v=y/n; e=np.minimum(u,1-u); band=sm(a,a+.004,e+wob)*(1-sm(b,b+.004,e+wob)); m=((v*k+e*slant)%1<.5); return u,v,e,band,m
# --- Schreibtisch: Eiche, dunkelblauer Tonkarton mit Kreidelinien
n=2048; save('bl/t_schreibtisch.png',planks(n,5,'#a8703c','#d6a266',5,.10))
n=1024; im=np.ones((n,n,3),np.float32)*hexc('#56749b'); im*=1+(fibers(n,5000,5,26,.16)+noise(n,5,5)*.22+noise(n,160,2)*.12)[...,None]
wob=noise(n,8,3)*.004; chalk=np.clip(.95-np.abs(noise(n,60,3))*.8-(rng.random((n,n))<.10)*.25,.45,1).astype(np.float32); u,v,e,band,m=lines(n,wob,0,0,0,.013,.075,1)
im=paint(im,band*m*chalk,'#f6c445',.95); im=paint(im,band*(1-m)*chalk,'#fdf8ec',.95); im=paint(im,sm(.098,.101,e+wob)*(1-sm(.108,.111,e+wob))*chalk,'#fdf8ec',.75)
dash=lambda:(1-sm(.012,.016,np.abs(u-.5)+wob*.5))*np.maximum(sm(.06,.07,v)*(1-sm(.40,.41,v)),sm(.56,.57,v)*(1-sm(.90,.91,v)))
im=paint(im,dash()*chalk,'#fdf8ec',.85); save('bl/r_schreibtisch.png',im)
# --- Werkbank: grobe Bohlen mit Kratzern und Farbspritzern, Schleifpapier mit Warnband
n=2048; im=planks(n,4,'#7c5230','#b98a56',8,.16,8); sc=fibers(n,170,60,420,.4); im*=1+np.minimum(sc,0)[...,None]*.9
for i in range(46):
    c=['#d8492f','#ffc928','#3a86b8','#f4efe2','#4d8a5b'][int(rng.integers(5))]; cx,cy=[int(q) for q in rng.integers(70,n-70,2)]; ms=np.zeros((n,n),np.float32); cv2.circle(ms,(cx,cy),int(5+rng.random()**2*26),1.,-1,cv2.LINE_AA)
    for j in range(int(rng.integers(2,8))): a=rng.random()*6.28; d=20+rng.random()*46; cv2.circle(ms,(int(cx+np.cos(a)*d),int(cy+np.sin(a)*d)),int(1+rng.random()*5),1.,-1,cv2.LINE_AA)
    im=paint(im,ms*np.clip(1-np.abs(noise(n,24,2))*.9,.3,1),c,.85)
save('bl/t_werkbank.png',im)
n=1024; g=rng.random((n,n)).astype(np.float32); g=cv2.GaussianBlur(np.pad(g,8,mode='wrap'),(0,0),.8)[8:-8,8:-8]; im=np.ones((n,n,3),np.float32)*hexc('#5d5852'); im*=1+((g-.5)*1.5+noise(n,5,4)*.22)[...,None]; im+=((g>.80)*.10)[...,None]
wob=noise(n,8,3)*.003; wear=np.clip(1.2-np.abs(noise(n,24,4))*1.2,.5,1); u,v,e,band,m=lines(n,wob,0,0,0,.010,.084,1,k=5,slant=5)
im=paint(im,band*m*wear,'#ffc421',.96); im=paint(im,band*(1-m)*wear,'#25221f',.96); im=paint(im,dash()*wear,'#f8efd9',.88); save('bl/r_werkbank.png',im)
# --- Geburtstagstafel: Punktedecke, Schokoladenguss mit Zuckerrand und Streuseln
n=1024; y,x=np.mgrid[0:n,0:n]; im=np.ones((n,n,3),np.float32)*hexc('#7ccbc4'); lin=np.sin(x/4*np.pi)*np.sin(y/4*np.pi); dots=np.zeros((n,n),np.float32)
for cx,cy,c in((256,256,'#fff8ec'),(768,768,'#fff8ec'),(768,256,'#ffc9d3'),(256,768,'#ffe08a')): d=np.hypot(x-cx,y-cy); im=paint(im,1-sm(88,92,d),c,.96); im=paint(im,sm(104,107,d)*(1-sm(111,114,d)),'#fff8ec',.5)
im*=1+(np.abs(lin)*.09-.045+noise(n,64,3)*.09+noise(n,4,3)*.05)[...,None]; save('bl/t_torte.png',im)
im=np.ones((n,n,3),np.float32)*hexc('#643b29'); im*=1+(noise(n,4,4)*.30+noise(n,32,3)*.10)[...,None]; wob=noise(n,6,3)*.016+np.sin(y/n*np.pi*2*7)*.006; u,v,e,band,m=lines(n,wob,0,0,0,-.1,.078,1)
k=(np.sin(v*np.pi*2*4)>0); ic=1-sm(.074,.080,e+wob); shade=1-.16*np.exp(-((e+wob-.080)/.006)**2); im*=shade[...,None]; im=paint(im,ic*k,'#ff9db4'); im=paint(im,ic*(1-k),'#fff4e2'); im*=(1+.10*np.exp(-((e+wob-.066)/.008)**2)*ic)[...,None]
im=paint(im,dash(),'#fff0da',.92)
for i in range(330):
    c=['#ff7f9f','#ffd45e','#8fd8c8','#fff4e2','#8ab6f0','#ff9a56'][int(rng.integers(6))]; px,py=int(rng.integers(100,n-100)),int(rng.integers(0,n)); a=rng.random()*6.28; ms=np.zeros((n,n),np.float32); q=(int(np.cos(a)*9),int(np.sin(a)*9))
    if rng.random()<.45 and abs(px-512)>30: 
        cv2.line(im,(px+2,py+3),(px+q[0]+2,py+q[1]+3),(.2,.1,.06),6,cv2.LINE_AA); cv2.line(im,(px,py),(px+q[0],py+q[1]),[float(t) for t in hexc(c)],6,cv2.LINE_AA)
save('bl/r_torte.png',im)
import shutil; shutil.copy('bl/cloth.png','bl/t_kueche.png'); shutil.copy('bl/road.png','bl/r_kueche.png')
g=cv2.cvtColor(cv2.imread('bl/garden.png'),cv2.COLOR_BGR2RGB).astype(np.float32)/255
for nme,t in(('kueche',(1,1,1)),('schreibtisch',(1.22,.86,.62)),('werkbank',(1.02,1,.9)),('torte',(.98,1.03,1.08))): save(f'bl/g_{nme}.png',g*np.array(t,np.float32))
