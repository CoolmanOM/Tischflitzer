# Kachelbare Oberflächen: Tischdecke, Packpapier-Straße, Ausblick aus dem Fenster
import numpy as np, cv2
rng=np.random.default_rng(3)
def noise(n,cells,oct=4):
    o=np.zeros((n,n),np.float32);a=1
    for i in range(oct):
        c=cells*2**i
        if c>n: break
        g=rng.random((c,c)).astype(np.float32); g=np.pad(g,2,mode='wrap')
        k=cv2.resize(g,((c+4)*n//c,)*2,interpolation=cv2.INTER_CUBIC); p=2*n//c; o+=a*(k[p:p+n,p:p+n]-.5); a*=.55
    return o
def save(n,im): cv2.imwrite(n,cv2.cvtColor(np.clip(im*255,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
hexc=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],np.float32)
# Tischdecke: Leinen-Karo, 16 Einheiten je Kachel
n=1024; y,x=np.mgrid[0:n,0:n]; th=4
warp=(x//th+y//th)%2; bx=(x<n//2); by=(y<n//2)
base,dark=hexc('#f4ead6'),hexc('#3f8f87')
cx=np.where(bx,1.,0.); cy=np.where(by,1.,0.)
pick=(np.where(warp==0,cx,cy)*.3+(cx+cy)/2*.7)[...,None]*.93
im=base*(1-pick)+dark*pick
s=np.sin(x/th*np.pi)*np.sin(y/th*np.pi); im*=1+.10*np.abs(s)[...,None]-.05
im*=1+(noise(n,64,3)*.10+noise(n,4,3)*.06)[...,None]
# feine Zierlinie
for c in (n//4,): 
    for ax in (x,y):
        m=(np.abs(ax-n*3//4)<5)[...,None]; im=np.where(m,im*.5+hexc('#d9694a')*.5,im)
save('bl/cloth.png',im)
# Straße: Packpapier mit gedruckten Rändern; quer 15,6, längs 20 Einheiten
w,h=1024,1024; im=np.ones((h,w,3),np.float32)*hexc('#c99a62')
fib=np.zeros((h,w),np.float32)
for i in range(5200):
    px,py=rng.integers(0,w),rng.integers(0,h); a=rng.normal(0,.5); l=rng.integers(8,46); c=float(rng.choice([-1,1])*rng.random()*.13)
    for oy in (0,-h,h): cv2.line(fib,(int(px),int(py+oy)),(int(px+np.cos(a)*l),int(py+oy+np.sin(a)*l)),c,1,cv2.LINE_AA)
im*=1+(fib+noise(n,6,5)*.16+noise(n,128,2)*.08)[...,None]
# feine Wellpappe-Rillen
im*=1+(np.sin(y/ h*np.pi*2*40)*.018)[...,None]
u=x/w; v=y/h; edge=np.minimum(u,1-u); wob=noise(n,8,3)*.004
paint=lambda im,m,c,op: im*(1-(m*op)[...,None])+c*(1+noise(n,32,3)*.12)[...,None]*(m*op)[...,None]
sm=lambda a,b,t: np.clip((t-a)/(b-a),0,1)
band=sm(.012,.016,edge+wob)*(1-sm(.075,.079,edge+wob)); red=((v*4)%1<.5)
wear=np.clip(1.15-np.abs(noise(n,24,4))*1.1,.55,1)
im=paint(im,band*red*wear,hexc('#d8492f'),.95); im=paint(im,band*(1-red)*wear,hexc('#fbf1dd'),.95)
line=(sm(.098,.101,edge+wob)*(1-sm(.108,.111,edge+wob))); im=paint(im,line*wear,hexc('#fbf1dd'),.8)
dash=(1-sm(.013,.016,np.abs(u-.5)+wob*.5))*np.maximum(sm(.06,.07,v)*(1-sm(.40,.41,v)),sm(.56,.57,v)*(1-sm(.90,.91,v))); im=paint(im,dash*wear,hexc('#fbf1dd'),.85)
save('bl/road.png',im)
# Ausblick: unscharfer Garten im Morgenlicht
W,H=1024,640; g=np.zeros((H,W,3),np.float32); t=np.linspace(0,1,H)[:,None,None]; g[:]=hexc('#bfe3f2')*(1-t)+hexc('#fff1cf')*t
for i in range(420):
    yy=int(H*(.42+rng.random()*.62)); c=[hexc(q) for q in('#6fa354','#8dbb62','#a9c96f','#4f8a4b','#c9d67a')][rng.integers(5)]*(.8+rng.random()*.4); cv2.circle(g,(int(rng.integers(0,W)),yy),int(18+rng.random()*70),[float(q) for q in c],-1,cv2.LINE_AA)
for i in range(90): cv2.circle(g,(int(rng.integers(0,W)),int(H*(.6+rng.random()*.4))),int(5+rng.random()*13),[float(q) for q in hexc(['#f2a7b5','#fff3d6','#f0b64a','#e9785a'][rng.integers(4)])],-1,cv2.LINE_AA)
g=cv2.GaussianBlur(g,(0,0),13); 
for i in range(60): 
    o=np.zeros_like(g); cv2.circle(o,(int(rng.integers(0,W)),int(rng.integers(int(H*.2),H))),int(9+rng.random()*20),(1.,.93,.7),-1,cv2.LINE_AA); g+=o*.09
save('bl/garden.png',cv2.GaussianBlur(g,(0,0),3))
