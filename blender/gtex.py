# Garten-Oberflächen: echte kleine 3D-Haufen, von oben gerendert und nahtlos kachelbar; dazu Blätter, Farne, Gras mit Transparenz
import sys,time; sys.path.insert(0,'/home/claude/kart/bl'); from landlib import *; import cv2
O='/home/claude/kart/bl/garten/'; WAS=sys.argv[1].split(',') if len(sys.argv)>1 else ['mulch','laub','erde','gras','fels','sand','blaetter']; t0=time.time(); r=np.random.default_rng(5)
def szene(px,spp,alpha=False,breite=10,sonne=(-.55,.6,1.),stark=3.4,himmel=.85):
    sc=neu(); L=bpy.data.lights.new('s','SUN'); L.energy=stark; L.color=(1,.95,.86); L.angle=.12; o=bpy.data.objects.new('s',L); o.rotation_euler=Vector(sonne).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.90,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=himmel
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=breite; co=bpy.data.objects.new('c',c); co.location=(0,0,50); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=sc.render.resolution_y=px; sc.cycles.samples=spp; sc.render.film_transparent=alpha; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; return sc
def bild(sc,n): sc.render.filepath=O+n+'.png'; sc.render.image_settings.color_mode='RGBA' if sc.render.film_transparent else 'RGB'; bpy.ops.render.render(write_still=True); print(n,round(time.time()-t0),flush=True)
def col(l): return np.array([lin(c) for c in l])
def kachel(p,B=10,rand=1.2):     # Randobjekte auf die Gegenseite kopieren; liefert Indizes und neue Mitten
    I=[];Q=[]
    for dx in(-B,0,B):
        for dy in(-B,0,B): q=p+np.array([dx,dy,0]); m=(np.abs(q[:,0])<B/2+rand)&(np.abs(q[:,1])<B/2+rand); I.append(np.where(m)[0]); Q.append(q[m])
    return np.concatenate(I),np.concatenate(Q)
def spaene(N,n,lx,bx,h,farben,z,tilt=.25,B=10):   # kleine Klötze
    p=np.stack([r.uniform(-B/2,B/2,n),r.uniform(-B/2,B/2,n),r.uniform(*z,n)],1); a=r.random(n)*6.283; l=np.stack([np.cos(a),np.sin(a),r.normal(size=n)*tilt],1); l=norm(l); up=norm(np.stack([r.normal(size=n)*tilt,r.normal(size=n)*tilt,np.ones(n)],1)); b=norm(np.cross(up,l)); u=np.cross(l,b); L=r.uniform(*lx,n); W=r.uniform(*bx,n); H=r.uniform(*h,n); C=farben[r.integers(0,len(farben),n)]*r.uniform(.75,1.2,(n,1))
    i,q=kachel(p,B,lx[1]); l,b,u,L,W,H,C=(x[i] for x in(l,b,u,L,W,H,C)); e=lambda s,t,v:q+l*(L*.5*s)[:,None]*(1-.12*abs(t))+b*(W*.5*t)[:,None]+u*(H*.5*v)[:,None]
    for f in(((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)),((-1,1,-1),(-1,1,1),(1,1,1),(1,1,-1)),((-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)),((1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1))): N.add(np.stack([e(*g) for g in f],1),C)
def relief(f,mat,B=10,n=700):     # Höhenfeld, f(x,y) periodisch
    g=np.linspace(-B/2-.6,B/2+.6,n); X,Y=np.meshgrid(g,g); Z,C=f(X,Y); v=np.stack([X,Y,Z],2).reshape(-1,3); i=np.arange(n*n).reshape(n,n); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],2).reshape(-1,4); me=bpy.data.meshes.new('r'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(len(q),dtype=np.int32)*4); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); a=me.color_attributes.new('f','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.hstack([C.reshape(-1,3),np.ones((n*n,1))]).astype(np.float32).ravel()); me.materials.append(mat); o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o)
def welle(X,Y,sd,okt=(1,2,4,8,16),a0=.55,B=10):
    g=np.random.default_rng(sd); s=0; a=1
    for k in okt:
        for _ in range(5): m=g.integers(-k,k+1,2); m=m if m.any() else np.array([k,0]); s=s+a*np.sin(6.2832*(m[0]*X+m[1]*Y)/B+g.random()*6.283+1.1*np.sin(6.2832*(m[1]*X-m[0]*Y)/B+g.random()*6.283))/2.2
        a*=a0
    return s
def lerp(a,b,t): return np.array(lin(a))*(1-t[...,None])+np.array(lin(b))*t[...,None]
def laubhaufen(N,n,z,farben,gr=(.45,.95),B=10,platt=.25):
    p=np.stack([r.uniform(-B/2,B/2,n),r.uniform(-B/2,B/2,n),r.uniform(*z,n)],1); a=r.random(n)*6.283; s=r.uniform(*gr,n); C=farben[r.integers(0,len(farben),n)]*r.uniform(.7,1.2,(n,1)); up=norm(np.stack([r.normal(size=n)*platt,r.normal(size=n)*platt,np.ones(n)],1)); l=norm(np.cross(np.stack([np.cos(a),np.sin(a),0*a],1),up)); b=np.cross(up,l); i,q=kachel(p,B); l,b,up,s,C=(x[i] for x in(l,b,up,s,C)); blattform(N,q,l,b,up,s,C)
def blattform(N,q,l,b,up,s,C,breit=.27,bieg=.16,m=6):     # eine Fläche je Blatthälfte und Abschnitt
    t=np.linspace(0,1,m+1); w=np.sin(np.pi*np.minimum(1,t*.93+.03))**.75*breit
    P=lambda k,e:q+l*(s*(t[k]-.5))[:,None]+b*(s*w[k]*e)[:,None]+up*(s*(bieg*(abs(e)*w[k]/breit-(2*t[k]-1)**2*.8)))[:,None]
    for k in range(m):
        for e in(-1,1): f=.86 if e<0 else 1.04; N.add(np.stack([P(k,0),P(k+1,0),P(k+1,e),P(k,e)],1),C*f)
def steine(n,gr,farben,z=0,B=10,platt=.6):
    m=bpy.data.materials.get('stein') or bpy.data.materials.new('stein'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.7; b.inputs['Specular IOR Level'].default_value=.25; oi=nt.nodes.new('ShaderNodeObjectInfo'); nt.links.new(oi.outputs['Color'],b.inputs[0]); me=[]
    for k in range(5): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3); o=bpy.context.object; g=np.random.default_rng(k); [setattr(v,'co',v.co*(1+.16*math.sin(v.co.x*2.3+k)*math.cos(v.co.y*2.9+k*2)+.06*math.sin(v.co.z*6+k))) for v in o.data.vertices]; [setattr(f,'use_smooth',True) for f in o.data.polygons]; o.data.materials.append(m); me.append(o.data); bpy.data.objects.remove(o)
    p=np.stack([r.uniform(-B/2,B/2,n),r.uniform(-B/2,B/2,n),np.full(n,z)],1); s=gr[0]+(gr[1]-gr[0])*r.random(n)**2.5; a=r.random(n)*6.3; f=farben[r.integers(0,len(farben),n)]*r.uniform(.8,1.15,(n,1)); i,q=kachel(p,B)
    for j,c in zip(i,q): o=bpy.data.objects.new('s',me[j%5]); o.location=c; o.scale=(s[j],s[j]*(.65+.3*((j*7)%10)/10),s[j]*platt); o.rotation_euler=(0,0,a[j]); o.color=(*f[j],1); bpy.context.scene.collection.objects.link(o)
if 'mulch' in WAS:
    sc=szene(1024,48); m=blattmat('m',.0); relief(lambda X,Y:(welle(X,Y,1)*.05-.12,lerp('#4a3020','#5f4029',np.clip(welle(X,Y,2)*.5+.5,0,1))),m); N=Netz(); F=col(['#a8713f','#8f5c34','#bf8a55','#754a2a','#cf9f69','#9a6a42','#5f3c24']); spaene(N,2600,(.35,1.25),(.10,.34),(.03,.10),F,(-.06,.22),.22); spaene(N,2600,(.12,.4),(.04,.12),(.02,.05),F,(-.05,.24),.35); N.objekt('m',m); bild(sc,'mulch')
if 'laub' in WAS:
    sc=szene(1024,48); m=blattmat('m',.12); relief(lambda X,Y:(welle(X,Y,3)*.10-.14,lerp('#4b3a26','#6b5434',np.clip(welle(X,Y,4)*.5+.5,0,1))),m); N=Netz(); laubhaufen(N,820,(-.05,.25),col(['#a8803f','#8f6a35','#b99148','#7d5a30','#96883f','#c0823a','#6d7a35'])); N.objekt('l',m); K=Netz(); spaene(K,90,(.5,1.7),(.04,.09),(.04,.08),col(['#5d452e','#75583b']),(.1,.25),.12); K.objekt('k',m)
    G=Netz(); n=1500; p=np.stack([r.uniform(-5,5,n),r.uniform(-5,5,n),r.uniform(.05,.2,n)],1); h=welle(p[:,0],p[:,1],9,(1,2)); p=p[h>.25]; i,q=kachel(p); a=r.random(len(q))*6.3; G.karte(q,norm(np.stack([np.cos(a),np.sin(a),.8+0*a],1)),np.stack([-np.sin(a),np.cos(a),0*a],1),np.full(len(q),.5),np.full(len(q),.07),col(['#7da043','#94b552','#66893a'])[r.integers(0,3,len(q))]); G.objekt('g',m); bild(sc,'laub')
if 'erde' in WAS:
    sc=szene(1024,48); m=blattmat('m',0); relief(lambda X,Y:(welle(X,Y,5,(2,4,8,16,32),.62)*.10,lerp('#9a744a','#b9946a',np.clip(welle(X,Y,6)*.45+.5+.12*welle(X,Y,7,(24,40)),0,1))),m,n=1100); steine(230,(.05,.24),col(['#b9b0a0','#a49a8a','#cdc4b2','#94887a','#b39a7c']),.05); steine(900,(.02,.06),col(['#a07c52','#8a6843','#c4b49a']),.07); N=Netz(); spaene(N,60,(.2,.8),(.03,.06),(.03,.05),col(['#75583b','#8d6b45']),(.12,.18),.05); N.objekt('z',m); bild(sc,'erde')
if 'gras' in WAS:
    sc=szene(1024,40,himmel=1.0); m=blattmat('m',.25); relief(lambda X,Y:(welle(X,Y,8)*.08-.35,lerp('#48602a','#5d7434',np.clip(welle(X,Y,9)*.5+.5,0,1))),m); N=Netz(); n=26000; p=np.stack([r.uniform(-5,5,n),r.uniform(-5,5,n),r.uniform(-.3,.02,n)],1); w=welle(p[:,0],p[:,1],10,(1,2,3)); a=r.random(n)*6.3; i,q=kachel(p); a=a[i]; w=w[i]; k=len(q); st=r.uniform(.35,1.5,k); l=norm(np.stack([np.cos(a),np.sin(a),st],1)); b=norm(np.stack([-np.sin(a),np.cos(a),0*a],1)); C=mix(lin('#5f8a30'),lin('#a6c653'),np.clip(.45+.3*w+r.normal(size=k)*.2,0,1)); C[r.random(k)<.05]=lin('#c2b468'); N.karte(q+l*.3,l,b,r.uniform(.5,1.0,k),r.uniform(.05,.09,k),C); N.objekt('g',m)
    G=Netz(); n=900; p=np.stack([r.uniform(-5,5,n),r.uniform(-5,5,n),r.uniform(.2,.4,n)],1); p=p[welle(p[:,0],p[:,1],11,(1,2,3))>.35]; i,q=kachel(p); 
    for j in range(3): a=(i*1.7)%6.3+j*2.094; l=np.stack([np.cos(a),np.sin(a),.15+0*a],1); l=norm(l); b=np.stack([-np.sin(a),np.cos(a),0*a],1); blattform(G,q+l*.11,l,b,np.tile([0,0,1.],(len(q),1)),np.full(len(q),.24),np.tile(col(['#6fa044']),(len(q),1))*1.05,.45,.1,4)
    G.objekt('k',m); bild(sc,'gras')
if 'fels' in WAS:
    sc=szene(1024,40); m=blattmat('m',0)
    def f(X,Y):
        g=np.random.default_rng(3); P=g.uniform(-5,5,(34,2)); d=[]; 
        for q in P: dx=(X+welle(X,Y,12)*.25-q[0]+5)%10-5; dy=(Y+welle(X,Y,13)*.25-q[1]+5)%10-5; d.append(np.hypot(dx,dy*1.35))
        d=np.sort(np.stack(d),0); e=np.clip((d[1]-d[0])/.35,0,1); z=np.sqrt(e)*.42+welle(X,Y,14,(2,4,8,16,32),.6)*.10; mo=np.clip(welle(X,Y,15,(1,2,4,8))*1.3-.25,0,1)*np.clip(1.2-e*.4,0,1); C=lerp('#857c6e','#aaa191',np.clip(e*.75+.2*welle(X,Y,16,(4,8,16)),0,1)); return z,C*(1-mo[...,None]*.75)+np.array(lin('#6f8a3c'))*mo[...,None]*.75
    relief(f,m,n=1100); bild(sc,'fels')
if 'sand' in WAS:
    sc=szene(1024,40,sonne=(-.8,.6,.8)); m=blattmat('m',0); relief(lambda X,Y:(np.sin(6.2832*(Y*7/10)+welle(X,Y,17,(1,2,3))*1.5)*.045+welle(X,Y,18,(4,8,16,32,64),.75)*.03,lerp('#d3ab6c','#ecd09a',np.clip(.5+.28*welle(X,Y,19,(1,2,4))+.25*welle(X,Y,20,(50,80)),0,1))),m,n=1100); steine(46,(.03,.10),col(['#fff1dd','#c9b08c','#e8cfc0','#b59c7c']),.05); bild(sc,'sand')
if 'blaetter' in WAS:            # Atlas 4x4 Felder zu je 512
    sc=szene(2048,48,True,breite=8,sonne=(-.35,.75,1.1),stark=2.7,himmel=1.05); m=blattmat('bl',.32); M=lambda i,j:np.array([-3+2*i,3-2*j,0.])
    def zweig(c,F,n,s,seite=.62,stiel='#6f5235',R=.86):       # Zweig mit Blättern, füllt das Feld rund
        N=Netz(); 
        for w in range(7):
            a0=w/7*6.283+r.random()*.5; le=R*(.72+.3*r.random()); pts=[c+np.array([math.cos(a0)*le*t+.06*math.sin(t*5+w),math.sin(a0)*le*t+.05*math.cos(t*4+w),-.15+.12*t]) for t in np.linspace(0,1,6)]; N.rohr(pts,[.018*(1-t*.8) for t in np.linspace(0,1,6)],lin(stiel),5)
            k=n//7; t=(np.arange(k)+.5)/k; p=np.stack([np.interp(t,np.linspace(0,1,6),[q[d] for q in pts]) for d in range(3)],1); sg=np.where(np.arange(k)%2,1,-1); a=a0+sg*(seite+r.normal(size=k)*.25); l=norm(np.stack([np.cos(a),np.sin(a),r.normal(size=k)*.3+.1],1)); up=norm(np.stack([r.normal(size=k)*.4,r.normal(size=k)*.4+.15,np.ones(k)],1)); b=norm(np.cross(up,l)); up=np.cross(l,b); g=s*r.uniform(.75,1.2,k); q=p+l*(g*.5)[:,None]; q[:,2]+=r.uniform(-.2,.25,k); d=q[:,:2]-c[:2]; f=np.minimum(1,.93/np.maximum(np.linalg.norm(d,axis=1)+g*.5,.01)); q[:,:2]=c[:2]+d*f[:,None]; blattform(N,q,l,b,up,g,F[r.integers(0,len(F),k)]*r.uniform(.82,1.15,(k,1)),.30)
        N.objekt('z',m)
    gr=col(['#5d8f35','#74a83f','#8fbd4c','#4f7f30']); zweig(M(0,0),gr,98,.44); zweig(M(1,0),gr,84,.5); zweig(M(2,0),col(['#86ab3e','#a6c04a','#c9bd4a','#729a38']),98,.44); zweig(M(3,0),col(['#b9a63c','#d0a33a','#93a53c','#c98a35']),91,.45); zweig(M(0,1),col(['#3f7a34','#55953d','#6fae4a']),63,.62); zweig(M(1,1),col(['#7fae4a','#98c25a','#678f3c']),154,.27)
    # Farn: zwei Wedel-Fächer
    for i,(F1,F2) in((2,('#4f8a35','#8fc355')),(3,('#5d9440','#a3cf62'))):
        N=Netz(); c=M(i,1)+np.array([0,-.93,0])
        for w in range(7):
            a0=math.pi/2+(w-3)*.36+r.normal()*.05; L=1.72-.14*abs(w-3)-(i-2)*.15; k=26; t=(np.arange(k)+1)/k; bg=(w-3)*.10; ax=np.stack([np.cos(a0-bg*t*2.2),np.sin(a0-bg*t*2.2),0*t],1); p=c+np.cumsum(ax*L/k,0); p[:,2]=.05*w+.2*t; p[:,1]=np.minimum(p[:,1],c[1]+1.86); N.rohr([c,*p[::5]],[.018]*(1+len(p[::5])),lin('#6f8a3a'),5)
            for s in(-1,1): l=norm(np.stack([ax[:,0]*.45-s*ax[:,1],ax[:,1]*.45+s*ax[:,0],np.full(k,-.15)],1)); g=.40*np.sin(np.pi*np.minimum(1,t*.9+.1))**.8+.05; q=p+l*(g*.5)[:,None]; q[:,0]=np.clip(q[:,0],c[0]-.9,c[0]+.9); up=np.tile([0.,.1,1.],(k,1)); b=norm(np.cross(up,l)); blattform(N,q,l,b,np.cross(l,b),g,mix(lin(F1),lin(F2),np.clip(t+r.normal(size=k)*.1,0,1)),.17,.08,4)
        N.objekt('f',m)
    # Grasbüschel (4) und Blumen
    def halme(c,n,H,F1,F2,b0=.05,br=.75,N=None):
        neu_=N is None; N=N or Netz()
        for j in range(n):
            x=c[0]+r.uniform(-.38,.38)*br; h=H*r.uniform(.55,1); bieg=(x-c[0])*1.2+r.normal()*.32; k=7; t=np.linspace(0,1,k); p=np.stack([np.clip(x+bieg*t**2*.8,c[0]-.95,c[0]+.95),c[1]-.97+h*t*(1-.12*abs(bieg)*t),np.full(k,r.uniform(-.3,.3))],1); w=b0*(1-t**1.6)*r.uniform(.7,1.2)+.004; f=mix(lin(F1),lin(F2),np.clip(t*1.1+r.normal()*.15,0,1)); e=np.array([1,0,.35]); q=np.stack([p[:-1]-e*w[:-1,None],p[:-1]+e*w[:-1,None],p[1:]+e*w[1:,None],p[1:]-e*w[1:,None]],1); N.add(q,f[:-1])
        if neu_: N.objekt('h',m)
        return N
    halme(M(0,2),70,1.55,'#4f7a2a','#a9cb58'); halme(M(1,2),60,1.85,'#557f2c','#b7d162',.045,1.1); halme(M(2,2),80,1.2,'#5b8630','#c0cf68',.055,1.3); halme(M(3,2),44,1.9,'#5f7f33','#cdbb72',.04,1.)
    def blume(c,F,mitte,n,s,bl=11):
        N=halme(c,26,.95,'#4f7f2e','#8fb84a',.05,1.1,Netz())
        for j in range(n):
            x=c[0]+(j-(n-1)/2)*1.35/n+r.normal()*.05; y=c[1]-.97+r.uniform(1.0,1.62); q=np.array([x,y,.5]); N.rohr([(c[0]+(x-c[0])*.4,c[1]-.97,.2),((x+c[0])/2,c[1]-.3,.35),q-[0,0,.05]],[.016]*3,lin('#5f8a38'),5); a=np.arange(bl)/bl*6.283+r.random(); l=np.stack([np.cos(a),np.sin(a)*.85,np.full(bl,.15)],1); l=norm(l); b=norm(np.cross(np.tile([0.,.2,1.],(bl,1)),l)); blattform(N,q+l*s*.55,l,b,np.cross(l,b),np.full(bl,s),np.tile(lin(F),(bl,1))*r.uniform(.88,1.08,(bl,1)),.24,.05,4)
            for u in range(8): a=u/8*6.283; N.rohr([q+[0,0,.03],q+[math.cos(a)*s*.16,math.sin(a)*s*.16,.10],q+[0,0,.13]],[s*.2,s*.16,.01],lin(mitte),6)
        N.objekt('b',m)
    blume(M(0,3),'#ffffff','#ffc928',4,.30); blume(M(1,3),'#c98ae8','#ffe27a',4,.26,8); blume(M(2,3),'#ff8fb4','#ffd34a',3,.33,6)
    # Einzelne Herbstblätter, 2x2
    N=Netz(); c=M(3,3); q=np.array([c+[dx,dy,0] for dy in(.5,-.5) for dx in(-.5,.5)]); a=np.array([.7,.9,.8,.6]); l=np.stack([np.cos(a),np.sin(a),0*a],1); b=np.stack([-np.sin(a),np.cos(a),0*a],1); blattform(N,q,l,b,np.tile([0,0,1.],(4,1)),np.array([.92,.9,.88,.9]),col(['#d9a03a','#c9702f','#9db045','#b98a45']),.30,.06,9); [N.rohr([q[i]-l[i]*.5,q[i]+l[i]*.42],[.02,.006],col(['#8a5a2a'])[0],5) for i in range(4)]; N.objekt('e',m); bild(sc,'blaetter')
