# Malt den Himmel jeder Rennstrecke als Rundbild: Verlauf, Haufenwolken mit Licht aus Sonnenrichtung, ferne Berge. Spalte = Winkel a mit Richtung (cos a, sin a) in (x, z)
import numpy as np, cv2, sys, os, json
sys.path.insert(0,'/home/claude/kart/bl'); IDS=sys.argv[1:] or ['spielberg','spa','zandvoort','portimao']
W,Hh=4096,1024; E0,E1=-4.,64.          # Höhenwinkel unten/oben
SON={'spielberg':(-.42,1.,.62),'spa':(-.72,1.,.38),'portimao':(-.55,1.,-.40),'zandvoort':(-1.,.27,-.34)}
rgb=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],np.float32)/255
def fbm(r,h,w,gr,okt=5,per=False):
    s=np.zeros((h,w),np.float32); a=1.;t=0
    for o in range(okt):
        gh=max(2,int(h/gr)+2); gw=max(3,int(round(w/gr))); g=r.normal(size=(gh,gw)).astype(np.float32); g=np.hstack([g,g[:,:3]]) if per else np.hstack([g,r.normal(size=(gh,3)).astype(np.float32)]); X,Y=np.meshgrid(np.arange(w,dtype=np.float32)/w*gw+(1 if per else .5),np.arange(h,dtype=np.float32)/gr+.5); s+=a*cv2.remap(np.hstack([g[:,-4:-3],g]) if per else g,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); t+=a*a;a*=.52;gr/=2.03
        if gr<1.5: break
    return s/np.sqrt(t)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
C={ # Horizont, Mitte, oben, Wolke hell, Wolke Schatten, Wolken (Zahl), Dunst
 'spielberg':('#cfe6f5','#7fbdec','#3f86d2','#ffffff','#b9cbe0',15,'#c3dcee'),
 'spa':('#d3e6f2','#86bfe8','#4a8ed2','#ffffff','#b4c5d8',13,'#c6dae6'),
 'portimao':('#f0e6d0','#93c6e6','#3f8ccc','#fffaf0','#d3cdc8',9,'#e8dcc4'),
 'zandvoort':('#ffcf7a','#f3a878','#7d86b8','#ffd79a','#a9789a',17,'#f7b878')}
for ID in IDS:
    r=np.random.default_rng({'spielberg':21,'spa':22,'portimao':27,'zandvoort':25}[ID]); k=C[ID]; c0,c1,c2,wh,ws=map(rgb,k[:5]); hz=rgb(k[6]); el=np.linspace(E1,E0,Hh,dtype=np.float32)[:,None]; az=((np.arange(W,dtype=np.float32)+.5)/W-.5)*2*np.pi; s=np.array(SON[ID]); s=s/np.linalg.norm(s); sa=np.arctan2(s[2],s[0]); se=np.degrees(np.arcsin(s[1]))
    e=np.repeat(np.maximum(el,0),W,1); t1=sm(0,22,e)[:,:,None]; t2=sm(14,62,e)[:,:,None]; A=np.repeat(az[None],Hh,0); im=(c0*(1-t1)+c1*t1)*(1-t2)+c2*t2
    er=np.radians(np.repeat(el,W,1)); ck=np.clip(np.cos(er)*np.cos(A-sa)*np.cos(np.radians(se))+np.sin(er)*np.sin(np.radians(se)),-1,1); win=np.degrees(np.arccos(ck))
    if ID=='zandvoort':
        gg=np.exp(-(win/34)**1.3)[:,:,None]; im=im*(1-gg*.75)+rgb('#ffc45a')*gg*.75; g2=np.exp(-(win/9)**1.4)[:,:,None]; im=im*(1-g2)+rgb('#fff0b8')*g2; gegen=sm(70,170,win)[:,:,None]*sm(30,0,e)[:,:,None]; im=im*(1-gegen*.55)+rgb('#c98fa8')*gegen*.55
    else: gg=np.exp(-(win/26)**1.2)[:,:,None]*.45; im=im*(1-gg)+gg*rgb('#ffffff' if ID!='portimao' else '#fff3d6')
    # Schleierwolken
    v=fbm(r,Hh,W,300,6,True); v2=fbm(r,Hh,W,90,4,True); ci=np.clip(cv2.GaussianBlur(v,(0,0),1)*.6+v2*.2-(.62 if ID!='zandvoort' else .2),0,1)*sm(8,26,e)*sm(66,40,e)*(.45 if ID!='zandvoort' else .75); cc=(wh if ID!='zandvoort' else rgb('#ffb58a')); im=im*(1-ci[:,:,None])+cc*ci[:,:,None]
    # Haufenwolken, von hinten (tief) nach vorn
    px=W/360; L=[(r.random()*360-180,1) for _ in range(k[5])]; L=[((i+.25+.5*r.random())/k[5]*360-180,(3.5+26*r.random()**1.35)) for i in range(k[5])]; L.sort(key=lambda q:q[1])
    for a0,e0 in L:
        if ID=='zandvoort' and abs((a0-np.degrees(sa)+180)%360-180)<24 and e0<24: continue
        gr=(9+13*r.random())*(.55+e0/26); bw=int(gr*2.6*px); bh=int(gr*1.25*px); u0=(a0+180)*px; v0=(E1-e0)*Hh/(E1-E0); X,Y=np.meshgrid(np.arange(bw,dtype=np.float32),np.arange(bh,dtype=np.float32)); base=bh*.74; F=np.full((bh,bw),-9.,np.float32); n=int(16+r.integers(0,12)); R0=gr*px*.36
        for q in range(n):
            tt=(q+.5)/n*2-1; x=bw/2+tt*bw*.36+r.normal()*R0*.2; rr=R0*(1-.62*abs(tt)**1.5)*(.55+.55*r.random()); y=base-rr*(.35+.9*r.random()*(1-abs(tt))); F=np.maximum(F,1-np.hypot(X-x,(Y-y)*1.08)/rr)
        N=fbm(r,bh,bw,R0*.55,6); d=F+.24*N; boden=np.clip((base+N*R0*.05-Y)/(R0*.16),-1,1); d=np.minimum(d,boden*.7+.05); d=cv2.GaussianBlur(d,(0,0),.8); al=sm(.02,.24,d)*.97
        da=np.radians(a0)-sa; lx=np.sin(-da)*np.cos(np.radians(se)); ly=np.sin(np.radians(max(se-e0*.3,6 if ID=='zandvoort' else 25))); ln=np.hypot(lx,ly)+1e-6; off=R0*.42; M=np.float32([[1,0,-lx/ln*off],[0,1,ly/ln*off]]); ds=cv2.GaussianBlur(np.maximum(d,0),(0,0),R0*.10); dl=cv2.warpAffine(ds,M,(bw,bh),borderMode=cv2.BORDER_CONSTANT); li=np.clip(.62+(ds-dl)*1.5+.10*N,0,1); hoch=np.clip((base-Y)/(R0*1.3),0,1); li=np.clip(li*(.55+.55*hoch)+.10,0,1)
        naeh=np.exp(-(np.degrees(np.arccos(np.clip(np.cos(np.radians(e0))*np.cos(da)*np.cos(np.radians(se))+np.sin(np.radians(e0))*np.sin(np.radians(se)),-1,1)))/40)**2)
        hell,dunk=wh,ws
        if ID=='zandvoort': hell=wh*(1-naeh)+rgb('#fff0c0')*naeh; dunk=ws*(1-naeh)+rgb('#d98a6a')*naeh; li=np.clip(li+naeh*.25*sm(.4,.05,d),0,1)
        col=dunk*(1-li[:,:,None])+hell*li[:,:,None]; du=.62*np.exp(-e0/9); col=col*(1-du)+(hz if ID!='zandvoort' else rgb('#ffbf80'))*du; al=al*(1-.25*np.exp(-e0/6))
        x0=int(u0-bw/2); y0=int(v0-base); ys=np.arange(bh)+y0; ok=(ys>=0)&(ys<Hh); xs=(np.arange(bw)+x0)%W; ix=np.ix_(ys[ok],xs); im[ix]=im[ix]*(1-al[ok][:,:,None])+col[ok]*al[ok][:,:,None]
    if ID=='zandvoort': sc=sm(2.5,2.2,win)[:,:,None]; im=im*(1-sc)+rgb('#fffbe6')*sc
    dn=(np.exp(-np.maximum(el,0)/3.2)*.55)[:,:,None]; im=im*(1-dn)+hz*dn
    # Ferne Bergketten
    def kette(hoehe,ampl,farbe,fr,sd,maske=None,rauh=.5):
        q=np.random.default_rng(sd); y=np.zeros(W); amp=1.
        for o in range(6):
            f=fr*2**o; y+=amp*np.sin(f*az+q.random()*6.283)*(.6+.4*np.sin((f//2+1)*az+q.random()*6.28)); amp*=rauh
        y=hoehe+ampl*y; y=y*(maske if maske is not None else 1); m=sm(-.06,.06,y[None]-el); f=rgb(farbe); t=np.clip((y[None]-el)/3.5,0,1)[:,:,None]; global im; im=im*(1-m[:,:,None])+(f*(1-t*.55)+hz*t*.55)*m[:,:,None]
    nord=.5-.5*np.sin(az)       # z negativ = Norden im Bild
    if ID=='spielberg': kette(3.4,1.2,'#a9c6df',3,1,.55+.6*nord,.58); kette(2.4,.9,'#8fb2cc',4,2,.6+.5*nord,.55); kette(1.5,.6,'#7ba394',5,3,None,.5)
    if ID=='spa': kette(1.6,.5,'#a3c0cc',3,4,None,.42); kette(1.0,.4,'#86aa9c',4,5,None,.42)
    land=.5+.5*np.cos(az)       # Meer liegt bei x negativ
    if ID=='portimao': kette(1.9,.8,'#b3bdbd',3,6,sm(.25,.6,land),.5); kette(1.2,.6,'#a8aa8c',4,7,sm(.25,.6,land),.48)
    if ID=='zandvoort': kette(.5,.25,'#a57f86',9,8,sm(.35,.6,land),.6)
    if ID in('portimao','zandvoort'):       # Meer bis zum Horizont
        ms=sm(.05,-.05,np.repeat(el,W,1))*sm(.42,.3,land)[None]; sea=rgb('#5f9fc0' if ID=='portimao' else '#b98a80'); 
        im=im*(1-ms[:,:,None])+sea*ms[:,:,None]
    im+=(r.random((Hh,W,1))-.5)/255; im=np.clip(im,0,1); O=f'/home/claude/tischflitzer/assets/{ID}/'; os.makedirs(O,exist_ok=True); cv2.imwrite(O+'himmel.webp',(im[:,:,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
    # Umgebung für Spiegelungen
    G={'spielberg':'#6f9a4a','spa':'#5a8242','portimao':'#a8955c','zandvoort':'#8f7a55'}[ID]; U=np.zeros((256,512,3),np.float32); ee=90-(np.arange(256)+.5)/256*180
    for y,q in enumerate(ee): U[y]=cv2.resize(im[int(np.clip((E1-min(q,E1-.1))/(E1-E0)*Hh,0,Hh-1))][None],(512,1),interpolation=cv2.INTER_AREA)[0] if q>0 else rgb(G)*(.8+.2*np.exp(q/8))*.9
    aa=((np.arange(512)+.5)/512-.5)*2*np.pi; er=np.radians(ee)[:,None]; wi=np.degrees(np.arccos(np.clip(np.cos(er)*np.cos(aa[None]-sa)*np.cos(np.radians(se))+np.sin(er)*np.sin(np.radians(se)),-1,1))); sg=sm(9,4,wi)[:,:,None]; U=U*(1-sg)+sg*np.array([1,1,.95]); cv2.imwrite(O+'umgebung.webp',(U[:,:,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
    print(ID,os.path.getsize(O+'himmel.webp')//1024,'KB')
