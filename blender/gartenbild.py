import subprocess,sys; from gartenplan import *
BK='#2a1a12'; F='font-family="DejaVu Sans"'; BL='#1f6fd0'; OR='#e0561f'; W=1200
T=lambda x,y,s,t,o='':f'<text x="{x:.1f}" y="{y:.1f}" font-size="{s}" {F} fill="{BK}" {o}>{t}</text>'
ST=[(0,(92,158,96)),(.33,(242,200,75)),(.66,(232,122,50)),(1,(192,48,48))]
def fa(y,f=1,hm=80):
    t=min(1,max(0,y/hm)); 
    for a,b in zip(ST,ST[1:]):
        if t<=b[0]: u=(t-a[0])/(b[0]-a[0]); return 'rgb(%d,%d,%d)'%tuple((p+(q-p)*u)*f for p,q in zip(a[1],b[1]))
SY=dict(ramp='<rect x="-10" y="-10" width="20" height="20" fill="#8a4fc0" stroke="#fff" stroke-width="2.5"/>',pad='<path d="M-11 10L0 -10L11 10Z" fill="#2f8fd0" stroke="#fff" stroke-width="2.5"/>',gap='<path d="M-9 -9L9 9M9 -9L-9 9" stroke="#fff" stroke-width="10"/><path d="M-9 -9L9 9M9 -9L-9 9" stroke="#e2412e" stroke-width="6"/>')
def rand(p,w,zu):
    a=dreh(p,zu,3); n=np.stack([-np.sin(a),np.cos(a)],1); return p[:,:2]+n*w[:,None]/2,p[:,:2]-n*w[:,None]/2
def poly(P,f,o=''): return '<path d="M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in P)+f'Z" fill="{f}" {o}/>'
NOTE={'Baumhaus':'2½ Umdrehungen um den Stamm, Sprung aufs Baumhaus, dann der große Sturz nach unten','Gartenteich':'Serpentinen zum Wasserfall, abtauchen auf den Teich, Brunnenspirale mit Sprung übers Wasser','Gartenhaus':'Steile Kehren aufs Dach, Spirale auf der Schlauchtrommel, unten durchs Haus','Sandburg':'Wellenpiste, Burgspirale im Freien, Sturz von den Zinnen, danach Achterbahn'}
def karte(nr,t):
    m,Wg=baue(t); N=len(m); X,Z=t['tisch']; o=''; w0=np.full(N,B); lu=np.zeros(N,bool); gi=[]
    for x,z,y,l in t['luecken']: i=nah(m,(x,z,y)); gi.append(i+l//2); lu[[(i+j)%N for j in range(l)]]=True
    sec=N/33.3; H=1940 if len(t['wege'])>4 else 1904
    o+=f'<rect width="{W}" height="{H}" fill="#fbf6ea"/><rect x="20" y="20" width="{W-40}" height="{H-40}" rx="26" fill="#fff" stroke="#e5dac3" stroke-width="2"/>'+T(55,82,46,f"{nr}. {t['name']}",'font-weight="bold"')+T(55,121,21,NOTE[t['name']])+T(55,156,22,f"Länge {N/2248:.1f}".replace('.',',')+f"-mal Aktenberg · Runde ca. {round(sec/5)*5} s · höchster Punkt {m[:,2].max()/K:.0f} Kartlängen · Breite wie Aktenberg",'fill-opacity=".75"')
    # --- Schrägbild ---
    s=1060/(2*X); ox,oy=600,525; pr=lambda x,z,y:(ox+x*s,oy+z*s*.56-y*s*1.25); Q=[pr(a*X,b*Z,0) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; o+=poly(Q,'#e4efdc','stroke="#c5d6b8" stroke-width="2"')
    el=[]
    def ellip(x,z,a,b,y0,y1,c,c2,key=None):
        u=np.linspace(0,2*math.pi,40); top=[pr(x+a*math.cos(v),z+b*math.sin(v),y1) for v in u]; bot=[pr(x+a*math.cos(v),z+b*math.sin(v),y0) for v in np.linspace(math.pi,0,20)]; r='' 
        if y1>y0: tt=[pr(x+a*math.cos(v),z+b*math.sin(v),y1) for v in np.linspace(0,math.pi,20)]; r=poly(tt+bot,c2)
        return r+poly(top,c)
    for d in t['deko']:
        k,x,z=d[:3]
        if k=='teich': o+=ellip(x,z,d[3],d[4],0,0,'#a9d8ea','')
        if k=='stein': o+=ellip(x,z,d[3],d[4],0,30,'#c9c4ba','#aaa59b')
        if k=='baum': [el.append((z+1,0,ellip(x,z,d[3],d[3],j*12,j*12+12.5,'#b98e63','#9b7049'))) for j in range(11)]
        if k=='burg': [el.append((z,j,ellip(x,z,30-j*4,30-j*4,j*24,j*24+24,'#f0d9a2','#dcc083'))) for j in range(4)]
        if k=='haus': x0,x1,z0,z1=x-d[3],x+d[3],z-d[4],z+d[4]; o+=poly([pr(x0,z0,0),pr(x1,z0,0),pr(x1,z1,0),pr(x0,z1,0)],'#ead7bb','stroke="#b08d5f" stroke-width="2"'); o+=poly([pr(x0,z0,0),pr(x1,z0,0),pr(x1,z0,50),pr(x0,z0,50)],'#f1e3cd','stroke="#b08d5f" stroke-width="2"'); [el.append((c,0,poly([pr(a,c,0),pr(a+5,c,0),pr(a+5,c,50),pr(a,c,50)],'#b08d5f'))) for a in(x0,x1-5) for c in(z0,z1)]
    for p,w,zu,rf in [(m,w0,True,None)]+[(g['p'],g['w'],False,BL if g['art']=='doppel' else OR) for g in Wg]:
        L,Rr=rand(p,w,zu); n=len(p); st=4
        for i in range(0,n if zu else n-1,st):
            j=(i+st)%n if zu else min(n-1,i+st)
            if zu and lu[i]: continue
            a,b,c,d=pr(*L[i],p[i,2]),pr(*L[j],p[j,2]),pr(*Rr[j],p[j,2]),pr(*Rr[i],p[i,2]); h=(p[i,2]+p[j,2])/2; q=''; dk=min(h,3.2)*s*1.25
            for u,v in((a,b),(d,c)): q+=poly([u,v,(v[0],v[1]+dk),(u[0],u[1]+dk)],fa(h,.62))
            q+=poly([a,b,c,d],fa(h),f'stroke="{fa(h)}" stroke-width="1"')
            for u,v in((a,b),(d,c)): q+=f'<path d="M{u[0]:.1f} {u[1]:.1f}L{v[0]:.1f} {v[1]:.1f}" stroke="{rf or BK}" stroke-width="{3.4 if rf else 2}"/>'
            if h>9 and i%40==0: e=pr(p[i,0],p[i,1],0); f=pr(p[i,0],p[i,1],p[i,2]); el.append((p[i,1]-14,0,f'<path d="M{e[0]:.1f} {e[1]:.1f}V{f[1]+4:.1f}" stroke="#8b7355" stroke-width="4" stroke-opacity=".55"/>'))
            el.append(((p[i,1]+p[j,1])/2,h,q))
    el.sort(key=lambda e:(round(e[0]/6),e[1])); o+=''.join(e[2] for e in el); o+=T(55,204,24,'Schrägbild','font-weight="bold"')
    a=pr(*m[0]); o+=f'<g transform="translate({a[0]:.0f},{a[1]:.0f})"><rect x="-5" y="-17" width="10" height="34" fill="#fff" stroke="{BK}" stroke-width="3"/></g>'
    # --- Draufsicht ---
    s2=1070/(2*X); y0=770; px=lambda x:600+x*s2; pz=lambda z:y0+50+(z+Z)*s2; o+=T(55,y0+28,24,'Draufsicht','font-weight="bold"')
    lx=250
    for sy,tx,b in((f'<rect x="-5" y="-12" width="10" height="24" fill="#fff" stroke="{BK}" stroke-width="3"/>','Start',95),(f'<circle r="11" fill="#ffc93a" stroke="{BK}" stroke-width="2.5"/>','Checkpoint',155),(SY['ramp'],'Schanze',125),(SY['pad'],'Turbo',100),(SY['gap'],'Lücke',105),(f'<path d="M-13 0H13" stroke="{BL}" stroke-width="7"/>','Doppelweg',148),(f'<path d="M-13 0H13" stroke="{OR}" stroke-width="7"/>','Abkürzung',10)): o+=f'<g transform="translate({lx},{y0+21})">{sy}</g>'+T(lx+19,y0+28,18,tx); lx+=b
    o+=f'<rect x="{px(-X)}" y="{pz(-Z)}" width="{2*X*s2}" height="{2*Z*s2}" rx="14" fill="#eef5e8" stroke="#c5d6b8" stroke-width="2"/>'
    for d in t['deko']:
        k,x,z=d[:3]; c={'teich':'#bfe2ef','stein':'#d5d1c8','baum':'#b98e63','burg':'#ecd49b','trommel':'#7fb58a'}.get(k)
        if c: o+=f'<ellipse cx="{px(x)}" cy="{pz(z)}" rx="{d[3]*s2}" ry="{(d[4] if len(d)>4 else d[3])*s2}" fill="{c}"/>'
        else: o+=f'<rect x="{px(x-d[3])}" y="{pz(z-d[4])}" width="{2*d[3]*s2}" height="{2*d[4]*s2}" fill="#ead7bb" stroke="#b08d5f" stroke-width="3" stroke-dasharray="10 7"/>'
    seg=[]
    for p,w,zu,rf in [(m,w0,True,None)]+[(g['p'],g['w'],False,BL if g['art']=='doppel' else OR) for g in Wg]:
        L,Rr=rand(p,w,zu); n=len(p); L2,R2=rand(p,w+(9 if rf else 5),zu)
        for i in range(0,n if zu else n-1,5):
            j=(i+5)%n if zu else min(n-1,i+5); jj=(i+7)%n if zu else min(n-1,i+7)
            if zu and lu[i]: continue
            f=lambda A,k:(px(A[k][0]),pz(A[k][1])); h=p[i,2]; g=round(h/4); seg.append((g,0 if rf else 1,poly([f(L2,i),f(L2,jj),f(R2,jj),f(R2,i)],rf or '#4a3a30'))); seg.append((g,2,poly([f(L,i),f(L,jj),f(Rr,jj),f(Rr,i)],fa(h))))
    seg.sort(key=lambda e:e[:2]); o+=''.join(e[2] for e in seg)
    wi=dreh(m,True); sym=lambda x,z,w,q,rot=True:f'<g transform="translate({px(x):.1f},{pz(z):.1f})'+(f' rotate({math.degrees(w)+90:.0f})' if rot else '')+f'">{q}</g>'; pf='<path d="M-7 5L0 -5L7 5" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/>'
    for i in range(60,N,N//24): 
        if not lu[i]: o+=sym(m[i,0],m[i,1],wi[i],pf)
    for g in Wg:
        p=g['p']; ww=dreh(p,False)
        for u in(.3,.7): i=int(len(p)*u); o+=sym(p[i,0],p[i,1],ww[i],pf)
    marks=[(nah(m,q),'ramp') for q in t['schanzen'] if False]; 
    for q in t['schanzen']+t['pads']:
        k='ramp' if q in t['schanzen'] else 'pad'; best=min([(float(((m-np.array(q))**2@[1,1,4]).min()),-1)]+[(float(((g['p']-np.array(q))**2@[1,1,4]).min())+30,n) for n,g in enumerate(Wg)]); i=nah(m,q); marks.append((i,k)); o+=sym(m[i,0],m[i,1],wi[i],SY[k])
    for g in Wg:      # jeder schmale Weg bekommt eine eigene kleine Schanze
        i=int(len(g['p'])*.5); g['s']=i; o+=sym(g['p'][i,0],g['p'][i,1],dreh(g['p'],False)[i],SY['ramp'])
    for i in gi: marks.append((i,'gap')); o+=sym(m[i%N,0],m[i%N,1],wi[i%N],SY['gap'])
    cps=sorted(nah(m,q) for q in t['cp'])
    for n,i in enumerate(cps): o+=sym(m[i,0],m[i,1],0,f'<circle r="16" fill="#ffc93a" stroke="{BK}" stroke-width="3"/>'+T(0,7,20,n+1,'text-anchor="middle" font-weight="bold"'),False)
    o+=sym(m[0,0],m[0,1],wi[0],f'<rect x="{-B*s2/2-5}" y="-6" width="{B*s2+10}" height="12" fill="#fff" stroke="{BK}" stroke-width="3"/>')
    bel=[]
    for n,g in enumerate(Wg):      # Buchstaben der Wege
        best=None; p=g['p']; ww=dreh(p,False)
        for u in np.linspace(.2,.8,13):
            i=int(len(p)*u)
            for e in(1,-1):
                for ab in(26,34): 
                    c=p[i,:2]+np.array([-math.sin(ww[i]),math.cos(ww[i])])*e*ab; d=min(np.hypot(*(m[:,:2]-c).T).min(),min(np.hypot(*(h['p'][:,:2]-c).T).min()+2 for h in Wg))-(50 if abs(c[0])>X-12 or abs(c[1])>Z-12 else 0)
                    if best is None or d>best[0]: best=(d,c)
        c=best[1]; col=BL if g['art']=='doppel' else OR; o+=f'<circle cx="{px(c[0])}" cy="{pz(c[1])}" r="17" fill="{col}" stroke="#fff" stroke-width="2.5"/>'+f'<text x="{px(c[0])}" y="{pz(c[1])+8}" font-size="22" font-weight="bold" {F} fill="#fff" text-anchor="middle">{"ABCDE"[n]}</text>'
    # --- Wege-Liste ---
    yl=y0+50+2*Z*s2+42
    for n,g in enumerate(Wg):
        x=55+(n%2)*560; y=yl+(n//2)*36; col=BL if g['art']=='doppel' else OR; b1,b2=g['w'].min()/B,g['w'].max()/B; br=f'{b1*100:.0f}–{b2*100:.0f} %' ; o+=f'<circle cx="{x+13}" cy="{y-7}" r="14" fill="{col}"/><text x="{x+13}" y="{y}" font-size="19" font-weight="bold" {F} fill="#fff" text-anchor="middle">{"ABCDE"[n]}</text>'+T(x+36,y,18.5,f"<tspan font-weight=\"bold\">{g['name']}</tspan> · Breite {br}"+(f" · spart {g['spar']/33.3:.0f} s" if g['spar']>45 else (' · ohne enge Kehre' if g['art']=='kurz' else ' · gleich lang')))
    # --- Höhenprofil ---
    B0=H-85; X0,X1=70,1140; HS=185/80; xx=lambda i:X0+(X1-X0)*i/N; yy=lambda y:B0-y*HS; o+=T(55,yl+(124 if len(Wg)>4 else 88),24,'Höhenprofil einer Runde','font-weight="bold"')+T(1140,yl+(124 if len(Wg)>4 else 88),18,'Höhe überzeichnet · farbige Linien: Wege '+('A–E' if len(Wg)>4 else 'A–D'),'text-anchor="end" fill-opacity=".7"')
    for i in range(0,N,4):
        if not lu[i]: o+=f'<path d="M{xx(i):.1f} {B0}V{yy(m[i,2]):.1f}L{xx(min(N,i+4))+.6:.1f} {yy(m[(i+4)%N,2]):.1f}V{B0}Z" fill="{fa(m[i,2])}"/>'
    d='';an=False
    for i in range(0,N+1,3):
        if lu[i%N]: an=False; continue
        d+=('L' if an else 'M')+f'{xx(i):.1f} {yy(m[i%N,2]):.1f}'; an=True
    o+=f'<path d="{d}" stroke="{BK}" stroke-width="4" fill="none"/><path d="M{X0} {B0}H{X1}" stroke="{BK}" stroke-width="2"/>'
    for n,g in enumerate(Wg):
        L=(g['ib']-g['ia'])%N; col=BL if g['art']=='doppel' else OR; p=g['p']; ks=np.linspace(0,len(p)-1,60).astype(int); f=lambda k:(g['ia']+L*k/(len(p)-1))
        d='';alt=None
        for k in ks:
            a=f(k)%N; d+=('L' if alt is not None and a>alt else 'M')+f'{xx(a):.1f} {yy(p[k,2]):.1f}'; alt=a
        o+=f'<path d="{d}" stroke="#fff" stroke-width="7" fill="none"/><path d="{d}" stroke="{col}" stroke-width="4" fill="none"/>'; k=ks[30]; o+=f'<circle cx="{xx(f(k)%N):.1f}" cy="{yy(p[k,2]):.1f}" r="12" fill="{col}" stroke="#fff" stroke-width="2"/><text x="{xx(f(k)%N):.1f}" y="{yy(p[k,2])+6:.1f}" font-size="16" font-weight="bold" {F} fill="#fff" text-anchor="middle">{"ABCDE"[n]}</text>'
    for i,k in marks: o+=f'<g transform="translate({xx(i%N):.1f},{yy(m[i%N,2])-18:.1f}) scale(.85)">{SY[k]}</g>'
    for n,i in enumerate(cps): o+=f'<g transform="translate({xx(i):.1f},{yy(m[i,2])-22:.1f})"><circle r="14" fill="#ffc93a" stroke="{BK}" stroke-width="2.5"/>'+T(0,6,17,n+1,'text-anchor="middle" font-weight="bold"')+'</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{o}</svg>'
if __name__=='__main__':
    for n,t in enumerate(G):
        open(f'/tmp/g{n}.html','w').write('<body style="margin:0">'+karte(n+1,t)); subprocess.run(['/usr/bin/google-chrome','--headless','--no-sandbox','--disable-gpu','--hide-scrollbars','--window-size=1200,'+str(1940 if len(t['wege'])>4 else 1904)+'',f"--screenshot=/home/claude/kart/shots/Gartenplan {n+1} {t['name']}.png",f'/tmp/g{n}.html'],capture_output=True)
