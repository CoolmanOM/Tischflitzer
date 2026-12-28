import sys,time; ID=sys.argv[1]; exec(open('/home/claude/kart/bl/'+('szene.py' if ID=='kueche' else 'welt.py')).read())
import numpy as np
OUT='/home/claude/kart/bl/out/'+ID+'/'; import os; os.makedirs(OUT,exist_ok=True); t0=time.time(); log=lambda *a:print(round(time.time()-t0),*a,flush=True)
def join(g):
    dg=bpy.context.evaluated_depsgraph_get(); obs=G[g]; keep=[]
    for o in obs:
        if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    # nach Schattenverhalten getrennt lassen, damit die Einstellungen beim Backen gelten
    sets={}
    for o in obs: sets.setdefault((o.visible_shadow,o.visible_diffuse),[]).append(o)
    out=[]
    for k,v in sets.items():
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in v]; bpy.context.view_layer.objects.active=v[0]
        if len(v)>1: bpy.ops.object.join()
        out.append(bpy.context.view_layer.objects.active)
    return out
J={g:join(g) for g in('atlas','raum','glas','gobo') if G[g]}; J.setdefault('glas',[]); J['strasse']=G['strasse']; J['tisch']=G['tisch']; J['aussen']=G['aussen']; J['rand']=G.get('rand',[]); log('verbunden',{k:len(v) for k,v in J.items()})
def unwrap(obs,margin):
    bpy.ops.object.select_all(action='DESELECT'); 
    for o in obs:
        o.select_set(True)
        for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
        o.data.uv_layers.new(name='licht')
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=margin,area_weight=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
unwrap(J['atlas'],.0011); log('Atlas UV'); unwrap(J['raum'],.0011); log('Raum UV')
def bake(obs,name,w,h,spp,flt):
    im=bpy.data.images.new(name,w,h,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'
    for o in obs:
        o.data.uv_layers.active=o.data.uv_layers['licht']
        for m in o.data.materials:
            nt=m.node_tree; n=nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); n.name='ziel'; n.image=im; nt.nodes.active=n
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]; sc.cycles.samples=spp
    for k,o in enumerate(obs):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt,margin=6,use_clear=k==0)
    a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); np.save(OUT+name+'.npy',a.reshape(h,w,4)[:,:,:3].astype(np.float16)); bpy.data.images.remove(im); log(name)
# Netze ausgeben
def dump(obs,name):
    V=[];rough=[]
    for o in obs:
        me=o.data; me.calc_loop_triangles(); nl=len(me.loops); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi)
        no=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); uvs=[]
        for l in('licht','tile'):
            u=np.zeros(nl*2,np.float32); 
            if l in me.uv_layers: me.uv_layers[l].data.foreach_get('uv',u)
            uvs.append(u.reshape(-1,2))
        nt=len(me.loop_triangles); tl=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',tl); mi=np.empty(nt,np.int32); me.loop_triangles.foreach_get('material_index',mi)
        rr=np.array([ROUGH.get(m.name,.6) if m else .6 for m in me.materials] or [.6],np.float32)[mi].repeat(3)
        p=co[vi[tl]]; n=no[tl]; V.append(np.hstack([p[:,[0,2]],-p[:,[1]],n[:,[0,2]],-n[:,[1]],uvs[0][tl],uvs[1][tl],rr[:,None]]))
    np.save(OUT+name+'_netz.npy',np.vstack(V)); log(name,'Netz',sum(len(v) for v in V)//3)
for g in('atlas','raum','glas','strasse','tisch','aussen','rand'):
    if J[g]: dump(J[g],g)
json.dump(dict(THEMA,rows=ROWS),open(OUT+'thema.json','w'))
for o in J['glas']: o.hide_render=True
Q=float(sys.argv[-1]) if len(sys.argv)>2 and sys.argv[-1].replace('.','').isdigit() else 1
B={'DIRECT','INDIRECT'}; sz=lambda n:int(n*(1 if Q>=1 else .25)); sp=lambda n:max(2,int(n*Q))
NUR='nur_atlas' in sys.argv
bake(J['atlas'],'atlas_farbe',sz(4096),sz(4096),sp(4),{'COLOR'})
if not NUR: bake(J['raum'],'raum_farbe',sz(4096),sz(4096),sp(4),{'COLOR'})
if not NUR: bake(J['tisch'],'tisch_licht',sz(3072),sz(1816),sp(28),B); bake(J['strasse'],'strasse_licht',sz(2048 if ID=='kueche' else 2560),sz(2048 if ID=='kueche' else 2560),sp(28),B)
bake(J['atlas'],'atlas_licht',sz(2560),sz(2560),sp(28),B)
if J['rand']: bake(J['rand'],'rand_licht',2048 if Q>=1 else 512,2048 if Q>=1 else 512,sp(28),B)
if NUR: log('fertig'); sys.exit()
bake(J['raum'],'raum_licht',sz(2048),sz(2048),sp(24),B)
# Rundumbild für Spiegelungen
nt=bpy.data.materials['garden'].node_tree; e=nt.nodes.new('ShaderNodeEmission'); t=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.name!='ziel'); nt.links.new(t.outputs[0],e.inputs[0]); e.inputs[1].default_value=5; nt.links.new(e.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
cam=bpy.data.cameras.new('c'); cam.type='PANO'
try: cam.panorama_type='EQUIRECTANGULAR'
except Exception: cam.cycles.panorama_type='EQUIRECTANGULAR'
cam.clip_end=3000; co=bpy.data.objects.new('c',cam); co.location=(0,-6,14); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=512; sc.render.resolution_y=256; sc.cycles.samples=64; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-1.6; sc.render.filepath=OUT+'umgebung.png'; bpy.ops.render.render(write_still=True); log('fertig')
