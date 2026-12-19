# Run in Blender 4.3 background mode. All construction units are sheet pixels.
from pathlib import Path
from math import sin, cos, pi, exp, atan2, acos, sqrt
import random
import bpy
from mathutils import Vector, Matrix, Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
root=Path(__file__).resolve().parents[1]
art=root/'source-art/characters'
output=root/'game/characters/durgan'
output.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0
scale=.00265
tau=2*pi
random.seed(32)
def point(x,d,y): return Vector((x,d,808-y))*scale
def clamp(v,a=0,b=1):return max(a,min(b,v))
def mix(a,b,t):return a+(b-a)*t
def smooth(t):
    t=clamp(t)
    return t*t*(3-2*t)
def sample(rows,y):
    for lo,hi in zip(rows,rows[1:]):
        if y<=hi[0]:
            return [mix(a,b,clamp((y-lo[0])/(hi[0]-lo[0]))) for a,b in zip(lo[1:],hi[1:])]
    return rows[-1][1:]
image=bpy.data.images.load(str(art/'Winter-Orc.jpg'))
image.pack()
def material(name,color=None,rough=.76,metal=0):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    p=nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if color:
        c=[(int(color[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
        p.inputs['Base Color'].default_value=c
        mat.diffuse_color=c
    else:
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=image
        mat.node_tree.links.new(tex.outputs[0],p.inputs[0])
    return mat
paint=material('Painted hide and linen')
skin=material('Painted skin',rough=.62)
leather=material('Painted leather',rough=.52)
brass=material('Antique brass','AF8448',.39,.68)
ivory=material('Ivory','E8D4A2',.44)
cord=material('Laces','543724')
olive=material('Olive','8D794D')
sole=material('Soles','2B1C16')
fur=[material('Guard hair '+str(i),c) for i,c in enumerate(['83644C','A28467','70533D','B59C7C'])]
silver=[material('Iron grey '+str(i),c) for i,c in enumerate(['66594D','867867','51473F','998B79'])]
# Skeleton in neutral stance
arm=bpy.data.armatures.new('Durgan skeleton')
rig=bpy.data.objects.new('Durgan',arm)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,head,tail,parent=None):
    b=arm.edit_bones.new(name)
    b.head=point(*head)
    b.tail=point(*tail)
    if parent:b.parent=arm.edit_bones[parent]
bone('Hips',(0,0,446),(0,0,376))
bone('Spine',(0,0,376),(0,0,285),'Hips')
bone('Chest',(0,0,285),(0,0,198),'Spine')
bone('Neck',(0,0,198),(0,-14,158),'Chest')
bone('Head',(0,-14,158),(0,-14,75),'Neck')
sides=[(-1,'.R'),(1,'.L')]
for s,k in sides:
    bone('Thigh'+k,(s*74,0,446),(s*74,-12,596),'Hips')
    bone('Calf'+k,(s*74,-12,596),(s*74,0,746),'Thigh'+k)
    bone('Foot'+k,(s*74,0,746),(s*74,-84,789),'Calf'+k)
    bone('Shoulder'+k,(s*48,0,211),(s*137,0,225),'Chest')
    bone('Arm'+k,(s*137,0,225),(s*173,5,340),'Shoulder'+k)
    bone('Forearm'+k,(s*173,5,340),(s*184,-11,432),'Arm'+k)
    bone('Hand'+k,(s*184,-11,432),(s*187,-19,509),'Forearm'+k)
bpy.ops.object.mode_set(mode='OBJECT')
# Build connected quad strips. Texture islands have independent front and back seams.
parts={}
def grid(m,joint,n,h,fn,mapper=None):
    verts,faces,uvs,weights=parts.setdefault(m,([],[],[],[]))
    start=len(verts)
    pts=[]
    for i in range(h+1):
        for j in range(n):
            p=fn(i/h,tau*j/n)
            pts.append(p)
            verts.append(point(*p))
            weights.append(joint(*p) if callable(joint) else {joint:1})
    for i in range(h):
        for j in range(n):
            front=cos(tau*(j+.5)/n)>0
            a=i*n+j
            b=i*n+(j+1)%n
            ids=[a,a+n,b+n,b]
            faces.append(tuple(start+v for v in ids))
            if mapper:
                for idx in ids:
                    x,y=mapper(*pts[idx],front)
                    uvs.append((x/1152,1-y/864))
            else:uvs.extend([(j/n,i/h),(j/n,(i+1)/h),((j+1)/n,(i+1)/h),((j+1)/n,i/h)])
def blend(a,b,t):
    t=smooth(t)
    return {a:1-t,b:t}
def trunk(x,z,y):
    if y<327:return blend('Chest','Spine',(y-250)/77)
    return blend('Spine','Hips',(y-335)/65)
def legs(k):
    def w(x,z,y):
        if y<510:return blend('Hips','Thigh'+k,(y-425)/75)
        if y<665:return blend('Thigh'+k,'Calf'+k,(y-549)/95)
        return blend('Calf'+k,'Foot'+k,(y-702)/53)
    return w
def arms(k):
    def w(x,z,y):
        if y<281:return blend('Shoulder'+k,'Arm'+k,(y-202)/69)
        if y<391:return blend('Arm'+k,'Forearm'+k,(y-299)/79)
        return blend('Forearm'+k,'Hand'+k,(y-411)/42)
    return w
def project(x,z,y,f):return (310+x if f else 843-x,y)
def loft(m,joint,rows,n=40,step=6,uv=project,shape=None):
    def sample_row(t,a):
        y=mix(rows[0][0],rows[-1][0],t)
        x,z,w,d=sample(rows,y)
        p=(x+w*sin(a),z-d*cos(a),y)
        return shape(*p,a) if shape else p
    grid(m,joint,n,max(len(rows),round((rows[-1][0]-rows[0][0])/step)),sample_row,uv)
def tube(m,joint,path,r,n=8,flat=1):
    pts=[Vector(p) for p in path]
    frames=[]
    u=Vector((0,1,0))
    for i,p in enumerate(pts):
        v=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        if abs(v.dot(u))>.99:u=v.orthogonal()
        u=(u-v*u.dot(v)).normalized()
        frames.append((u,v.cross(u)))
    def fn(t,a):
        idx=round(t*(len(pts)-1))
        u,v=frames[idx]
        return tuple(pts[idx]+(u*cos(a)*flat+v*sin(a))*(r(t) if callable(r) else r))
    grid(m,joint,n,len(pts)-1,fn)
def oval(m,joint,p,r,n=10):
    grid(m,joint,n,n//2,lambda t,a:(p[0]+r[0]*sin(a)*sin(pi*t),p[1]-r[1]*cos(a)*sin(pi*t),p[2]-r[2]*cos(pi*t)))
def tuft(m,joint,p,q,w):
    mid=tuple(mix(a,b,.45) for a,b in zip(p,q))
    tube(m,joint,[p,mid,q],lambda t:w*(1-t)+.04,5,.62)
# Face: raised brow ridge, sockets, cheekbones, nose, mouth plane and jaw.
def sculpt(x,z,y,a):
    def bump(u,v,w,h):
        return exp(-((abs(x)-u)/w)**2-((y-v)/h)**2)
    if cos(a)>0:
        z+=5*bump(17,126,10,6)-9*bump(16,115,17,6)-7*bump(25,139,11,10)
        z-=13*bump(0,132,7,16)+11*bump(0,142,11,6)+9*bump(0,159,24,9)+5*bump(0,178,22,10)
    return x,z,y
loft(skin,'Head',[(67,0,-9,1,1),(71,0,-9,22,23),(80,0,-10,34,34),(94,0,-12,41,44),(116,0,-14,44,47),(135,0,-16,44,47),(155,0,-20,42,46),(177,0,-24,38,45),(191,0,-33,28,34),(201,0,-46,15,19),(205,0,-47,1,1)],64,2,lambda x,z,y,f:project(x*.97,z,min(y,201 if f else 164),f),sculpt)
loft(skin,lambda x,z,y:blend('Head','Chest',(y-159)/52),[(142,0,-6,35,35),(185,0,0,42,39),(216,0,0,57,50),(235,0,0,61,51)],32,6,lambda x,z,y,f:project(x*.48,z,min(221,y),f))
for s,k in sides:
    # Tapered ears and cheek braids
    def ear(t,a):
        return s*(39+18*t),-17+14*t-7*cos(a)*(1-t),134-22*t+16*(1-t)*sin(a)
    grid(skin,'Head',20,12,ear,lambda x,z,y,f:project(x*.98,z,clamp(y,116,147),f))
    tube(ivory,'Head',[(s*18,-72,167),(s*18,-76,161),(s*17,-77,156),(s*16,-75,151)],lambda t:4.1*(1-t**1.6)+.2,12)
    for i in range(3):
        path=[]
        for j in range(39):
            t=j/38;a=t*22+i*tau/3
            path.append((s*(39+11*t+4*sin(a)),-28-53*t+3*cos(a),137+97*t))
        tube(silver[i],'Head',path,lambda t:3.6*(1-.42*t),6)
    tube(brass,'Head',[(s*50,-79,227),(s*50,-81,233)],6)
    tuft(silver[2],'Head',(s*50,-81,232),(s*51,-83,247),6)
for i in range(29):
    x=random.uniform(-29,29)
    z=-66+abs(x)*.35
    tuft(random.choice(silver),'Head',(x,z,176+abs(x)*.25),(x*.74,z+6,209-abs(x)*.55+random.uniform(-5,3)),random.uniform(2,4))
# Braided hair falls onto the back of the hood.
for i in range(3):
    path=[(6*sin(t*.7+i*tau/3),34+6*cos(t*.7+i*tau/3),116+t*2) for t in range(36)]
    tube(silver[i],'Head',path,5,7)

# Tunic and split coat
def coat(x,z,y):
    if y<421:return trunk(x,z,y)
    k='.L' if x>0 else '.R'
    return blend('Hips','Thigh'+k,(y-425)/106*clamp(abs(x)/40))
def hem(x,z,y,a):
    y-=smooth((y-465)/90)*(39*max(0,cos(a))**10+6*sin(a*4))
    return x,z,y
loft(paint,coat,[(161,0,9,58,39),(182,0,5,102,58),(213,0,0,134,74),(250,0,0,134,87),(280,0,0,123,89),(326,0,0,113,81),(386,0,0,98,74),(410,0,0,101,77),(467,0,2,123,85),(534,0,4,137,90),(565,0,5,136,90)],64,5,lambda x,z,y,f:project(x*(.86+.1*smooth((y-300)/100)),z,min(y,555),f),hem)
# A rounded pelt edge covers the lower seam.
for i in range(145):
    a=tau*i/145
    x,z,y=hem(136*sin(a),5-88*cos(a),559,a)
    if cos(a)>.88:continue
    tuft(random.choice(fur),coat,(x,z,y-5),(x+7*sin(a),z-8*cos(a),y+random.uniform(7,17)),6.8)
# Fur-lined hood with a separate hood volume behind the neck
loft(paint,'Chest',[(142,0,42,54,29),(158,0,47,90,43),(184,0,51,108,57),(212,0,55,99,56),(242,0,63,70,45),(262,0,73,20,18),(266,0,74,1,1)],40,5,lambda x,z,y,f:(843-x*.82,max(y,165)))
for s,k in sides:
    hood=[(s*44,62,158),(s*78,19,155),(s*100,-16,170),(s*87,-60,203),(s*67,-78,253),(s*54,-78,317),(s*44,-68,390)]
    tube(fur[0],'Chest',hood[:5],11,10)
    for i in range(147):
        t=random.uniform(.2,4)
        a=int(t)
        x,z,y=[mix(u,v,t-a) for u,v in zip(hood[a],hood[a+1])]
        da=random.uniform(-1.5,1.5)
        x+=12*sin(da);z-=11*cos(da)
        tuft(random.choice(fur),'Chest',(x,z,y-5),(x-6*s+4*sin(da),z-5,y+random.uniform(6,18)),random.uniform(2,5))
    for i in range(76):
        t=random.uniform(0,5.99)
        a=int(t)
        x,z,y=[mix(u,v,t-a) for u,v in zip(hood[a],hood[a+1])]
        x+=random.uniform(-9,9);z-=random.uniform(3,11)
        tuft(random.choice(fur),trunk,(x,z,y),(x-s*5,z-4,y+random.uniform(10,20)),random.uniform(2,5))
    # Shoulder mantle, shirt and sleeves
    def sleeveUV(x,z,y,f):
        center=sample(rows,y)[0]
        return project(s*(center+(abs(x)-center)*.64-4),z,y,True)
    rows=[(208,126,0,13,17),(226,130,0,39,44),(255,137,0,44,49),(297,154,2,42,43),(321,167,4,41,42),(339,171,5,39,40),(354,176,0,43,45),(365,180,-3,36,39),(375,181,-5,39,40),(395,182,-8,33,36),(406,184,-9,38,38),(423,184,-10,29,28),(438,184,-11,25,24)]
    loft(paint,arms(k),[(y,s*x,z,w,d) for y,x,z,w,d in rows],36,4,sleeveUV)
    def mantle(x,z,y):return blend('Chest','Arm'+k,clamp((abs(x)-89)/90)*.8)
    loft(paint,mantle,[(170,s*90,0,21,26),(193,s*107,0,47,56),(217,s*119,0,57,66),(230,s*120,0,56,61),(247,s*120,0,45,50),(276,s*101,0,23,40)],32,6,lambda x,z,y,f:project(x*.83,z,max(y,197),f))
    for i in range(81):
        a=random.random()*tau
        y=random.uniform(204,242)
        x=s*(118+52*sin(a));z=-60*cos(a)
        tuft(random.choice([fur[2],fur[0],cord]),mantle,(x,z,y),(x+s*(6+10*sin(a)),z-9*cos(a),y+random.uniform(10,27)),random.uniform(4,8))
    for i in range(45):
        a=random.random()*tau
        x=s*184+33*sin(a);z=-11-33*cos(a)
        tuft(random.choice(fur),'Forearm'+k,(x,z,414),(x+8*sin(a),z-10*cos(a),random.uniform(425,444)),4.8)
    # Broad palm, separate fingers and opposable thumb
    hand='Hand'+k
    loft(skin,hand,[(420,184*s,-12,19,18),(445,185*s,-12,25,23),(468,187*s,-16,26,27),(486,190*s,-19,22,23),(495,190*s,-19,13,16)],24,4,lambda x,z,y,f:project(s*(184+(abs(x)-184)*.59),z,clamp(y,443,483),True))
    for i in range(4):
        x=s*(194-i*4);z=-38+13*i;end=527+8*sin(i*pi/3)-4*i
        path=[(x,z,478),(x+6*s,z,498),(x+2*s,z-2,end-9),(x-9*s,z-3,end-3),(x-14*s,z-4,end)]
        tube(olive,hand,path,lambda t:7.9-t*2.8,9)
        oval(olive,hand,path[-1],(5.2,5.3,5.3))
    tube(olive,hand,[(169*s,-26,457),(159*s,-36,474),(154*s,-37,491),(155*s,-37,496)],lambda t:11-t*4,10)
    oval(olive,hand,(155*s,-37,496),(7,7,7))
    # Trousers, cuffed boots, toe boxes and soles
    def legUV(x,z,y,f):
        c=77 if y<695 else 81
        u=s*(c+(s*x-74)*.60)
        return project(u,z,clamp(y,598,728),True)
    loft(paint,legs(k),[(445,51*s,0,42,43),(500,59*s,-6,46,53),(550,69*s,-10,50,54),(582,74*s,-12,51,56),(596,74*s,-12,48,50),(612,74*s,-10,52,52),(629,74*s,-9,47,46),(642,74*s,-8,51,49),(668,74*s,-6,38,44),(705,74*s,-4,34,36)],32,5,legUV)
    loft(leather,legs(k),[(646,74*s,-7,45,47),(653,74*s,-7,46,48),(683,74*s,-5,50,49),(695,74*s,-5,48,49),(696,74*s,-5,40,41),(724,74*s,-3,35,38),(743,74*s,0,34,36),(764,74*s,-8,40,51),(780,74*s,-12,42,54)],36,3,legUV)
    foot='Foot'+k
    loft(leather,foot,[(738,74*s,0,28,31),(755,76*s,-11,36,48),(768,80*s,-26,44,64),(778,82*s,-34,48,74),(791,82*s,-34,49,75),(799,82*s,-34,48,74)],40,3,lambda x,z,y,f:project(s*(85+(s*x-82)*.40+11*smooth((y-752)/37)),z,clamp(y,751,788),True))
    loft(sole,foot,[(791,82*s,-34,49,75),(798,82*s,-34,50,76),(805,82*s,-34,48,74),(808,82*s,-34,42,69),(808.1,82*s,-34,.2,.2)],36,2,None)
    for j in range(2):
        path=[(s*74+37*sin(i*tau/28),-3-39*cos(i*tau/28),711+j*19+9*(-1)**j*sin(i*tau/28)) for i in range(29)]
        tube(cord,legs(k),path,4.2,6)
# Belt and buckle
loft(leather,'Hips',[(383,0,0,100,77),(388,0,0,106,81),(411,0,0,107,82),(418,0,0,104,80)],56,4,lambda x,z,y,f:project(x*.94,z,clamp(y+(6 if f else -3),389,421),f))
tube(brass,'Hips',[(x,-85,y) for x,y in [(-18,393),(13,393),(17,397),(17,421),(14,425),(-17,425),(-21,421),(-21,396),(-18,393)]],2.6)
tube(brass,'Hips',[(0,-89,409),(18,-89,409)],2.1)
# Assemble by material, preserving per-vertex skin weights
for mat,(verts,faces,uvs,weights) in parts.items():
    mesh=bpy.data.meshes.new(mat.name)
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=True
    layer=mesh.uv_layers.new()
    for i,p in enumerate(uvs):layer.data[i].uv=p
    obj=bpy.data.objects.new(mat.name,mesh)
    scene.collection.objects.link(obj)
    obj.parent=rig
    obj.modifiers.new('Deform','ARMATURE').object=rig
    groups={}
    for i,w in enumerate(weights):
        for key,value in w.items():
            if value<.00001:continue
            if key not in groups:groups[key]=obj.vertex_groups.new(name=key)
            groups[key].add([i],value,'REPLACE')
# Cyclic poses, solved in sagittal plane. Stance travels at constant speed.
def rot(x=0,y=0,z=0):
    return Quaternion((0,0,1),z) @ Quaternion((0,1,0),y) @ Quaternion((1,0,0),x)
def stride(t,run):
    support=.36 if run else .60
    half=94 if run else 86
    if t<support:
        u=t/support
        roll=-.14*(1-smooth(u*5))+.32*smooth((u-.72)/.28)
        return half*(2*u-1),0,roll
    u=(t-support)/(1-support)
    height=(134 if run else 54)*sin(pi*u)**1.55
    return half*cos(pi*u)+height*.28,height,.32*cos(pi*u)-.14*sin(pi*u)
rig.animation_data_create()
for name,frames in [('Idle',90),('Walk',34),('Run',22)]:
    act=bpy.data.actions.new(name)
    act.use_fake_user=True
    rig.animation_data.action=act
    run=name=='Run'
    idle=name=='Idle'
    for frame in range(frames+1):
        t=frame/frames
        phase=t*tau
        sway=sin(phase)
        dy=2+1.4*sway if idle else (29+16*cos(2*phase-1.68) if run else 15+5*cos(2*phase-.52))
        lean=.025 if idle else (.23 if run else .085)
        twist=.009*sway if idle else (.15 if run else .09)*cos(phase-.2)
        # Rotation around X draws the upper spine forward and a hanging arm back.
        turn={'Hips':rot(),'Spine':rot(lean*.72,0,-twist*.45),
              'Chest':rot(lean+.015*sway,.012*sway,-twist),
              'Neck':rot(lean*.55,0,-twist*.5),'Head':rot(lean*.28,.012*sway,-twist*.2)}
        for s,k in sides:
            u=(t+(.5 if s<0 else 0))%1
            depth,lift,roll=(0,0,0) if idle else stride(u,run)
            h=300-dy-lift-max(0,108*sin(roll),42*sin(-roll))
            length=sqrt(150**2+12**2)
            flex=acos(clamp(sqrt(depth**2+h**2)/(2*length),0,1))
            rest=atan2(12,150)
            travel=atan2(depth,h)
            turn['Thigh'+k]=rot(travel-flex+rest)
            turn['Calf'+k]=rot(travel+flex-rest)
            turn['Foot'+k]=rot(roll)
            wave=cos(tau*u-.27)
            swing=.025*sway if idle else wave*(.78 if run else .46)
            bend=.04 if idle else (1.08+.23*wave if run else .28+.12*wave)
            turn['Shoulder'+k]=turn['Chest']
            turn['Arm'+k]=rot(swing+(.32 if run else .07),-s*.055,-twist)
            turn['Forearm'+k]=rot(swing-bend,-s*.075,-twist)
            turn['Hand'+k]=rot(swing-bend*.91,-s*.045,-twist)
        for pb in rig.pose.bones:
            basis=pb.bone.matrix_local.to_quaternion()
            local=turn[pb.name]
            if pb.parent:local=turn[pb.parent.name].inverted() @ local
            pb.rotation_quaternion=basis.inverted() @ local @ basis
            pb.keyframe_insert('rotation_quaternion',frame=frame,group=pb.name)
            if pb.name=='Hips':
                pb.location=basis.inverted() @ (Vector(((2 if idle else 7)*sway,0,-dy))*scale)
                pb.keyframe_insert('location',frame=frame,group=pb.name)
    for fc in act.fcurves:
        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
rig.animation_data.action=bpy.data.actions['Idle']
scene.frame_end=90
scene.frame_set(0)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(art/'Durgan.blend'))
bpy.ops.export_scene.gltf(filepath=str(output/'durgan.glb'),export_format='GLB',export_animation_mode='ACTIONS',export_force_sampling=True,export_optimize_animation_size=False,export_yup=True)
