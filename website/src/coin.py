# Draws the Qilvano mark as metal coins. Run: blender -b --factory-startup -P coin.py -- out.png scale samples
import bpy, bmesh, math, sys
from mathutils import Euler
out,scale,samples=sys.argv[sys.argv.index('--')+1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def metal(name,col,rough,aniso=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=rough
    if aniso:
        n=m.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=260; n.inputs['Detail'].default_value=3
        u=m.node_tree.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=aniso; u.inputs['Distance'].default_value=.004
        m.node_tree.links.new(n.outputs['Fac'],u.inputs['Height']); m.node_tree.links.new(u.outputs['Normal'],b.inputs['Normal'])
    return m
silver=metal('silver',(.80,.84,.92),.17); blue=metal('blue',(.035,.085,.42),.34,.35); edge=metal('edge',(.66,.71,.82),.24)
parts=[]
def prism(name,pts,z0,z1,mat,bevel=.012,holes=None):
    bm=bmesh.new(); vs=[bm.verts.new((x,y,z0)) for x,y in pts]; f=bm.faces.new(vs)
    r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,z1-z0))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return done(name,bm,mat,bevel)
def done(name,bm,mat,bevel):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=False
    for p in me.polygons: p.use_smooth=True
    n=o.modifiers.new('w','WEIGHTED_NORMAL'); n.keep_sharp=True
    parts.append(o); return o
def ring(name,r0,r1,z0,z1,mat,a0=0,a1=360,n=256,bevel=.012,reeds=0):
    bm=bmesh.new(); full=a1-a0>=360; N=n if full else n+1; rows=[]
    for i in range(N):
        a=math.radians(a0+(a1-a0)*i/n); q=r1-(.012 if reeds and i%4 in(0,1) else 0)
        rows.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for r,z in((r0,z0),(q,z0),(q,z1),(r0,z1))])
    for i in range(N if full else N-1):
        A,B=rows[i],rows[(i+1)%N]
        for k in range(4): bm.faces.new((A[k],B[k],B[(k+1)%4],A[(k+1)%4]))
    if not full: bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return done(name,bm,mat,bevel)
S=1/470; P=lambda x,y:((x-512)*S,-(y-505)*S)
def capsule(a,b,w):
    (x0,y0),(x1,y1)=P(*a),P(*b); t=math.atan2(y1-y0,x1-x0); r=w*S/2; k=20
    return [(x1+r*math.cos(t-math.pi/2+math.pi*i/k),y1+r*math.sin(t-math.pi/2+math.pi*i/k)) for i in range(k+1)]+[(x0+r*math.cos(t+math.pi/2+math.pi*i/k),y0+r*math.sin(t+math.pi/2+math.pi*i/k)) for i in range(k+1)]
H=.085                                    # half thickness
ring('body',.0005,1.02,-H+.02,H-.02,blue,bevel=0)
ring('edge',.985,1.075,-H-.012,H+.012,edge,n=720,bevel=.006,reeds=1)
ring('rim',.955,1.05,H-.03,H+.028,silver,bevel=.014)
q=ring('q',232*S,304*S,H-.03,H+.034,silver,a0=-49+15.5,a1=311-15.5,n=200); q.location=(0,15*S,0)
prism('v1',capsule((392,392),(512,604),64),H-.03,H+.034,silver); prism('v2',capsule((512,604),(632,392),64),H-.03,H+.0345,silver)
prism('tail',capsule((628,626),(770,788),72),H-.03,H+.036,silver)
def coin(loc,rot):
    e=bpy.data.objects.new('coin',None); sc.collection.objects.link(e); e.location=loc; e.rotation_euler=Euler([math.radians(v) for v in rot],'XYZ')
    for p in parts:
        c=p.copy(); sc.collection.objects.link(c); c.parent=e; c.location=p.location
base=list(parts)
coin((.10,0,.02),(74,0,-24)); coin((-1.22,1.55,.62),(66,16,26)); coin((1.50,1.9,-.66),(98,-14,-46)); 
for p in base: p.hide_render=True
def light(loc,size,power,col,look=(0,0,0),sy=None):
    d=bpy.data.lights.new('l','AREA'); d.energy=power; d.color=col; d.size=size
    if sy: d.shape='RECTANGLE'; d.size_y=sy
    o=bpy.data.objects.new('l',d); sc.collection.objects.link(o); o.location=loc
    from mathutils import Vector
    o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light((-3.2,-3.4,3.6),1.6,215,(1,1,1),sy=4); light((3.6,-1.6,1.2),.7,190,(.55,.70,1),sy=4.5); light((.4,3.2,4.2),4,420,(.45,.60,1)); light((0,-5,-2.4),5,60,(.30,.42,1)); light((-3.8,1.5,-.5),.8,170,(.9,.95,1),sy=4)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.020,.035,.13,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(.10,-6.9,.55); co.rotation_euler=(math.radians(86.2),0,0); cam.lens=62
cam.dof.use_dof=True; cam.dof.focus_distance=6.75; cam.dof.aperture_fstop=1.1
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=int(samples); c.use_denoising=True; c.max_bounces=6; c.device='CPU'
sc.render.film_transparent=True; sc.render.resolution_x=1500; sc.render.resolution_y=1320; sc.render.resolution_percentage=int(scale)
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.threads_mode='FIXED'; sc.render.threads=3
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
