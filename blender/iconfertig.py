import cv2,numpy as np,sys
for n in sys.argv[1:]:
    a=cv2.imread(f'/home/claude/kart/icons/{n}_roh.png').astype(np.float32)/255; h=a.shape[0]; Y,X=np.mgrid[0:h,0:h].astype(np.float32)/h
    hell=np.clip(a-.80,0,1)*2.2; gl=cv2.GaussianBlur(hell,(0,0),h*.012)*.5+cv2.GaussianBlur(hell,(0,0),h*.045)*.5; a=1-(1-np.clip(a,0,1))*(1-np.clip(gl*(.75 if n=='tisch' else .35),0,1))
    if n=='garten':     # Strahlen von links oben, hinter Korki schwächer
        w=np.arctan2(X+.18,Y+.30); s=sum(k*np.exp(-((w-c)/b)**2) for c,b,k in((.50,.030,.9),(.62,.022,.6),(.78,.038,1.),(.92,.020,.55),(1.06,.034,.8))); m=np.clip(1.15-np.hypot(X+.1,Y+.2)/1.25,0,1); fig=1-.88*np.exp(-(((X-.52)/.27)**4+((Y-.62)/.43)**4)); a=1-(1-a)*(1-np.clip((s*m*fig*.42)[...,None]*np.array([.62,.93,1.]),0,1))
    g=a.mean(2,keepdims=True); a=np.clip(g+(a-g)*1.14,0,1); a=np.clip((a-.5)*1.06+.515,0,1); v=1-.20*np.clip(np.hypot(X-.5,Y-.48)*1.5-.42,0,1)**1.5; a*=v[...,None]
    cv2.imwrite(f'/home/claude/kart/icons/{n}.png',np.clip(a*255+.5,0,255).astype(np.uint8))
