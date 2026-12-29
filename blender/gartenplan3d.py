import json,math,base64,subprocess,numpy as np
D=json.load(open('/tmp/plan.json')); BK='#2a1a12'; F='font-family="DejaVu Sans"'; BL='#1f6fd0'; OR='#d9541a'; W,HB=1640,800
C=np.array([0,480,470.]); Z=np.array([0,0,30.]); f=Z-C; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); k=HB/2/math.tan(math.radians(45/2))
def pr(p): d=np.array(p,float)-C; z=d@f; return W/2+d@r/z*k, HB/2-d@u/z*k
T=lambda x,y,s,t,o='':f'<text x="{x:.0f}" y="{y:.0f}" font-size="{s}" {F} fill="{BK}" {o}>{t}</text>'
INFO=[('Rindenmulch am Boden, oben fährst du auf den Ästen eines riesigen Baums',{'Boden':'#b07d4e','Ast':'#6b4a2c'},[('Spirale ohne Außenrand',(-150,45,40),(-330,150,-20)),('Dicker Ast als Fahrbahn',(60,72,-66),(90,190,-130)),('Rutsche',None,None)]),
('Erdweg mit Kieseln, Felshang mit Wasserfall, Steg auf dem Teich',{'Boden':'#b08d5f','Steg':'#7d6244'},[('Wasserfall',(-48,30,-140),(-150,120,-30)),('12 Frösche hüpfen hier herum',(-10,2,20),(-150,20,130)),('Spirale um den Brunnen',(180,45,55),(330,120,40))]),
('Erdweg unten, darüber wechseln sich Holzlatten, Besenstiele und Rechen ab',{'Erde':'#b08d5f','Latten':'#e0bd8a','Besen':'#d8443a','Rechen':'#3f8f4a'},[('Schlauchtrommel mit Spirale',(-240,74,-118),(-330,170,-60)),('Bahn aus Latten, Besen und Rechen',(230,62,-172),(300,170,-120))]),
('Festgefahrener Sandweg zwischen Dünen, die Burgspirale liegt auf Eisstielen',{'Sand':'#e2b870','Eisstiele':'#59b8d9'},[('Eisstiele als Fahrbahn',(150,65,-20),(60,170,-60)),('Dünen statt gerader Böschung',(-20,30,18),(-190,30,150))])]
for n,d in enumerate(D):
    N=d['N']; P=d['p']; o=''; H=1330; txt,far,mark=INFO[n]
    o+=f'<rect width="{W}" height="{H}" fill="#fbf6ea"/>'+T(40,64,46,f"{n+1}. {d['name']}",'font-weight="bold"')+T(40,104,24,txt)
    o+=f'<g transform="translate(0,126)"><image href="data:image/png;base64,{base64.b64encode(open(f"/tmp/plan{n}.png","rb").read()).decode()}" width="{W}" height="{HB}"/>'
    def sch(x,y,t,c='#fff',tc=BK,s=22): b=len(t)*s*.63+24; return f'<rect x="{x-b/2:.0f}" y="{y-s*.95:.0f}" width="{b:.0f}" height="{s*1.6:.0f}" rx="{s*.8:.0f}" fill="{c}" stroke="{BK}" stroke-width="2"/><text x="{x:.0f}" y="{y+s*.3:.0f}" font-size="{s}" {F} font-weight="bold" fill="{tc}" text-anchor="middle">{t}</text>'
    for t,a,b in mark:
        if a: A,B=pr(a),pr(b); o+=f'<path d="M{A[0]:.0f} {A[1]:.0f}L{B[0]:.0f} {B[1]:.0f}" stroke="#fff" stroke-width="7"/><path d="M{A[0]:.0f} {A[1]:.0f}L{B[0]:.0f} {B[1]:.0f}" stroke="{BK}" stroke-width="3"/><circle cx="{A[0]:.0f}" cy="{A[1]:.0f}" r="7" fill="#fff" stroke="{BK}" stroke-width="3"/>'+sch(max(190,min(W-240,B[0])),max(30,B[1]),t)
    for m,w in enumerate(d['wege']): q=w['p'][int(len(w['p'])*.5)]; x,y=pr((q[0],q[1]+3,q[2])); o+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="19" fill="{BL if w["art"]=="doppel" else OR}" stroke="#fff" stroke-width="3"/><text x="{x:.0f}" y="{y+8:.0f}" font-size="23" {F} font-weight="bold" fill="#fff" text-anchor="middle">{"ABCDE"[m]}</text>'
    for m,c in enumerate(d['cp']): q=P[c]; x,y=pr((q[0],q[1]+6,q[2])); o+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="17" fill="#ffc93a" stroke="{BK}" stroke-width="3"/><text x="{x:.0f}" y="{y+7:.0f}" font-size="21" {F} font-weight="bold" fill="{BK}" text-anchor="middle">{m+1}</text>'
    x,y=pr((P[0][0],2,P[0][2])); o+=sch(x,y+48,'START',s=20)+'</g>'
    y0=968; x=40
    for m,w in enumerate(d['wege']):
        t=f"{w['name']}"+(f" · spart {max(1,round((w['dist']-w['len'])/33.3))} s" if w['dist']-w['len']>30 else ''); c=BL if w['art']=='doppel' else OR; o+=f'<circle cx="{x+15}" cy="{y0-7}" r="15" fill="{c}"/><text x="{x+15}" y="{y0}" font-size="19" {F} font-weight="bold" fill="#fff" text-anchor="middle">{"ABCDE"[m]}</text>'+T(x+38,y0,21,t); x+=68+len(t)*12.6
    B0,X0,X1=1270,50,1600; hs=200/82; xx=lambda i:X0+(X1-X0)*i/N; yy=lambda v:B0-v*hs; o+=T(40,1022,24,'Höhenprofil: worauf du gerade fährst','font-weight="bold"'); x=640; keys=list(far)
    for kk,c in far.items(): o+=f'<rect x="{x}" y="1003" width="26" height="22" rx="4" fill="{c}" stroke="{BK}" stroke-width="1.5"/>'+T(x+34,1022,21,kk); x+=70+len(kk)*14
    ST=json.load(open('/tmp/plan.json'))[n]['p']
    start=json.load(open('/home/claude/kart/bl/_s.json'))[n] if False else 0
    for i in range(0,N,4):
        q=P[i]; 
        if q[4]: continue
        c=far[keys[0]] if not q[3] else far[keys[1]] if n!=2 else far[keys[1+int(((i+d.get('S',0))%N)//96)%3]]
        e=P[(i+4)%N]; o+=f'<path d="M{xx(i):.1f} {B0}V{yy(q[1]):.1f}L{xx(min(N,i+4))+.7:.1f} {yy(e[1]):.1f}V{B0}Z" fill="{c}"/>'
    s='';an=False
    for i in range(0,N,3):
        if P[i][4]: an=False; continue
        s+=('L' if an else 'M')+f'{xx(i):.1f} {yy(P[i][1]):.1f}'; an=True
    o+=f'<path d="{s}" fill="none" stroke="{BK}" stroke-width="3.5"/><path d="M{X0} {B0}H{X1}" stroke="{BK}" stroke-width="2"/>'
    for m,c in enumerate(d['cp']): o+=f'<circle cx="{xx(c):.0f}" cy="{yy(P[c][1])-22:.0f}" r="14" fill="#ffc93a" stroke="{BK}" stroke-width="2.5"/>'+T(xx(c),yy(P[c][1])-15,18,m+1,'text-anchor="middle" font-weight="bold"')
    for m,w in enumerate(d['wege']): i=(w['von']+w['dist']/2)%N; o+=f'<circle cx="{xx(i):.0f}" cy="{B0+24}" r="13" fill="{BL if w["art"]=="doppel" else OR}"/><text x="{xx(i):.0f}" y="{B0+30}" font-size="16" {F} font-weight="bold" fill="#fff" text-anchor="middle">{"ABCDE"[m]}</text>'
    for i in d['ramps']: o+=f'<rect x="{xx(i)-7:.0f}" y="{yy(P[i][1])-24:.0f}" width="14" height="14" fill="#8a4fc0" stroke="#fff" stroke-width="2"/>'
    o+=f'<rect x="1290" y="1003" width="20" height="20" fill="#8a4fc0"/>'+T(1318,1022,21,'Schanze')
    open('/tmp/p.html','w',encoding='utf-8').write(f'<meta charset="utf-8"><body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{o}</svg>'); subprocess.run(['/usr/bin/google-chrome','--headless','--no-sandbox','--disable-gpu','--hide-scrollbars',f'--window-size={W},{H}',f"--screenshot=/home/claude/kart/shots/Gartenplan 3D {n+1} {d['name']}.png",'/tmp/p.html'],capture_output=True)
