from gartenplan import *
ID=dict(Baumhaus='baumhaus',Gartenteich='gartenteich',Gartenhaus='laube',Sandburg='sandburg')
RAND=dict(Baumhaus='Aus dem Garten',Gartenteich='Aus dem Garten',Gartenhaus='Aus dem Garten',Sandburg='Aus dem Sandkasten')
KIN=dict(Baumhaus=[['mushroom',4],['snail',5],['ladybug',4],['gnome',6],['basket',6],['rock',5],['berry',3],['sunflower',5]],Gartenteich=[['rock',6],['snail',5],['gnome',6],['wateringcan',7],['pot',6],['mushroom',4],['sunflower',5],['ladybug',4]],Gartenhaus=[['wateringcan',7],['pot',6],['seeds',5],['spade',6],['lantern',5],['spool',5],['can',6],['gnome',6]],Sandburg=[['ball',6],['spade',6],['blocks',6],['pot',5],['can',6],['snail',4],['rock',4]])
# damm: bis zu dieser Höhe trägt der Boden die Bahn, darüber Äste, Latten usw.; luft: Kreise, in denen die Bahn frei schwebt; baeume: Anzahl großer Bäume; randlos: Stück ohne Außenrand
ERDE=dict(Baumhaus=dict(damm=13,luft=[],baeume=46,randlos=[[-150,36,20],[-150,-76,70]]),Gartenteich=dict(damm=70,luft=[[180,8,92],[300,84,62]],baeume=40),Gartenhaus=dict(damm=5,luft=[[30,-112,205,96]],baeume=38),Sandburg=dict(damm=46,luft=[[206,-20,96]],baeume=22))
f=lambda v:round(float(v),2); h=lambda q:[f(q[0]/2),f(q[1]/2),f(q[2]) if len(q)>2 else 0]
o=[]
for t in G:
    m,W=baue(t); N=len(m); n=t['name']
    d=dict(id=ID[n],name=n,info=t['info'],rand=RAND[n],table=[(t['tisch'][0]+52)/2,(t['tisch'][1]+52)/2],theme=ID[n],roh=True,hoch=True,fence=True,glatt=8,halb=11.7,bank=.4,tall=1,laps=2,coinGroups=12,many=26,**ERDE[n],kinds=KIN[n],
      start=h(m[0]),points=[h(q) for q in m[::7]],checks=[round(nah(m,c)/N,4) for c in t['cp']],ramps=[h(q) for q in t['schanzen']],pads=[h(q) for q in t['pads']],gaps=[h(q[:3])+[q[3]] for q in t['luecken']],
      wege=[dict(art=w['art'],name=w['name'],a=h(w['p'][0]),b=h(w['p'][-1]),p=[h(q) for q in np.vstack([w['p'][::6],w['p'][-1:]])],w=[f(x/2) for x in np.append(w['w'][::6],w['w'][-1])]) for w in W],deko=t['deko'])
    if n=='Gartenteich': d['teich']=[c/2 if i<2 else c for i,c in enumerate(t['deko'][0][1:])]
    o.append('  '+json.dumps(d,ensure_ascii=False,separators=(',',':')))
s=open('src/strecken.js').read(); A='  // ---- Garten und Gartenhaus ----'; E='  // ---- Rennstrecken nach echten Vorbildern'
i=s.index(A); j=s.index(E); s=s[:i]+A+' (erzeugt von gartenexport.py aus gartenplan.py)\n'+',\n'.join(o)+',\n'+s[j:]
s=s.replace("for (const t of NEUE_STRECKEN) if (!t.land) { const m = 1.5","for (const t of NEUE_STRECKEN) if (!t.land && !t.roh) { const m = 1.5"); open('src/strecken.js','w').write(s)
