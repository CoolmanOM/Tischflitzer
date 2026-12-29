# Holz im Garten: Rinde, Astbahn, Steg, Latten, Besenstiele, Rechenstiele, Eisstiele (alles nahtlos kachelbar, v = Fahrtrichtung)
exec(open('/home/claude/kart/bl/tex.py').read().split('# Tischdecke')[0]); exec(open('/home/claude/kart/bl/tex2.py').read().split("# --- Schreibtisch: Eiche")[0].split("exec(open('bl/tex.py')")[1].split('\n',1)[1])
import numpy as np, cv2; O='/home/claude/kart/bl/garten/'; n=1024; Y,Xx=np.mgrid[0:n,0:n]; U=Xx/n; V=Y/n; r=np.random.default_rng(4); H=lambda c:hexc(c)
def zieh(cx,cy,okt=5,sd=None):      # Rauschen, längs gestreckt, kachelbar
    o=np.zeros((n,n),np.float32); a=1
    for i in range(okt):
        kx,ky=min(n//2,cx*2**i),min(n//2,max(1,cy*2**i)); g=r.random((ky,kx)).astype(np.float32); g=np.pad(g,2,mode='wrap'); k=cv2.resize(g,((kx+4)*n//kx,(ky+4)*n//ky),interpolation=cv2.INTER_CUBIC); o+=a*(k[2*n//ky:2*n//ky+n,2*n//kx:2*n//kx+n]-.5); a*=.55
    return o
def licht(h,st=1.,dx=1.,dy=.5): gx=(np.roll(h,-2,1)-np.roll(h,2,1)); gy=(np.roll(h,-2,0)-np.roll(h,2,0)); return np.clip(1+st*(gx*dx+gy*dy),.35,1.7)
def ao(h,s,k): b=cv2.GaussianBlur(np.tile(h,(3,3)).astype(np.float32),(0,0),s)[n:2*n,n:2*n]; return np.clip(1+(h-b)*k,.3,1.25)
def mi(a,b,t): t=np.clip(t,0,1)[...,None]; return H(a)*(1-t)+H(b)*t
def aus(name,im): save(O+name+'.png',np.clip(im,0,1)); print(name,'%.2f'%im.mean())
# Rinde: tiefe Furchen
w=zieh(4,3,3)*.10; f=np.zeros((n,n)); k=11; g=np.random.default_rng(2)
P=np.stack([g.random(150),g.random(150)],1); d=[]
for p in P: dx=(U+w-p[0]+.5)%1-.5; dy=(V+zieh(3,2,1)*.0-p[1]+.5)%1-.5; d.append(np.hypot(dx*3.4,dy))
d=np.sort(np.stack(d),0)[:2]; e=np.clip((d[1]-d[0])/.07,0,1); h=np.sqrt(e)*.8+zieh(40,8,4)*.55; im=mi('#5a4330','#a88a68',e*.75+zieh(30,6,4)*.6)*(licht(h,1.6)*ao(h,14,.7))[...,None]; mo=np.clip(noise(n,4,5)*2.4-.35,0,1); im=im*(1-mo[...,None]*.6)+mi('#5f7a34','#8aa84c',noise(n,40,3)+.5)*(licht(h,1.)[...,None])*mo[...,None]*.6; aus('rinde',im)
# Astbahn: glatt gefahrene Rinde mit Fasern, Astlöchern und Moos am Rand
F=zieh(60,3,4); L=zieh(9,2,4); im=mi('#9a7148','#cda274',.5+L*.9+F*.55); h=F*.8+zieh(130,5,2)*.35
for cx,cy,s in((.33,.27,.045),(.68,.74,.055),(.52,.05,.03)):
    dx=(U-cx+.5)%1-.5; dy=(V-cy+.5)%1-.5; q=np.hypot(dx,dy*.6)/s; im*=(1-.55*np.exp(-(q*.9)**2)-.16*np.exp(-(q/2.6)**2)*(.5+.5*np.sin(q*9)))[...,None]
riss=np.clip(.055-np.abs(zieh(8,2,3)),0,.055)/.055*(zieh(5,3,2)>.02); im*=(licht(h,1.1)*(1-.55*riss))[...,None]; e=np.minimum(U,1-U); mo=np.clip((.17-e+noise(n,6,5)*.17)/.09,0,1); im=im*(1-mo[...,None]*.9)+mi('#587331','#9bbb55',noise(n,48,4)*1.2+.5)*licht(noise(n,64,3),1.5)[...,None]*mo[...,None]*.9; aus('ast',im)
aus('steg',planks(n,7,'#8d765a','#c4aa84',5,.07,3)*1.02); aus('latten',np.rot90(planks(n,5,'#c08d55','#ecc78f',4,.05,4)).copy())
hz=planks(n,4,'#b9a58c','#f2e6d2',3,.06,3); g=hz.mean(2,keepdims=True); aus('holz',np.clip((hz*.35+g*.65)*1.12,0,1))
def rund(k,farbe,ring=None,name=''):
    im=np.zeros((n,n,3),np.float32); b=n/k; ma=np.rot90(planks(n,1,'#cfcfcf','#ffffff',0,.05,1)).mean(2)
    for i in range(k): m=(Xx>=i*b)&(Xx<(i+1)*b); im[m]=H(farbe[i%len(farbe)])
    t=((Xx%b)/b-.5)*2; z=np.sqrt(np.clip(1-t*t,0,1)); s=np.clip(.30+.62*z+.30*np.clip(-t*.75+z*.66,0,1)**1.2,0,1.25); gl=np.exp(-((t+.38)/.13)**2)*.16; im=im*(s*(ma*.6+.42))[...,None]+gl[...,None]
    if ring: im=ring(im,s,t)
    ab=np.clip(noise(n,18,4)*3-1.15,0,1)[...,None]; im=im*(1-ab*.55)+H('#d9b483')*s[...,None]*ab*.55; aus(name,im)
def rb(im,s,t):
    for i in range(0,7,2): m=(Xx>=i*n/7)&(Xx<(i+1)*n/7)&(np.abs((V-(.16+i*.11))%1)<.05); im[m]=H('#fff6e3')*s[m][:,None]
    return im
def rr(im,s,t):
    for y in(.11,.61): m=np.abs(V-y)<.045; q=((V-y)/.045); c=np.sqrt(np.clip(1-q*q,0,1)); im[m]=(H('#3f8f4a')*(.35+.8*c)[...,None]+(np.exp(-((q+.35)/.2)**2)*.2)[...,None])[m]; m2=(V-y>.045)&(V-y<.075); im[m2]*=(.45+.55*((V-y-.045)/.03))[m2][:,None]
    for y in(.11,.61):
        for i in range(6): d=np.hypot(U-(i+.5)/6,V-y); im[d<.011]=H('#cdd6cc'); 
    return im
rund(7,['#d8443a','#e6c391','#2f8f8c','#e6c391','#ffc93a','#e6c391','#4f86c8'],rb,'besen'); rund(6,['#c99a62','#b98850'],rr,'rechen')
im=np.zeros((n,n,3),np.float32); b=n/8; ma=planks(n,8,'#e6c48e','#fbe6bd',0,.04,1)
for i,c in enumerate(['#ff8c6b',None,'#63c3da',None,'#ffd05a',None,'#93d487',None]):
    m=(Y>=i*b)&(Y<(i+1)*b); im[m]=ma[m] if c is None else (H(c)*(ma.mean(2,keepdims=True)*.5+.58))[m]
ty=np.abs((Y%b)/b-.5)*2; tx=np.clip((np.abs(U-.5)*2-.94)/.06,0,1); q=np.sqrt(ty**2+0*tx); kante=np.clip((1-q)/.09,0,1)*np.clip((1-np.hypot(tx,ty*.99))/.10,0,1); s=.25+.75*np.sqrt(kante); s*=1+.10*np.exp(-((((Y%b)/b)-.2)/.08)**2); aus('stiele',im*s[...,None])
aus('putz',(1+noise(n,8,5)*.10+noise(n,150,2)*.06)[...,None]*np.array([.93,.93,.93]))
