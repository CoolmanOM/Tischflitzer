# Packt alles für das Spiel: Bauten, Licht, Umland, Pflanzen, Zuschauer
import numpy as np, cv2, json, os, sys
sys.path.insert(0,'/home/claude/kart/bl'); from pack import Pack; from pyoidn import denoise
ID=sys.argv[1]; I=f'/home/claude/kart/bl/land/{ID}_'; O=f'/home/claude/tischflitzer/assets/{ID}/'; os.makedirs(O,exist_ok=True)
L=lambda n:np.load(I+n+'.npy').astype(np.float32); dn=lambda n:denoise(np.ascontiguousarray(np.clip(L(n),0,60)),filter_type='RTLightmap')
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055)
def out(n,lin,sc,q): im=np.clip(srgb(np.clip(lin/sc,0,1))*255+.5,0,255).astype(np.uint8)[::-1]; cv2.imwrite(O+n+'.webp',cv2.cvtColor(im,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,q]); print(n,im.shape,os.path.getsize(O+n+'.webp')//1024,'KB max %.2f'%lin.max(),'p99.5 %.2f'%np.percentile(lin[::7,::7],99.5))
SC={'bauten':1.5,'licht':2.,'bilder':1.5}
c=L('bauten_farbe'); a=c*cv2.resize(dn('bauten_licht'),(c.shape[1],c.shape[0]),interpolation=cv2.INTER_LINEAR); out('bauten',a,SC['bauten'],84); del a,c
ta=L('tafeln'); bl=cv2.GaussianBlur(dn('bauten_licht'),(0,0),1.5)@np.array([.3,.6,.1],np.float32); hh,ww=bl.shape; q=ta[:,6:8].reshape(-1,3,2).mean(1).repeat(3,0); hell=bl[np.clip((q[:,1]*hh).astype(int),0,hh-1),np.clip((q[:,0]*ww).astype(int),0,ww-1)]; tn=ta[:,3:6].reshape(-1,3,3)[:,0]
for a in range(0,len(ta)-5,6): hell[a:a+6]=hell[a:a+6].mean()
ta=np.hstack([ta[:,:11],np.clip(hell/2,0,1)[:,None]]); cv2.imwrite(O+'tafeln.webp',cv2.imread(f'/tmp/tafel_{ID}.png'),[cv2.IMWRITE_WEBP_QUALITY,88])
s=dn('licht'); out('licht',s,SC['licht'],86)
P=Pack(); print('Bauten',P.netz('bauten',L('netz'),False),'Dreiecke'); print('Tafeln',P.netz('tafeln',ta,True)); r=np.load(I+'ring.npz'); D=json.load(open(I[:-1]+'.json')); nr,nw=r['p'].shape[:2]
pf=L('pflanzen'); le=L('leute'); land={'nr':nr,'nw':nw,'ringP':P.put(r['p'].astype(np.float32)),'ringC':P.put(np.clip(r['c']/SC['licht'],0,4).astype(np.float32)),'pf':P.put(pf),'npf':len(pf),'innen':int(sum((np.abs(pf[:,0]-(D['x0']+(D['nx']-1)*D['c']/2))<(D['nx']-1)*D['c']/2)&(np.abs(pf[:,2]-(D['z0']+(D['nz']-1)*D['c']/2))<(D['nz']-1)*D['c']/2))),'le':P.put(le),'nle':len(le),'mass':json.load(open(I+'teile/mass.json')),'mean':D['mean']}
sys.argv=['x']; from landlib import LICHT; q=LICHT[ID]; v=np.array([q['sonne'][0],-q['sonne'][2],q['sonne'][1]]); v=v/np.linalg.norm(v)
lum=s@np.array([.3,.6,.1],np.float32); h,w=lum.shape; lum=cv2.GaussianBlur(lum,(0,0),w/2048*2.5); N=D['N']; tab=[]; W=(D['nx']-1)*D['c']; T=(D['nz']-1)*D['c']
for i in range(0,N,2):
    x,_,z,hh,_=D['pts'][i]
    for k in range(5): e=(.5-(k+.5)/5)*2*D['HALF']; a=x+np.cos(hh)*e; b=z-np.sin(hh)*e; tab.append(float(lum[min(h-1,max(0,int((1-(b-D['z0'])/T)*h))),min(w-1,int((a-D['x0'])/W*w))]))
tab=np.array(tab); hi=np.percentile(tab,92); lo=min(np.percentile(tab,2),hi*.45); print('Licht %.2f..%.2f'%(lo,hi),'im Schatten',(tab<(lo+hi)/2).mean().round(2))
P.save(O,{'scale':SC,'land':land,'thema':{'sonne':v.tolist(),'licht':list(q['farbe'])},'sonne':[int(x) for x in np.clip((tab-lo)/(hi-lo)*99,0,99)]}); print(ID,'fertig',sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'KB')
