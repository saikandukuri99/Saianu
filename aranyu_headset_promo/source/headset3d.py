"""ARANYU headset: procedural Blender model, studio lighting and shot animation.
usage: python headset3d.py SHOT START END OUTDIR [--w 1280 --spp 40 --step 1 --blend file.blend]"""
import bpy, math, sys, os, argparse
from mathutils import Vector
import numpy as np
pi=math.pi
def lerp(a,b,t): return a+(b-a)*t
def sm(t): t=max(0,min(1,t)); return t*t*t*(t*(6*t-15)+10)
def eo(t,p=4): t=max(0,min(1,t)); return 1-(1-t)**p

# ---------- geometry helpers
def fillet(pts,n=8):
    """pts: (a,r,fillet_radius) open polyline -> smooth points"""
    out=[]
    for i,(x,y,f) in enumerate(pts):
        p=Vector((x,y))
        if f==0 or i in(0,len(pts)-1): out.append(p);continue
        u=(Vector(pts[i-1][:2])-p); v=(Vector(pts[i+1][:2])-p)
        d=min(f,u.length*.49,v.length*.49); s=p+u.normalized()*d; e=p+v.normalized()*d
        for k in range(n+1):
            t=k/n; out.append(s*(1-t)**2+p*2*t*(1-t)+e*t*t)
    return out
def mesh(name,verts,faces,mat,parent=None):
    m=bpy.data.meshes.new(name); m.from_pydata(verts,[],faces); m.update()
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat); o.parent=parent
    import bmesh
    b=bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6)
    bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free()
    return o
YS=.87
def lathe(name,prof,mat,parent,closed=False,N=192,ys=YS):
    P=len(prof); v=[];f=[]
    for i in range(N):
        c,s=math.cos(2*pi*i/N),math.sin(2*pi*i/N)
        v+=[(a,r*c*ys,r*s) for a,r in prof]
    for i in range(N):
        j=(i+1)%N
        for k in range(P if closed else P-1):
            l=(k+1)%P; f.append((i*P+k,j*P+k,j*P+l,i*P+l))
    return mesh(name,v,f,mat,parent)
def sweep(name,path,width,thick,mat,parent=None,exp=4,M=40,plane='xz',off=None):
    """superellipse section along a planar path"""
    n=len(path); v=[];f=[]
    for i,p in enumerate(path):
        p=Vector(p); t=(Vector(path[min(i+1,n-1)])-Vector(path[max(i-1,0)])).normalized()
        w=Vector((0,1,0)) if plane=='xz' else Vector((1,0,0)); nn=t.cross(w).normalized()
        W=width(i/(n-1)); T=thick(i/(n-1)); O=off(i/(n-1)) if off else 0
        for k in range(M):
            a=2*pi*k/M; c,s=math.cos(a),math.sin(a)
            q=p+w*(W*math.copysign(abs(c)**(2/exp),c))+nn*(O+T*math.copysign(abs(s)**(2/exp),s)); v.append(q)
    for i in range(n-1):
        for k in range(M): l=(k+1)%M; f.append((i*M+k,i*M+l,(i+1)*M+l,(i+1)*M+k))
    f+=[tuple(range(M)),tuple(range((n-1)*M,n*M))]
    return mesh(name,v,f,mat,parent)

# ---------- materials
def mat(name,col,metal=0,rough=.4,bump=None,aniso=0,coat=0,sheen=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=(*col,1); I['Metallic'].default_value=metal; I['Roughness'].default_value=rough
    I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.12
    if sheen: I['Sheen Weight'].default_value=sheen; I['Sheen Roughness'].default_value=.4
    if aniso:
        I['Anisotropic'].default_value=aniso
        t=nt.nodes.new('ShaderNodeTangent'); t.direction_type='RADIAL'; t.axis='X'; nt.links.new(t.outputs[0],I['Tangent'])
    if bump:
        kind,scale,st=bump; tc=nt.nodes.new('ShaderNodeTexCoord'); bp=nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=.004
        if kind=='leather':
            x=nt.nodes.new('ShaderNodeTexVoronoi'); x.feature='SMOOTH_F1'; x.inputs['Scale'].default_value=scale; o=x.outputs['Distance']
        elif kind=='mesh':
            x=nt.nodes.new('ShaderNodeTexVoronoi'); x.inputs['Randomness'].default_value=0; x.inputs['Scale'].default_value=scale; o=x.outputs['Distance']
        else:
            x=nt.nodes.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=4; o=x.outputs[0]
        nt.links.new(tc.outputs['Object'],x.inputs['Vector']); nt.links.new(o,bp.inputs['Height']); nt.links.new(bp.outputs[0],I['Normal'])
    return m

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    G={}
    shell=mat('SoftTouch_Emerald',(.006,.030,.024),0,.38,('noise',900,.06),coat=.15)
    disc=mat('Spun_Emerald',(.02,.085,.066),1,.30,aniso=.85)
    champ=mat('Champagne_Metal',(.83,.60,.38),1,.20)
    satin=mat('Champagne_Satin',(.80,.58,.37),1,.34)
    lea=mat('Leather',(.010,.017,.015),0,.46,('leather',210,.30),sheen=.15)
    fab=mat('Acoustic_Mesh',(.018,.024,.022),0,.8,('mesh',70,1.0))
    dark=mat('Black_Polymer',(.004,.005,.005),0,.45)
    cop=mat('Copper_Coil',(.75,.30,.12),1,.25)
    cone=mat('Driver_Cone',(.03,.032,.032),.3,.35)
    root=bpy.data.objects.new('HEADSET',None); bpy.context.collection.objects.link(root); G['root']=root
    # headband
    def arch(t0,t1,n=140):
        out=[]
        for i in range(n):
            t=lerp(t0,t1,i/(n-1)); c,s=math.cos(t),math.sin(t)
            out.append((.80*math.copysign(abs(c)**.86,c),0,.60+.80*abs(s)**.90))
        return out
    bw=lambda t:lerp(.085,.165,sm(1-abs(2*t-1))**.7)
    sweep('Headband',arch(.10,pi-.10),bw,lambda t:.026,shell,root,exp=5)
    sweep('Headband_Inlay',arch(.22,pi-.22),lambda t:bw(t)*.34,lambda t:.004,satin,root,exp=5,off=lambda t:-.0265)
    sweep('Headband_Pad',arch(.42,pi-.42),lambda t:bw(t)*.93,lambda t:.012+.034*min(1,(1-abs(2*t-1))*5)**.5,lea,root,exp=2.6,off=lambda t:.045)
    G['cups']=[]
    for sgn,nm in((1,'L'),(-1,'R')):
        # fixed arm
        arm=bpy.data.objects.new('Arm_'+nm,None); bpy.context.collection.objects.link(arm); arm.parent=root
        arm.location=(.775*sgn,0,0)
        stem=[(.024*sgn*(1-0*k),0,lerp(.47,.74,k/20)) for k in range(21)]
        sweep('Slider_'+nm,stem,lambda t:.042,lambda t:.011,champ,arm,exp=5)
        collar=[(.024*sgn,0,lerp(.665,.70,k/6)) for k in range(7)]
        sweep('Collar_'+nm,collar,lambda t:.092,lambda t:.031,champ,arm,exp=5)
        yk=[(.0,.405*math.cos(a),.468*math.sin(a)) for a in np.linspace(-.04,pi+.04,120)]
        yo=sweep('Yoke_'+nm,yk,lambda t:.034,lambda t:.0125,champ,arm,exp=5,plane='yz')
        hub=[(.012*sgn,0,lerp(.462,.515,k/6)) for k in range(7)]
        sweep('Hub_'+nm,hub,lambda t:.062,lambda t:.028,champ,arm,exp=4)
        for s in(1,-1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.030,depth=.075,location=(0,s*.385,0),rotation=(pi/2,0,0))
            o=bpy.context.object; o.name='Pivot_'+nm; o.parent=arm; o.data.materials.append(champ)
            bv=o.modifiers.new('b','BEVEL'); bv.width=.005; bv.segments=4; bv.limit_method='ANGLE'; bpy.ops.object.shade_smooth()
        cup=bpy.data.objects.new('Cup_'+nm,None); bpy.context.collection.objects.link(cup); cup.parent=root
        cup.location=(.715*sgn,0,0); cup.rotation_euler=(0,math.radians(3*sgn),0 if sgn>0 else pi)
        P={}
        # local +X = outward
        P['shell']=lathe('Shell_'+nm,fillet([(-.028,.30,0),(-.028,.392,.012),(.04,.412,.05),(.125,.398,.05),(.168,.352,.045),(.170,.338,.004),(.150,.334,.004),(.150,0.0001,0)]),shell,cup)
        P['seam']=lathe('Seam_'+nm,fillet([(-.040,.30,0),(-.040,.386,.004),(-.026,.386,.004),(-.026,.30,0)]),champ,cup)
        P['ring']=lathe('Ring_'+nm,fillet([(.150,.337,0),(.176,.337,.006),(.180,.322,.006),(.166,.306,.004),(.150,.305,0)]),champ,cup)
        d=[(.157+.010*(k/40)**2,max(1e-4,.305*k/40)) for k in range(41)]
        P['disc']=lathe('Disc_'+nm,[Vector(q) for q in d],disc,cup)
        # logo: arch + dot monogram, bevelled
        cu=bpy.data.curves.new('Logo_'+nm,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0085; cu.bevel_resolution=6; cu.use_fill_caps=True
        L=.082
        pts=[(-.80,-1),(-.12,.86),(0,1.0),(.12,.86),(.80,-1)]
        sp=cu.splines.new('BEZIER'); sp.bezier_points.add(4)
        for bpnt,(x,y) in zip(sp.bezier_points,pts):
            bpnt.co=(0,x*L,y*L); bpnt.handle_left_type=bpnt.handle_right_type='AUTO' if abs(x)<.05 else 'VECTOR'
        lo=bpy.data.objects.new('Logo_'+nm,cu); bpy.context.collection.objects.link(lo); lo.parent=cup; lo.location=(.160,0,0); lo.data.materials.append(champ); lo.scale=(.7,1,1)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.0165,location=(.159,0,-.050)); o=bpy.context.object; o.parent=cup; o.scale=(.45,1,1); o.data.materials.append(champ); bpy.ops.object.shade_smooth(); o.name='LogoDot_'+nm
        P['logo']=lo; P['dot']=o
        # cushion
        cs=[]
        for k in range(56):
            a=2*pi*k/56; c,s=math.cos(a),math.sin(a)
            cs.append(Vector((-.108+.070*math.copysign(abs(c)**.78,c),.302+.090*math.copysign(abs(s)**.78,s))))
        P['cush']=lathe('Cushion_'+nm,cs,lea,cup,closed=True)
        P['piping']=lathe('Piping_'+nm,[Vector((-.170+.004*math.cos(q),.268+.004*math.sin(q))) for q in np.linspace(0,2*pi,13)[:-1]],dark,cup,closed=True)
        P['fab']=lathe('Fabric_'+nm,[Vector((-.055-.012*(1-(k/20)**2),max(1e-4,.235*k/20))) for k in range(21)],fab,cup)
        # driver
        P['drv']=lathe('Driver_'+nm,fillet([(-.045,.0001,0),(-.040,.05,.01),(-.012,.075,.01),(-.040,.155,.02),(-.046,.175,.01),(-.036,.195,.006),(-.036,.225,.006),(-.005,.225,.005),(-.005,.0001,0)]),cone,cup)
        P['drvring']=lathe('DriverRing_'+nm,fillet([(-.038,.198,0),(-.046,.200,.004),(-.046,.222,.004),(-.030,.227,.004),(-.004,.227,0)]),cop,cup)
        P['mag']=lathe('Magnet_'+nm,fillet([(-.005,.0001,0),(-.005,.12,.004),(.04,.12,.01),(.04,.0001,0)]),satin,cup)
        for k,o in P.items(): o['rest']=o.location.x
        # control details on rear rim
        for i,(ang,w) in enumerate([(-.62,.030),(-.85,.030),(-1.08,.030)]):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.017,depth=.012); b=bpy.context.object; b.name=f'Button_{nm}{i}'
            r=.409; b.location=(.050,r*YS*math.cos(ang),r*math.sin(ang)); n=Vector((0,math.cos(ang)/YS,math.sin(ang)))
            b.rotation_euler=n.to_track_quat('Z','Y').to_euler(); b.scale=(1,1,1); b.parent=cup; b.data.materials.append(champ)
            bv=b.modifiers.new('b','BEVEL'); bv.width=.003; bv.segments=3; bpy.ops.object.shade_smooth()
        G['cups'].append((cup,P,sgn))
    return G

# ---------- lights
def area(name,loc,target,size,power,col=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=power; l.color=col
    o=bpy.data.objects.new(name,l); bpy.context.collection.objects.link(o); aim(o,loc,target); return o
def aim(o,loc,tgt,roll=0):
    o.location=loc; q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_euler=q.to_euler()
    if roll: o.rotation_euler.rotate_axis('Z',roll)
def studio(scene):
    w=bpy.data.worlds.new('W'); scene.world=w; w.use_nodes=True
    nt=w.node_tree; bg=nt.nodes['Background']
    # soft vertical gradient so metals never reflect flat black
    tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB')
    mp=nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-1
    nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],mp.inputs[0]); nt.links.new(mp.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0])
    r.color_ramp.elements[0].color=(.010,.018,.016,1); r.color_ramp.elements[1].color=(.10,.13,.12,1)
    c=(0,0,.45); L={}
    L['key']=area('Key',(-2.6,-3.2,3.0),c,(1.6,2.6),170,(1,.95,.88))
    L['top']=area('Top',(0,.2,4.0),c,(3.2,1.0),110,(1,.98,.95))
    L['rimL']=area('RimL',(-3.4,2.2,1.2),c,(.5,3.4),190,(.72,1,.90))
    L['rimR']=area('RimR',(3.4,2.0,1.4),c,(.5,3.4),240,(1,.80,.58))
    L['fill']=area('Fill',(3.2,-3.0,.2),c,(2.6,2.6),38,(.80,1,.94))
    L['strip']=area('Strip',(.9,-4,.6),c,(.22,3.2),50,(1,1,1))
    return L

# ---------- shots (t in seconds from shot start, D duration)
SH={'s1':3.0+1,'s2':4.0,'s3':2.0,'s4':2.0,'s5':4.0,'s6':6.0}
def pose(shot,t,G,cam,L,base):
    R=G['root']; R.location=(0,0,0); R.rotation_euler=(0,0,0); D=SH[shot]; u=t/D
    for k,o in L.items(): o.data.energy=base[k]
    cd=cam.data; cd.dof.use_dof=True
    for cup,P,s in G['cups']:
        for o in P.values(): o.location.x=o['rest']
    if shot=='s1':   # macro glide over the ear-cup, light sweeps on
        R.rotation_euler[2]=math.radians(lerp(-62,-46,u)); cd.lens=95
        aim(cam,(lerp(-.45,.10,u),-3.1,lerp(.42,.26,u)),(lerp(.12,.36,u),-.55,lerp(.16,.02,u)),math.radians(lerp(-7,0,u)))
        for k in L: L[k].data.energy=base[k]*(.02+.98*eo((t-1.6)/2.2,2)) if k not in('rimR','strip','rimL') else base[k]
        x=lerp(-4.5,3.2,sm(t/3.4)); aim(L['strip'],(x,-3.4,1.2),(.4,-.5,0)); L['strip'].data.energy=170
        L['rimR'].data.energy=base['rimR']*eo((t-.5)/1.6,2); L['rimL'].data.energy=base['rimL']*eo((t-.1)/1.4,2)
        cd.dof.focus_distance=2.5; cd.dof.aperture_fstop=.9
    elif shot=='s2': # hero spin reveal with fast settle
        a=lerp(-250,-38,eo(t/2.6,4))+u*14; R.rotation_euler=(math.radians(lerp(12,4,eo(u,3))),math.radians(lerp(-10,-5,u)),math.radians(a))
        cd.lens=70; aim(cam,(0,lerp(-6.6,-7.5,eo(t/2,3))+.25*u,.85),(0,0,.49)); cd.dof.focus_distance=6.9; cd.dof.aperture_fstop=2.8
    elif shot=='s3': # cushion macro
        R.rotation_euler[2]=math.radians(lerp(38,48,u)); cd.lens=80
        aim(cam,(lerp(.05,-.15,u),-3.0,.35),(lerp(.16,.08,u),0,lerp(.02,.05,u)),math.radians(4)); cd.dof.focus_distance=3.35; cd.dof.aperture_fstop=1.2
    elif shot=='s4': # headband / slider macro
        R.rotation_euler[2]=math.radians(lerp(-40,-28,u)); cd.lens=80
        aim(cam,(lerp(-.2,.3,u),-3.2,1.75),(lerp(.30,.22,u),-.1,lerp(.82,.90,u)),math.radians(-6)); cd.dof.focus_distance=3.1; cd.dof.aperture_fstop=1.3
    elif shot=='s5': # exploded ear cup
        e=eo((t-.25)/1.5,4)*(1-sm((t-3.25)/.7)); R.rotation_euler[2]=math.radians(lerp(-40,-24,u))
        off=dict(disc=.62,ring=.44,logo=.78,dot=.78,shell=.16,seam=.16,mag=-.10,drv=-.24,drvring=-.24,fab=-.42,cush=-.60,piping=-.60)
        cd.lens=62; 
        for cup,P,s in G['cups']:
            if s>0:
                for k,o in P.items(): o.location.x=o['rest']+e*off[k]
        c=R.rotation_euler[2]; hx=.74; tgt=Vector((hx*math.cos(c),hx*math.sin(c),.04))
        aim(cam,(tgt.x+lerp(-.2,.15,u),-4.2,.62),tgt+Vector((0,0,.06))); cd.dof.focus_distance=3.75; cd.dof.aperture_fstop=3.2
    elif shot=='s6': # price hero, right of frame, floating
        a=lerp(75,34,eo(t/1.6,4))-u*16
        R.rotation_euler=(math.radians(5),math.radians(7),math.radians(a)); R.location.z=.022*math.sin(2*pi*t/4)
        cd.lens=70; aim(cam,(0,-7.5,.8),(0,0,.49)); cam.data.shift_x=-.20; cd.dof.focus_distance=7.0; cd.dof.aperture_fstop=4
    if shot!='s6': cd.shift_x=0
    if REEL: reel(shot,t,u,G,cam,cd)

REEL=False
def reel(shot,t,u,G,cam,cd):
    """9:16 camera framing; the product animation itself is unchanged"""
    if shot=='s1':
        cd.lens=92; aim(cam,(lerp(-.25,.12,u),-3.1,lerp(.36,.22,u)),(lerp(.33,.43,u),-.55,lerp(-.02,-.07,u)),math.radians(lerp(-7,0,u)))
    elif shot=='s3':
        cd.lens=100; aim(cam,(lerp(.12,-.05,u),-3.0,.30),(lerp(.53,.49,u),.45,lerp(-.15,-.12,u)),math.radians(4))
    elif shot=='s4':
        cd.lens=74; aim(cam,(lerp(-.1,.3,u),-3.2,1.65),(lerp(.36,.30,u),-.1,lerp(.80,.86,u)),math.radians(-6))
    elif shot=='s5':
        c=G['root'].rotation_euler[2]; tgt=Vector((.74*math.cos(c),.74*math.sin(c),-.02)); cd.lens=55
        aim(cam,(tgt.x+lerp(-.2,.15,u),-4.3,.62),tgt,math.radians(lerp(-84,-72,u)))

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('shot');ap.add_argument('a',type=int);ap.add_argument('b',type=int);ap.add_argument('out')
    ap.add_argument('--w',type=int,default=1280);ap.add_argument('--spp',type=int,default=40);ap.add_argument('--step',type=int,default=1);ap.add_argument('--reel',action='store_true');ap.add_argument('--blend');ap.add_argument('--fps',type=int,default=30)
    A=ap.parse_args(); REEL=A.reel; G=build(); S=bpy.context.scene; L=studio(S); base={k:o.data.energy for k,o in L.items()}
    cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); S.collection.objects.link(cam); S.camera=cam
    S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.samples=A.spp; C.use_adaptive_sampling=True; C.adaptive_threshold=.03
    C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.max_bounces=5; C.diffuse_bounces=2; C.glossy_bounces=4; C.caustics_reflective=False; C.caustics_refractive=False; C.sample_clamp_indirect=4
    S.render.use_persistent_data=True; S.render.film_transparent=True; S.render.resolution_x=A.w; S.render.resolution_y=A.w*16//9 if A.reel else A.w*9//16; S.render.resolution_percentage=100
    S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.compression=30
    S.view_settings.view_transform='AgX'
    try: S.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    S.view_settings.exposure=.35
    os.makedirs(A.out,exist_ok=True)
    if A.blend:
        # bake motion to keyframes so the .blend plays back
        S.render.fps=A.fps; S.frame_start=1; S.frame_end=int(SH[A.shot]*A.fps)
        obs=[G['root'],cam]+[o for c,P,s in G['cups'] for o in P.values()]
        for f in range(0,S.frame_end,2):
            pose(A.shot,f/A.fps,G,cam,L,base)
            for o in obs: o.keyframe_insert('location',frame=f+1); o.keyframe_insert('rotation_euler',frame=f+1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.blend),compress=True); sys.exit()
    import time
    for f in range(A.a,A.b,A.step):
        p=f'{A.out}/{A.shot}_{f:04d}.png'
        if os.path.exists(p): continue
        t0=time.time(); pose(A.shot,f/A.fps,G,cam,L,base); S.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True); print('FRAME',A.shot,f,round(time.time()-t0,1),flush=True)
