import numpy as np, gzip, json
class Pack:
    def __init__(s): s.b=bytearray(); s.netze={}
    def put(s,a):
        while len(s.b)%4: s.b.append(0)
        o=len(s.b); s.b.extend(a.tobytes()); return o
    def netz(s,n,v,tile):
        # v: Position 3, Normale 3, Licht-UV 2, Kachel-UV 2, Rauheit, Metall
        p=v[:,:3]; lo=p.min(0); hi=p.max(0); ext=np.maximum(hi-lo,1e-3); q=np.round((p-lo)/ext*65535).astype(np.uint16); nn=v[:,3:6]/np.maximum(np.linalg.norm(v[:,3:6],axis=1,keepdims=True),1e-6); nq=np.round(nn*127).astype(np.int8); uq=np.round(np.clip(v[:,6:8],0,1)*65535).astype(np.uint16); tq=v[:,8:10].astype(np.float32); me=v[:,11] if v.shape[1]>11 else np.zeros(len(v)); rq=np.round(np.stack([v[:,10],me,me*0,me*0],1)*255).astype(np.uint8)
        by=lambda a:a.view(np.uint8).reshape(len(a),-1); key=np.ascontiguousarray(np.hstack([by(q),by(nq),by(uq),by(tq) if tile else by(nq)[:,:1],rq])); kv=key.view(np.dtype((np.void,key.shape[1]))).ravel()
        _,ix,inv=np.unique(kv,return_index=True,return_inverse=True); order=np.argsort(np.argsort(ix)); ix=np.sort(ix); inv=order[inv.ravel()]; pad=lambda a,d:np.ascontiguousarray(np.hstack([a,np.zeros((len(a),1),d)]))
        e={'n':len(ix),'lo':lo.tolist(),'ext':ext.tolist(),'pos':s.put(pad(q[ix],np.uint16)),'nor':s.put(pad(nq[ix],np.int8)),'uv':s.put(np.ascontiguousarray(uq[ix])),'ro':s.put(np.ascontiguousarray(rq[ix])),'idx':s.put(inv.astype(np.uint32)),'ni':len(inv)}
        if tile: e['tile']=s.put(np.ascontiguousarray(tq[ix]))
        s.netze[n]=e; return len(inv)//3
    def save(s,d,head):
        open(d+'netze.bin.gz','wb').write(gzip.compress(bytes(s.b),9,mtime=0)); json.dump(dict(head,netze=s.netze),open(d+'netze.json','w'),separators=(',',':'))
