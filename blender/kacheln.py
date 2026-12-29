# Gemeinsame Kacheln: Körnung (rot Gras, grün Kies, blau Asphalt) und Asphaltband
import numpy as np, cv2, os
r=np.random.default_rng(2); O='/home/claude/tischflitzer/assets/land/'; os.makedirs(O,exist_ok=True); n=512
def weich(a,s): return cv2.GaussianBlur(np.pad(a,64,mode='wrap'),(0,0),s)[64:-64,64:-64]
nrm=lambda a:(a-a.mean())/a.std()
g=np.zeros((n*2,n*2),np.float32)
G=np.full((n,n),.42,np.float32); big=np.zeros((n*3,n*3),np.float32)
for k in range(9000):
    x,y=r.random(2)*n; w=r.normal()*.55-np.pi/2; l=7+r.random()*17; c=.25+.75*r.random()
    for ox in(0,n) if x<30 or x>n-30 else (0,):
        for oy in(0,n) if y<30 or y>n-30 else (0,):
            X=x+(ox if x<30 else -ox); Y=y+(oy if y<30 else -oy); cv2.line(G,(int(X*8),int(Y*8)),(int((X+np.cos(w)*l)*8),int((Y+np.sin(w)*l)*8)),float(c),1 if k%3 else 2,cv2.LINE_AA,3)
G=G/weich(G,24); G=.5+.24*nrm(G)
K=np.zeros((n,n),np.float32)
for k in range(5200):
    x,y=r.random(2)*n; R=2+r.random()**2*5.5; c=.3+.7*r.random()
    for ox in(-n,0,n):
        for oy in(-n,0,n):
            if -9<x+ox<n+9 and -9<y+oy<n+9: cv2.ellipse(K,(int(x+ox),int(y+oy)),(int(R)+1,int(R*.75)+1),r.random()*180,0,360,.12,-1,cv2.LINE_AA); cv2.ellipse(K,(int(x+ox-R*.15),int(y+oy-R*.2)),(max(1,int(R*.85)),max(1,int(R*.6))),r.random()*180,0,360,float(c),-1,cv2.LINE_AA)
K=.5+.22*nrm(K); A=weich(r.normal(size=(n,n)).astype(np.float32),.9); A=nrm(A)+1.4*(weich((r.random((n,n))>.985).astype(np.float32),.8)*8)-.5*nrm(weich(r.normal(size=(n,n)).astype(np.float32),14)); A=.5+.17*nrm(A)
im=np.clip(np.dstack([A,K,G]),0,1); cv2.imwrite(O+'korn.png',(im*255).astype(np.uint8)); print(os.path.getsize(O+'korn.png')//1024,'KB')
# Asphaltband 1024 quer x 2048 längs: Ideallinie, Reifenspuren, Nähte, weiße Ränder
w,h=1024,2048; x=(np.arange(w)+.5)/w; a=np.full((h,w),.255,np.float32)
def rau(s): q=r.normal(size=(h,w)).astype(np.float32); q=cv2.GaussianBlur(np.vstack([q,q,q]),(0,0),sigmaX=s[0],sigmaY=s[1])[h:2*h]; return nrm(q)
a*=1+.045*rau((1.1,1.1))+.05*rau((30,60))+.03*rau((3,90)); 
for m,b,t in((.35,.035,.20),(.62,.035,.20),(.42,.02,.10),(.55,.02,.10),(.48,.17,.13)): a*=1-t*np.exp(-((x-m)/b)**2)[None]*(1+.35*rau((2,160)))
for m in(.5,): d=np.exp(-((np.arange(w)-m*w)/2.2)**2); a*=1-.35*d[None]*(.7+.3*rau((1,20)))
for k in range(9):
    x0=r.uniform(.2,.75)*w; y0=r.uniform(.05,.6)*h; l=int(r.uniform(300,700)); s=r.uniform(-.09,.09)
    for e in(0,95): M=np.zeros((h,w),np.float32); pts=np.array([[x0+e+s*t+.00012*s*t*t,y0+t] for t in range(0,l,20)],np.int32); cv2.polylines(M,[pts],False,1.,13,cv2.LINE_AA); a*=1-.30*cv2.GaussianBlur(M,(0,0),2.5)
c=np.dstack([a*1.0,a*1.01,a*1.045]); 
for m in(.027,.973): d=np.clip(1.6-np.abs(np.arange(w)-m*w)/9,0,1)[None]*np.clip(.93+.07*rau((3,8)),.6,1); c=c*(1-d[:,:,None])+np.array([.80,.80,.78])*d[:,:,None]
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055); cv2.imwrite(O+'strasse.webp',(np.clip(srgb(c),0,1)[:,:,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82]); print(os.path.getsize(O+'strasse.webp')//1024,'KB')
