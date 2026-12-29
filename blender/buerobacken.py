OUT=BL+'out/'+ID+'/'; import os; os.makedirs(OUT,exist_ok=True)
if MODUS=='schau':
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=6000; sc.render.resolution_x=1100; sc.render.resolution_y=520; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard' if not SRV else 'AgX'; sc.view_settings.exposure=-.35 if not SRV else .6
    F_=[float(x) for x in sys.argv[3].split(',')]
    for n,f in enumerate(F_):
        if f<0: cam.angle=.9; cam.angle=1.7; co.location=(TX*.75,-TZ*1.5,215); ri=Vector((-TX*.75,TZ*1.45,-205)).normalized()
        else: k=int(START+f*N); p=at(k,0); a=q(k)[3]; cam.angle=1.45; v=Vector((math.sin(a),-math.cos(a),0)); co.location=p-v*9+Vector((0,0,5.2)); ri=(v+Vector((0,0,-.12+q(k)[5]*.5))).normalized()
        co.rotation_euler=(-ri).to_track_quat('Z','Y').to_euler(); sc.render.filepath=f'/tmp/b_{ID}_{n}.png'; bpy.ops.render.render(write_still=True)
    log('Bilder'); sys.exit()
def join(obs):
    dg=bpy.context.evaluated_depsgraph_get()
    for o in obs:
        if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    sets={}
    for o in obs: sets.setdefault((o.visible_shadow,o.visible_diffuse),[]).append(o)
    out=[]
    for v in sets.values():
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in v]; bpy.context.view_layer.objects.active=v[0]
        if len(v)>1: bpy.ops.object.join()
        out.append(bpy.context.view_layer.objects.active)
    return out
J={g:join(G[g]) for g in('atlas','raum','led','glas','rand') if G[g]}; log('verbunden',{k:len(v) for k,v in J.items()})
def unwrap(obs,margin):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
        for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
        o.data.uv_layers.new(name='licht')
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=margin,area_weight=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
unwrap(J['atlas'],.0009); unwrap(J['raum'],.0009); log('Aufgeklappt')
def dump(obs,name):
    V=[]
    for o in obs:
        me=o.data; me.calc_loop_triangles(); nl=len(me.loops); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); no=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); uvs=[]
        for l in('licht','tile'):
            u=np.zeros(nl*2,np.float32)
            if l in me.uv_layers: me.uv_layers[l].data.foreach_get('uv',u)
            uvs.append(u.reshape(-1,2))
        nt=len(me.loop_triangles); tl=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',tl); mi=np.empty(nt,np.int32); me.loop_triangles.foreach_get('material_index',mi); rr=np.array([ROUGH.get(m.name,.6) if m else .6 for m in me.materials] or [.6],np.float32)[mi].repeat(3); p=co[vi[tl]]; n=no[tl]; V.append(np.hstack([p[:,[0,2]],-p[:,[1]],n[:,[0,2]],-n[:,[1]],uvs[0][tl],uvs[1][tl],rr[:,None]]))
    np.save(OUT+name+'_netz.npy',np.vstack(V)); print(name,sum(len(v) for v in V)//3,'Dreiecke')
import glob as gl
for f in gl.glob(OUT+'*_netz.npy'): os.remove(f)
for g in J: dump(J[g],g)
for n,o in STR: dump([o],'s_'+n)
for n,o in TI: dump([o],'t_'+n)
if G['aussen']: dump(G['aussen'],'aussen')
json.dump(THEMA,open(OUT+'thema.json','w'))
if MODUS=='netz': log('nur Netze'); sys.exit()
for o in J.get('glas',[]): o.hide_render=True
Q=.2 if MODUS=='probe' else 1; sz=lambda n:int(n*(1 if Q==1 else .5)); sp=lambda n:max(3,int(n*Q)); BB={'DIRECT','INDIRECT'}
def bake(obs,name,w,h,spp,flt,typ='DIFFUSE'):
    if MODUS=='weiter' and os.path.exists(OUT+name+'.npy') and time.time()-os.path.getmtime(OUT+name+'.npy')<3600 and np.load(OUT+name+'.npy',mmap_mode='r').shape[:2]==(h,w): log(name,'schon da'); return
    im=bpy.data.images.new(name,w,h,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'
    for o in obs:
        o.data.uv_layers.active=o.data.uv_layers['licht']
        for m in o.data.materials: nt=m.node_tree; n=nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); n.name='ziel'; n.image=im; [setattr(x,'select',False) for x in nt.nodes]; n.select=True; nt.nodes.active=n
    sc.cycles.samples=spp
    for k,o in enumerate(obs):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type=typ,pass_filter=flt,margin=5,use_clear=k==0)
    a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); np.save(OUT+name+'.npy',a.reshape(h,w,4)[:,:,:3].astype(np.float16)); bpy.data.images.remove(im); log(name)
sf=1
bake(J['atlas'],'atlas_farbe',sz(4096),sz(4096),4,{'COLOR'}); bake(J['raum'],'raum_farbe',sz(3072),sz(3072),4,{'COLOR'})
bake([o for _,o in TI],'tisch_licht',sz(3072),sz(int(3072*TZ/TX)),sp(13*sf),BB); bake([o for _,o in STR],'strasse_licht',sz(2560),sz(2816),sp(13*sf),BB); bake(J['atlas'],'atlas_licht',sz(2560),sz(2560),sp(13*sf),BB)
if J.get('rand'): bake(J['rand'],'rand_licht',sz(2048),sz(2048),sp(13),BB)
bake(J['raum'],'raum_licht',sz(2048),sz(2048),sp(13*sf),BB)
cam=bpy.data.cameras.new('c'); cam.type='PANO'
try: cam.panorama_type='EQUIRECTANGULAR'
except Exception: cam.cycles.panorama_type='EQUIRECTANGULAR'
cam.clip_end=6000; co=bpy.data.objects.new('c',cam); co.location=(0,-6,24 if not AKT else 50); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=512; sc.render.resolution_y=256; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.6 if not SRV else .4; sc.render.filepath=OUT+'umgebung.png'; bpy.ops.render.render(write_still=True); log('fertig')
