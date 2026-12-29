# Oberflächen fürs Büro: Fahrbahnen aus Büro-Gegenständen, Tischplatten, Stadt vor dem Fenster
import numpy as np, cv2, glob, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
exec(open('/home/claude/kart/bl/tex.py').read().split('# Tischdecke')[0]); exec(open('/home/claude/kart/bl/tex2.py').read().split("# --- Schreibtisch: Eiche")[0].split("exec(open('bl/tex.py')")[1].split('\n',1)[1])
BL='/home/claude/kart/bl/'; r=np.random.default_rng(9)
F=next(iter(glob.glob('/usr/share/fonts/**/*ubik*ld*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*Bold*.ttf',recursive=True))); font=lambda s:ImageFont.truetype(F,int(s))
def neu(w,h,c): im=Image.new('RGB',(w,h),c); return im,ImageDraw.Draw(im)
def mitte(d,x,y,t,s,c): d.text((x,y),t,font=font(s),fill=c,anchor='mm')
def quer(im,x,y,t,s,c,w=90):   # Text, der in Fahrtrichtung lesbar ist
    q=Image.new('RGBA',(int(len(t)*s*.9)+20,int(s*1.5)),(0,0,0,0)); ImageDraw.Draw(q).text((q.width/2,q.height/2),t,font=font(s),fill=c,anchor='mm'); q=q.rotate(w,expand=True); im.paste(q,(int(x-q.width/2),int(y-q.height/2)),q)
def rausch(h,w,s,a=1.):
    q=r.normal(size=(h,w)).astype(np.float32); q=cv2.GaussianBlur(np.tile(q,(3,1))if 0 else np.vstack([q,q,q]),(0,0),s)[h:2*h]; return q/(q.std()+1e-6)*a
def raus(n,im,koern=.03,fleck=.03):
    a=np.asarray(im.convert('RGB')).astype(np.float32)/255; h,w=a.shape[:2]; a=a*(1+rausch(h,w,.8,koern)+rausch(h,w,40,fleck))[:,:,None]; cv2.imwrite(BL+n+'.png',(np.clip(a,0,1)[:,:,::-1]*255).astype(np.uint8)); print(n,w,h)
W=1024
# Hinweis: Bild oben = weiter vorn auf der Strecke (v wächst in Fahrtrichtung, Bild wird unten bei v=0 begonnen)
def filz():
    im,d=neu(W,1024,'#35646f'); a=np.asarray(im).astype(np.float32)/255; f=fibers(1024,9000,8,34,.20)+noise(1024,6,4)*.16; a=a*(1+f)[...,None]; im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for x in(0,W-74): d.rectangle((x,0,x+74,1024),fill='#24474f')
    for x in(88,W-88): [d.line((x,y,x,y+30),fill='#ffe2a0',width=7) for y in range(0,1024,51)]
    for k in range(1): y=620; d.line((400,y,512,y-90,624,y),fill='#ffd98a',width=30,joint='curve'); d.line((400,y+70,512,y-20,624,y+70),fill='#ffd98a55',width=16)
    raus('b_filz',im)
def zeitung():
    im,d=neu(W,1536,'#f1ece0')
    for s in(0,768):
        d.rectangle((0,s,W,s+5),fill='#cfc8b6'); d.rectangle((0,s+762,W,s+768),fill='#ddd6c4')
        for sp in range(4):
            x=52+sp*236; y=s+(210 if s else 40)
            while y<s+735:
                if r.random()<.10 and y<s+520: h=int(r.integers(90,150)); d.rectangle((x,y,x+214,y+h),fill=['#9aa7ae','#b9a58c','#8fa79a','#c0897a'][int(r.integers(0,4))]); d.ellipse((x+60,y+20,x+130,y+90),fill='#ffffff55'); y+=h+14; continue
                if r.random()<.06: d.rectangle((x,y,x+int(r.integers(130,214)),y+13),fill='#33302c'); y+=24; continue
                d.rectangle((x,y,x+214-(int(r.integers(30,120)) if r.random()<.15 else 0),y+5),fill='#8d887d'); y+=13
    d.rectangle((40,800,W-40,960),fill='#f6f2e8'); mitte(d,512,860,'BÜRO BLATT',104,'#26231f'); d.rectangle((40,930,W-40,936),fill='#26231f'); mitte(d,512,952,'Neuer Rundenrekord auf dem Aktenberg',30,'#8c1f1a')
    for x in(0,W-26): d.rectangle((x,0,x+26,1536),fill='#d94b38'); [d.rectangle((x,y,x+26,y+48),fill='#f7f3ea') for y in range(0,1536,96)]
    raus('b_zeitung',im,.025,.04)
def lineal(n,c1,c2,ink,txt):   # Holz- oder Stahllineal, 30 cm auf 2048
    H=3072; im=planks(1024,1,c1,c2,0,.09,1); im=cv2.resize(np.rot90(im),(W,H)) if n!='b_stahl' else np.ones((H,W,3),np.float32)*hexc(c1)*(1+cv2.resize(rausch(256,W,1.2,.05),(W,H),interpolation=cv2.INTER_LINEAR)*0+np.repeat(rausch(1,W,2,.05),H,0))[...,None]; im=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for m in range(0,120):
        y=H-m*H/120; l=150 if m%10==0 else 105 if m%5==0 else 62; w=9 if m%10==0 else 6
        d.rectangle((0,y-w,l,y),fill=ink); d.rectangle((W-l,y-w,W,y),fill=ink)
        if m%10==0 and m: quer(im,205,y,str(m//4*1 if 0 else m//10+ (0)),70,ink); quer(im,W-205,y,str(m//10),70,ink)
    quer(im,512,H*.30,txt,120,ink); quer(im,512,H*.80,'cm',84,ink); d.rectangle((0,0,12,H),fill='#ffffff30' if 0 else c2); d.rectangle((W-12,0,W,H),fill=c2); raus(n,im,.02,.03)
def unterlage():
    H=1536; im,d=neu(W,H,'#fbfaf5'); d.rectangle((0,0,56,H),fill='#33475b'); d.rectangle((W-56,0,W,H),fill='#33475b'); d.rectangle((56,0,W-56,118),fill='#2f8f8c'); quer(im,512,60,'MAI',84,'#ffffff',0)
    t=1
    for j in range(5):
        for i in range(5):
            x=74+i*176; y=140+j*272; d.rectangle((x,y,x+168,y+262),outline='#c9ced2',width=4); d.text((x+14,y+8),str(t),font=font(52),fill='#e2523c' if i==4 else '#33475b'); t+=1
            if r.random()<.45: c=['#e2523c','#2f6fd0','#4faa6a','#f0a21c'][int(r.integers(0,4))]; z=['Rennen!','Kaffee','Team','14 Uhr','Kuchen','Abgabe'][int(r.integers(0,6))]; d.text((x+16,y+110),z,font=font(36),fill=c); d.line((x+16,y+160,x+130,y+154),fill=c,width=6)
            if r.random()<.18: d.ellipse((x+24,y+80,x+146,y+200),outline='#e2523c',width=9)
    raus('b_unterlage',im,.02,.02)
def ordner():
    H=2048; im,d=neu(W,H,'#222')
    for k,(c,h) in enumerate((('#2f6fa3','#24557d'),('#d8443a','#a8312a'),('#3f9b6d','#2f7853'),('#e9a12a','#bb7d17'))):
        y=k*512; a=noise(512,7,5); m=np.clip(.5+a*1.1,0,1)[...,None]; wolke=(hexc(c)*.80*(1-m)+hexc(c)*1.08*m); wolke=cv2.resize(wolke.astype(np.float32),(W,512)); im.paste(Image.fromarray((np.clip(wolke,0,1)*255).astype(np.uint8)),(0,y)); d=ImageDraw.Draw(im)
        d.rectangle((0,y,W,y+10),fill='#15181c'); d.rectangle((0,y+470,W,y+502),fill=h); d.rectangle((0,y+462,W,y+468),fill='#00000040' if 0 else h); d.rectangle((0,y+502,W,y+512),fill='#e8e3d4'); 
        d.rounded_rectangle((292,y+120,732,y+360),18,fill='#fffdf5',outline='#15181c',width=5); mitte(d,512,y+190,['RECHNUNGEN','RENNEN','STRECKEN','ERSATZTEILE'][k],50,'#26231f'); [d.rectangle((330,y+240+q*34,694,y+245+q*34),fill='#9aa7ae') for q in range(3)]; quer(im,512,y+415,'2026',44,'#ffffff',0)
        for x in(150,W-150): d.ellipse((x-44,y+196,x+44,y+284),fill='#c9d0d4'); d.ellipse((x-27,y+213,x+27,y+267),fill='#14171b')
        for x in(0,W-20): d.rectangle((x,y+10,x+20,y+502),fill=h)
    raus('b_ordner',im,.02,.02)
def stifte():
    H=2048; im,d=neu(W,H,'#2a2420'); C=['#e2412e','#f6c03d','#2f7fd0','#4faa6a','#f08a24','#8a4fc0','#18b3a4','#ff7fa8']; n=8; b=W/n
    for i in range(n):
        x=i*b; c=np.array(hexc(C[i])); prof=[.72,.72,1.05,1.05,1.05,.86,.86]; 
        for k,p in enumerate(prof): q=tuple(int(v*255) for v in np.clip(c*p,0,1)); d.rectangle((x+3+k*(b-6)/7,0,x+3+(k+1)*(b-6)/7,H),fill=q)
        y=int((i*613)%H); quer(im,x+b/2,(y+900)%H,'KORKI HB',44,'#fff3d0')
        for o in(-H,0,H):      # Übergang: Radiergummi des einen, Spitze des nächsten Stifts
            z=y+o; d.rectangle((x+3,z-70,x+b-3,z),fill='#ea8b9c'); d.rectangle((x+3,z,x+b-3,z+60),fill='#d8b04a'); [d.rectangle((x+3,z+8+g*16,x+b-3,z+14+g*16),fill='#a8842c') for g in range(3)]
            d.rectangle((x,z-260,x+b,z-70),fill='#2a2420'); d.polygon([(x+3,z-260),(x+b-3,z-260),(x+b/2+9,z-110),(x+b/2-9,z-110)],fill='#e9c79a'); d.polygon([(x+b/2-20,z-140),(x+b/2+20,z-140),(x+b/2,z-90)],fill=C[i])
    raus('b_stifte',im,.02,.02)
def tastatur():
    H=1024; im,d=neu(W,H,'#d9dee2'); z=['QWERTZUI','ASDFGHJK','YXCVBNM,','12345678']
    for j in range(4):
        for i in range(8):
            o=(j%2)*0; x=30+i*121; y=H-(j+1)*256+18; c='#f8f9f9' if (i*3+j*5)%13 else ['#f08a4b','#2f8f8c'][j%2]; f='#39424e' if c=='#f8f9f9' else '#ffffff'; d.rounded_rectangle((x,y+10,x+112,y+236),18,fill='#aeb6bc'); d.rounded_rectangle((x,y,x+112,y+222),18,fill=c); d.rounded_rectangle((x+8,y+8,x+104,y+204),14,outline='#ffffff',width=3); mitte(d,x+56,y+100,z[j][i],58,f)
    for x in(0,W-20): d.rectangle((x,0,x+20,H),fill='#9aa4ab')
    raus('b_tastatur',im,.012,.015)
def zettel():
    H=1024; im,d=neu(W,H,'#c9a57a'); C=['#ffe27a','#ff9fb0','#a8e0c8','#9fd3f0','#ffc08a']; T=['Los!','Gas!','Kaffee','14:00','Drift','Mail','To do','Hopp!','Turbo']
    for ring in range(2):
        for k in range(20):
            i,j=k%4,k//4; x=i*262+118+(j%2)*70-60; y=j*205+90; w=r.uniform(-9,9); s=300; c=C[(i*2+j*3+ring)%5]; q=Image.new('RGBA',(s+30,s+30),(0,0,0,0)); e=ImageDraw.Draw(q); e.rectangle((20,24,s+18,s+22),fill=(0,0,0,50)); e.rectangle((12,12,s+8,s+8),fill=c); e.rectangle((12,12,s+8,60),fill=tuple(int(v*.94) for v in Image.new('RGB',(1,1),c).getpixel((0,0)))+(255,))
            t=T[(k*5+ring)%9]; e.text((s/2+10,s/2+10),t,font=font(62),fill='#3a3f4a',anchor='mm'); e.line((70,s*.72,s-60,s*.70),fill='#3a3f4a',width=6); q=q.rotate(w,expand=True,resample=Image.BICUBIC)
            for o in(-H,0,H): im.paste(q,(int(x-q.width/2+60),int(y-q.height/2+o)),q)
    raus('b_zettel',im,.018,.02)
def buchseiten():
    H=1024; im,d=neu(W,H,'#fbf6ea')
    for y in range(40,H-40,30):
        if 480<y<545: continue
        for x0 in(90,): d.rectangle((x0,y,W-90-(int(r.integers(80,420)) if r.random()<.14 else 0),y+9),fill='#8c877c')
    d.rectangle((90,560,620,600),fill='#33302c'); d.rounded_rectangle((620,120,W-90,400),12,fill='#9fc3d4'); d.ellipse((700,170,820,290),fill='#ffd873'); d.polygon([(640,400),(780,250),(W-100,400)],fill='#6fa98a')
    g=np.abs(np.arange(H)-512)/512; s=1-.42*np.exp(-(g/.05)**2)-.10*np.exp(-(g/.2)**2); a=np.asarray(im).astype(np.float32)*s[:,None,None]; a[:6]*=.7; im=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(im)
    for x in(0,W-30): d.rectangle((x,0,x+30,H),fill='#a83a35')
    raus('b_buchseiten',im,.015,.02)
def tuch():
    im,d=neu(W,W,'#f8f1e2'); a=np.asarray(im).astype(np.float32)/255; y,x=np.mgrid[0:W,0:W]; 
    for c0,b in((24,34),(84,20),(W-58,34),(W-104,20)): a[:,c0:c0+b]=hexc('#d64a3e')
    for c0 in(90,150,630,690): a[c0:c0+26]=a[c0:c0+26]*.45+hexc('#e8897e')*.55
    web=.93+.07*np.sin(x*2*np.pi/16)*np.sin(y*2*np.pi/16)+.035*((x//8+y//8)%2); a=a*web[...,None]; im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); y=430; d.line((400,y,512,y-90,624,y),fill='#d64a3e',width=26,joint='curve'); raus('b_tuch',im,.03,.03)
def platine():
    H=2048; im,d=neu(W,H,'#0c1422'); l,e=neu(W,H,'#000'); a=np.asarray(im).astype(np.float32); y,x=np.mgrid[0:H,0:W]; a*=(1+.20*(((x//32)+(y//32))%2))[...,None]; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    q=np.random.default_rng(3)
    for k in range(26):    # Leiterbahnen längs mit Schrägversatz, kachelbar
        x0=int(q.integers(70,W-70)); x0=x0//22*22; p=[(x0,-20)]; yy=0; xx=x0; v=[]
        while yy<H:
            s=int(q.integers(160,420)); yy2=min(H,yy+s); v.append((xx,yy2)); yy=yy2
            if yy<H-360: dx=int(q.integers(-3,4))*22; nx=min(W-70,max(70,xx+dx)); yy+=abs(nx-xx); xx=nx; v.append((xx,yy))
            elif xx!=x0 and yy<H: yy+=abs(xx-x0); xx=x0; v.append((xx,min(H,yy)))
        v=[(x0,0)]+v; d.line(v,fill='#2a4160',width=9); c=int(q.integers(90,255)); 
        if k%2==0: e.line(v,fill=(c,int(q.integers(0,255)),0),width=6)
        for vx,vy in v[1:-1:3]: d.ellipse((vx-13,vy-13,vx+13,vy+13),fill='#8fa3b8'); d.ellipse((vx-6,vy-6,vx+6,vy+6),fill='#0c1422')
    for k in range(9): xx=int(q.integers(150,W-260)); yy=int(q.integers(100,H-300)); s=int(q.integers(90,180)); d.rounded_rectangle((xx,yy,xx+s,yy+s),8,fill='#151c2b',outline='#34445e',width=4); [d.rectangle((xx+8+i*18,yy-14,xx+17+i*18,yy),fill='#9fb0c2') or d.rectangle((xx+8+i*18,yy+s,xx+17+i*18,yy+s+14),fill='#9fb0c2') for i in range((s-10)//18)]; mitte(d,xx+s/2,yy+s/2,['KX7','FLZ','R2D','C64'][k%4],s*.24,'#5f7390'); e.rectangle((xx,yy,xx+s,yy+s),fill='#000')
    for c in(512,1536):    # leuchtende Pfeile
        for t,w in((d,34),(e,34)): t.line((380,c+60,512,c-60,644,c+60),fill='#7a5cff' if t is d else (255,0,255),width=w,joint='curve')
    raus('b_platine',im,.02,.02); cv2.imwrite(BL+'b_platine_licht.png',cv2.GaussianBlur(np.asarray(l)[:,:,::-1],(0,0),1.6))
# Dinge zum Darüberfahren (ganzes Bild = ganzer Gegenstand)
def deck(n,w,h,f): im,d=neu(w,h,'#000'); f(im,d); raus('b_'+n,im,.012,.012)
def d_laptop(im,d):
    d.rectangle((0,0,1024,1024),fill='#c3cad0'); d.rounded_rectangle((60,360,964,800),20,fill='#20262e')
    z=['QWERTZUIOPÜ+','ASDFGHJKLÖÄ#','YXCVBNM,.-<>','1234567890ß´','            ']
    for j in range(5):
        for i in range(12): x=76+i*73.5; y=374+j*84; d.rounded_rectangle((x,y,x+65,y+74),10,fill='#4a5563' if (i*7+j*3)%17 else '#f08a4b'); quer(im,x+32,y+37,z[j][i],30,'#e9eef2',180)
    d.rounded_rectangle((330,60,694,320),18,fill='#b2bac1',outline='#98a2aa',width=5); d.rectangle((0,0,1024,10),fill='#98a2aa'); d.rectangle((0,1014,1024,1024),fill='#98a2aa'); d.rounded_rectangle((420,850,604,866),8,fill='#8d979f')
def d_handy(im,d):
    a=np.zeros((1024,1024,3),np.float32); y,x=np.mgrid[0:1024,0:1024]/1024.; t=(x*.5+y*.8)[...,None]; a=hexc('#5fc6e8')*(1-t)+hexc('#ff8fae')*t; a=a*.75+.25*hexc('#8d7fe0'); im.paste(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)),(0,0)); d.rounded_rectangle((0,0,1023,1023),70,outline='#14171b',width=46); C=['#ffffff','#ffcf4a','#63cf7a','#ff6f5e','#4aa8dc','#ffffff','#a274c4','#ffcf4a','#63cf7a','#ff6f5e','#ffffff','#4aa8dc','#f08a24','#18b3a4','#2f6fd0','#ff7fa8']
    for i,c in enumerate(C): xx=140+(i%4)*200; yy=130+(i//4)*170; d.rounded_rectangle((xx,yy,xx+130,yy+130),34,fill=c); d.ellipse((xx+38,yy+38,xx+92,yy+92),fill='#00000022' if 0 else '#ffffff' if c!='#ffffff' else '#e2523c')
    quer(im,512,900,'9:41',110,'#ffffff',180)
def d_buch(im,d): d.rectangle((0,0,1024,1024),fill='#d2503a'); d.rectangle((60,60,964,964),outline='#ffe0a0',width=14); d.rectangle((86,86,938,938),outline='#ffe0a0',width=5); mitte(d,512,330,'DAS GROSSE',76,'#ffe0a0'); mitte(d,512,470,'TISCHFLITZER',96,'#fff3d6'); mitte(d,512,590,'BUCH',110,'#ffe0a0'); d.ellipse((432,690,592,850),outline='#ffe0a0',width=10)
def d_ordner(im,d): a=noise(1024,7,5); m=np.clip(.5+a,0,1)[...,None]; im.paste(Image.fromarray((np.clip(hexc('#2f6fa3')*(.82+.28*m),0,1)*255).astype(np.uint8)),(0,0)); d.rounded_rectangle((250,260,774,760),24,fill='#fffdf6',outline='#1b2a38',width=6); mitte(d,512,430,'2026',150,'#2f6fa3'); mitte(d,512,600,'A – Z',110,'#33302c'); d.rectangle((0,0,1024,36),fill='#1f4f78'); d.rectangle((0,988,1024,1024),fill='#1f4f78')
def d_tablett(im,d):
    y,x=np.mgrid[0:1024,0:1024]/1024.; h=.80+.12*np.sin((x+y)*5)+np.repeat(rausch(1,1024,3,.02),1024,0); im.paste(Image.fromarray((np.clip(h[...,None]*np.array([.95,.98,1.]),0,1)*255).astype(np.uint8)),(0,0)); d.rounded_rectangle((26,26,998,998),90,outline='#8f9ba2',width=16); d.rounded_rectangle((70,70,954,954),70,outline='#c2ccd1',width=8); [d.ellipse((512-q,512-q,512+q,512+q),outline='#a9b5bb',width=5) for q in(150,210,290)]
def d_klemm(im,d): d.rectangle((0,0,1024,1024),fill='#b5834e'); d.rectangle((70,0,954,960),fill='#fdfbf4'); [d.rectangle((130,y,894,y+7),fill='#a9c3d6') for y in range(60,940,58)]; [d.line((300,y+110,512,y-60,724,y+110),fill='#e2412e',width=60,joint='curve') for y in(240,520,800)]
def d_schneid(im,d): im.paste(Image.fromarray((np.clip(np.rot90(planks(1024,4,'#c08a52','#e6bd86',3,.08,2)),0,1)*255).astype(np.uint8)),(0,0)); d.rounded_rectangle((30,30,994,994),60,outline='#8d5f33',width=16)
def d_glasrampe(im,d): d.rectangle((0,0,1024,1024),fill='#141b30'); [d.line((230,y+150,512,y-70,794,y+150),fill='#8d6bff',width=70,joint='curve') for y in(200,480,760)]; d.rectangle((0,0,1024,24),fill='#59e0ff'); d.rectangle((0,0,24,1024),fill='#59e0ff'); d.rectangle((1000,0,1024,1024),fill='#59e0ff')
# Tischplatten
def terrazzo():
    n=2048; im,d=neu(n,n,'#ece8e0'); C=['#c9b8a2','#a9b8b4','#e2a48f','#8fa39c','#d8cdb8','#77858a','#f7f4ee','#d7b36a']
    for k in range(5200):
        x,y=r.random(2)*n; s=4+r.random()**3*24; w=np.sort(r.random(6)*6.283); p=[(math.cos(a)*s*(.6+.6*r.random()),math.sin(a)*s*(.6+.6*r.random())) for a in w]; c=C[int(r.integers(0,8))]
        for ox in(-n,0,n):
            for oy in(-n,0,n):
                if -40<x+ox<n+40 and -40<y+oy<n+40: d.polygon([(x+ox+a,y+oy+b) for a,b in p],fill=c)
    raus('t_teekueche',im,.012,.012)
def glastisch():
    n=2048; im,d=neu(n,n,'#0a101d'); [d.line((q*256,0,q*256,n),fill='#17263f',width=5) or d.line((0,q*256,n,q*256),fill='#17263f',width=5) for q in range(8)]; [d.ellipse((i*64+28,j*64+28,i*64+36,j*64+36),fill='#1c2c47') for i in range(32) for j in range(32)]; raus('t_server',im,.02,.02)
def laminat():
    n=2048; a=planks(n,3,'#d9c4a2','#ecdcc0',2,.05,1); save(BL+'t_konferenz.png',a); b=np.ones((n,n,3),np.float32)*hexc('#eceff0'); b*=1+(noise(n,300,2)*.03+noise(n,5,3)*.02)[...,None]; save(BL+'t_akten.png',b)
def stoff():
    n=1024; y,x=np.mgrid[0:n,0:n]; b=np.ones((n,n,3),np.float32)*hexc('#2f8783'); w=.86+.16*np.abs(np.sin((x+((y//16)%2)*8)*np.pi/16))*np.abs(np.sin(y*np.pi/16)); b*=(w*(1+noise(n,200,2)*.12+noise(n,6,3)*.08))[...,None]; save(BL+'b_stoff.png',b)
def stadt():      # Blick aus dem Fenster
    w,h=2048,1024; im,d=neu(w,h,'#fff'); a=np.zeros((h,w,3),np.float32); t=np.linspace(0,1,h)[:,None,None]; a[:]=hexc('#8fc6ee')*(1-t)+hexc('#eef7fb')*t; f=noise(2048,5,6)[:h]; c=np.clip((f+.02)*3.2,0,1)[...,None]*np.clip(1-t*1.2,0,1); a=a*(1-c*.85)+c*.85; im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for lage,(c0,c1,hm,n) in enumerate((('#c4d6e2','#d3e2ea',430,34),('#a4bfcf','#b9d0dc',360,26),('#86a6b8','#dfe9ee',300,20))):
        for k in range(n):
            x=int(k*w/n+r.integers(-30,30)); b=int(r.integers(50,120)); hh=int(hm*(.45+.75*r.random())); y=h-60-hh; d.rectangle((x,y,x+b,h),fill=c0); d.rectangle((x+b*.72,y,x+b,h),fill=tuple(int(v*.92) for v in Image.new('RGB',(1,1),c0).getpixel((0,0))))
            if lage: [d.rectangle((x+8+i*17,y+14+j*24,x+18+i*17,y+27+j*24),fill=c1) for i in range(int((b-12)//17)) for j in range(int((hh-20)//24)) if r.random()<.8]
            if r.random()<.3: d.rectangle((x+b*.45,y-40,x+b*.5,y),fill=c0)
    for k in range(70): x=int(r.integers(0,w)); q=int(r.integers(28,64)); d.ellipse((x-q,h-50-q,x+q,h-50+q),fill=['#7fb07a','#8fbd84','#6fa06c'][k%3])
    im=im.filter(ImageFilter.GaussianBlur(1.2)); im.save(BL+'g_buero.png')
def streifen():
    for n,a,b in(('konferenz','#f6f8f8','#2f9e8f'),('teekueche','#fffaf0','#d8443a')):
        q=256; y,x=np.mgrid[0:q,0:q]; m=(((x+y)/q*2)%1<.5); e=np.abs(((x+y)/q*2)%.5-.25); im=np.where(m[...,None],hexc(a),hexc(b)); cv2.imwrite(BL+f's_{n}.png',(np.clip(im,0,1)[:,:,::-1]*255).astype(np.uint8))
filz();zeitung();lineal('b_lineal','#dcb273','#efcf98','#3a2a1c','KORKI  30 CM');lineal('b_stahl','#c4ccd1','#aab4ba','#20262c','PRÄZISION');unterlage();ordner();stifte();tastatur();zettel();buchseiten();tuch();platine()
for n,f in(('laptop',d_laptop),('handy',d_handy),('buch',d_buch),('ordnerd',d_ordner),('tablett',d_tablett),('klemm',d_klemm),('schneid',d_schneid),('glasrampe',d_glasrampe)): deck(n,1024,1024,f)
terrazzo();glastisch();laminat();stoff();stadt();streifen()
