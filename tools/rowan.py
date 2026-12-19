# Run with Blender 4.3 in background mode from the project root.
import bpy, sys, os, random
from pathlib import Path
from math import *
from mathutils import Vector as V, Quaternion, Euler, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
root=Path(__file__).resolve().parents[1]
art=root/'source-art/characters'
out=root/'game/characters/rowan'
out.mkdir(exist_ok=True)
random.seed(8)
verts=[]; faces=[]; mids=[]; weights=[]; mats=[]
def material(name,h,metal=0,rough=.56,glow=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    c=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    m.diffuse_color=c
    b=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',c),('Roughness',rough),('Metallic',metal),('Emission Color',c),('Emission Strength',glow)]: b.inputs[k].default_value=v
    mats.append(m);return len(mats)-1
skin=material('Honey','CF8665')
rose=material('Ear blush','A85141')
lip=material('Rosewood','A23A3F')
pink=material('Lower lip','CA5B55')
ink=material('Lash','30151F')
hair=material('Auburn','70212A',0,.42)
copper=material('Burnished copper','A83624',0,.4)
shine=material('Cinnamon','CC5628')
wine=material('Cordovan','50222B')
leather=material('Oxblood leather','723427',0,.42)
gold=material('Antique gold','EDAD4A',.69,.29)
light=material('Electrum','FFDA83',.56,.27)
green=material('Fir velvet','103B39')
jade=material('Juniper','176359')
sage=material('Patina','4B9880')
linen=material('Unbleached silk','FFE1B1')
amber=material('Marigold','E98C23')
rust=material('Russet','B9431D')
gem=material('Fire opal','FF7219',.25,.2,.28)
white=material('Pearl','FFF1DD')
iris=material('Malachite','218D77',.1,.28)
glint=material('Catchlight','FFFBE8',0,.3,.7)
leafmat=material('Maple flame','FF6817',0,.46,.55)
bone='root'
def vertex(p):
    verts.append(tuple(V(p)*.01))
    weights.append(bone(p) if callable(bone) else {bone:1})
    return len(verts)-1
def face(ids,m):
    faces.append(ids);mids.append(m)
def grid(rows,m,wrap=True,cap=False,flip=False):
    ids=[[vertex(p) for p in r] for r in rows]
    for i,(a,b) in enumerate(zip(ids,ids[1:])):
        for j in range(len(a)-int(not wrap)):
            k=(j+1)%len(a); f=[a[j],a[k],b[k],b[j]]
            face(f[::-1] if flip else f,m(i,j) if callable(m) else m)
    if cap:
        face(ids[0][::-1],m);face(ids[-1],m)
def smooth(seq,n=3):
    r=[]
    for i in range(len(seq)-1):
        a,b,c,d=[seq[max(0,min(len(seq)-1,j))] for j in range(i-1,i+3)]
        for j in range(n):
            t=j/n
            r.append([y+.5*t*(z-x+t*(2*x-5*y+4*z-w+t*(3*(y-z)+w-x))) for x,y,z,w in zip(a,b,c,d)])
    return r+[seq[-1]]
def angles(n): return [tau*i/n for i in range(n)]
def loft(seq,m,n=36,steps=3,warp=None):
    rows=[]
    for z,x,y,w,d in smooth(seq,steps):
        rows.append([(x+w*sin(a),y-d*cos(a),z+(warp(a,z) if warp else 0)) for a in angles(n)])
    grid(rows,m,cap=True)
def oval(p,r,m,n=16,rot=(0,0,0)):
    mat=Euler(rot).to_matrix()
    grid([[V(p)+mat@V((r[0]*sin(a)*cos(b),-r[1]*cos(a)*cos(b),r[2]*sin(b))) for a in angles(n)] for b in [-1.569+3.138*i/(n//2) for i in range(n//2+1)]],m,cap=True)
def line(points,r,m,n=8,steps=3,flat=1):
    path=smooth([(*p,w) for p,w in zip(points,r if isinstance(r,list) else [r]*len(points))],steps)
    rows=[]; normal=V((0,-1,0))
    for i,p in enumerate(path):
        t=(V(path[min(i+1,len(path)-1)][:3])-V(path[max(i-1,0)][:3])).normalized()
        u=normal-t*normal.dot(t)
        if u.length<.01: u=t.orthogonal()
        normal=u.normalized(); v=t.cross(normal)
        rows.append([V(p[:3])+max(.005,p[3])*(flat*normal*cos(a)+v*sin(a)) for a in angles(n)])
    grid(rows,m,cap=True)
def ring(x,y,z,w,d,r,m,warp=lambda a:0):
    line([(x+w*sin(a),y-d*cos(a),z+warp(a)) for a in angles(48)+[tau]],r,m,8,1)
def blade(p,q,width,m,vein=True):
    p,q=V(p),V(q);side=V((0,-1,0)).cross(q-p).normalized()
    rows=[]; ridge=[]
    for i in range(9):
        u=i/8; h=sin(pi*u)**.85*width
        c=p.lerp(q,u);c.y-=.32*h
        rows.append([c+side*h*j+V((0,abs(j)*.42*h,0)) for j in (-1,0,1)])
        ridge.append(c-V((0,.03,0)))
    grid(rows,m,False)
    if vein: line(ridge,.055,light,5,1)
def blend(a,b,f):
    f=min(1,max(0,f));return {a:1-f,b:f}
def body(p):
    return blend('root','chest',(p[2]-107)/20)
bones={'root':(None,(0,0,93),(0,0,112)),'chest':('root',(0,0,112),(0,0,145)),
       'head':('chest',(0,0,150),(0,0,174))}
# The jaw, cheeks and bridge are continuous surfaces.
bone='head'
profile=[(151,1,2,-6),(152,3.6,4.8,-4),(154,6,7.3,-2),(157,8.2,9,-.5),(160,9.65,10,0),(163,9.95,10.1,.35),(166,10,10.8,.5),(170,9.6,10,.75),(174,7.3,8,1),(176.6,2,3,1),(177,.1,.1,1)]
def bell(x,w): return exp(-(x/w)**2)
def relief(x,z):
    return (1.48*bell(x,1.11)*bell(z-161,3.2)+1.85*bell(x,1.39)*bell(z-159.3,.87)
        +.62*bell(abs(x)-1.17,.62)*bell(z-159,.61)+.61*bell(x,3)*bell(z-156.4,1.28)
        +.58*bell(abs(x)-5.6,2.2)*bell(z-160.5,1.6)-.49*bell(abs(x)-4.2,2.1)*bell(z-163,1.57))
prof=smooth(profile,10)
def front(x,z):
    for a,b in zip(prof,prof[1:]):
        if a[0]<=z<=b[0]:
            w,d,y=[v+(u-v)*(z-a[0])/(b[0]-a[0]) for v,u in zip(a[1:],b[1:])]
            return y-d*sqrt(max(0,1-(x/w)**2))-relief(x,z)
    return -9
grid([[(w*sin(a),y-d*cos(a)-(relief(w*sin(a),z) if cos(a)>0 else 0),z) for a in angles(144)] for z,w,d,y in prof],skin,cap=True)
for s in [-1,1]:
    # Tapered ear shell with a recessed inner ridge.
    ear=[(8,-.8,163),(11,-.7,164),(15.5,.2,165.5),(21,1.3,168.6),(18,.8,164.4),(15,.1,160.9),(11.8,-.6,158),(10,-1.1,157.8),(8,-1,159)]
    center=V((11.7,-.1,161.5))
    rows=[]
    for scale,depth in [(.01,.6),(.78,.45),(1,0),(.93,-.92),(.78,-1.23),(.68,-.55),(.01,-.05)]:
        rows.append([V((s*v.x,v.y+depth,v.z)) for v in [center.lerp(V(p),scale) for p in ear]])
    grid(rows,lambda i,j:skin if i<4 else rose,flip=s==1)
    line([(s*10,-1.4,159),(s*12,-1.35,162),(s*16,-.54,164)],[.4,.36,.03],skin)
    oval((s*14.3,-1.6,160.9),(.53,.4,.56),gold)
    line([(s*14.3,-1.6,160.9),(s*14.4,-1.8,155.6)],.1,gold)
    blade((s*14.4,-1.8,157.8),(s*14.4,-2,153.2),.9,gold)
    oval((s*14.4,-2.25,156.2),(.37,.22,.6),gem)
    # Eye patches follow the curvature of the face.
    ex=4.22*s;ez=162.85
    blink='blink'+str(s);bones[blink]=('head',(ex,-9,ez),(ex,-9,ez+2))
    bone=blink
    def eye(u,v,pad=0):
        x=s*(4.22+2.84*u);z=ez+v+.38*u
        return (x,front(x,z)-.08-.89*max(0,1-u*u-(v/1.78)**2)-pad,z)
    us=[-1+i/16 for i in range(33)]
    grid([[eye(u,(1-u*u)**.86*(k*.25-1.14)) for u in us] for k in range(11)],white,False,flip=s<0)
    pupil='gaze'+str(s);bones[pupil]=(blink,(ex,-9,ez),(ex,-9,ez+1))
    bone=pupil
    for rad,col,pad in [(1.19,ink,.055),(1.04,iris,.08),(.62,ink,.11)]:
        grid([[eye((r*rad*cos(a)-.16)/2.84,r*rad*sin(a)+.07,pad) for a in angles(32)] for r in [1,.82,.63,.4,.2,.001]],col,flip=s<0)
    for dx,dz,r in [(-.32,.54,.235),(.4,-.37,.095)]:
        oval(eye((dx*s-.16)/2.84,dz,.21),(r,r*.57,r),glint,10)
    bone=blink
    line([eye(u,1.36*(1-u*u)**.86,.16) for u in us]+[eye(1.36,.68,.13)],[.04+.21*(u+1)**.7 for u in us]+[.01],ink,8,1)
    line([eye(u,-1.14*(1-u*u)**.86,.08) for u in us],[.03+.077*(1+u) for u in us],wine,6,1)
    bone='head'
    def onface(x,z,h=.13):return (s*x,front(x,z)-h,z)
    line([onface(x,z,.23) for x,z in [(1.74,165.35),(3.1,165.91),(5.43,166.36),(6.8,166.21),(8,165.61)]],[.09,.46,.39,.28,.02],hair,10,5)
    line([onface(x,z) for x,z in [(.53,158.79),(1.09,158.89),(1.53,158.8)]],[.025,.124,.015],wine)
    for i in range(16):
        x=random.uniform(2,7.7);z=random.uniform(159.45,160.99)
        r=random.uniform(.043,.113)
        oval(onface(x,z,.04),(r,.065,r),rose,8)
for sign,col in [(1,lip),(-1,pink)]:
    rows=[]
    for j in range(7):
        t=j/6; row=[]
        for i in range(41):
            u=i/20-1;x=u*2.62
            z=156.14+.41*u*u+sign*t*(1-u*u)*(.65+.29*bell(abs(u)-.32,.22) if sign>0 else .79)
            row.append((x,front(x,z)-.045-(1-u*u)*(.36+.28*sin(t*pi)-.28*t),z))
        rows.append(row)
    grid(rows,col,False,flip=sign<0)
line([(u*2.62,front(u*2.62,156.14+.41*u*u)-.11-.37*(1-u*u),156.14+.41*u*u) for u in us],.063,wine,6,1)
# Sculpted swept-back hair and loose curling locks.
oval((0,3,167),(11.2,10.75,11.5),hair,36)
oval((0,9,175),(8,7.7,8.6),hair,28)
for s in [-1,1]:
    for j in range(5):
        t=j/4
        pts=[(-1.1*s+2*t,-9.5+5*t,168.7+8*t+.8*s*t),(s*4,-10.4+5*t,170.8+7*t+1.2*s*t),
            (s*(8.4+1*t),-7.6+3*t,169.4+6*t),(s*(10.5-2*t),-2,166.7+7*t),
            (s*(9-3*t),6,165+9*t),(s*3,12,169+8*t)]
        line(pts,[1.1,1.8,1.8,1.6,2.1,1],copper if j%3 else hair,14,5)
        line([(x+s*.55,y-1.45,z+.69) for x,y,z in pts],[.02,.095,.12,.11,.07,.01],shine,6,5)
    for j in range(4):
        line([(s*(6-j),6,174),(s*(7-j),10,176+j*.65),(s*4,14,177+j),(0,15,173+j)],[1,1.6,1.74,.4],copper,12)
    for j in range(3):
        x=8.8+j*.7
        path=[(s*8,-7,169),(s*x,-6,164),(s*(x+.8),-6,158),(s*(x+1),-6,154),(s*(x-1.8),-7,149-j+s*1.2),(s*(x-1),-8,145-j*1.7+s*1.5),(s*(x+.7),-8,144-j*1.5+s*1.9)]
        line(path,[1.3,1.13,1.2,1.28,.92,.53,.01],hair if j!=1 else copper,12,5)
    for j in range(4):
        x=6.7+j*1.03
        blade((s*x,-9.8+j*1.36,171-j*.9),(s*(x+2),-9.2+j*1.5,175-j*1.1),.97,gold if j%2 else amber)
        oval((s*x,-10+j*1.36,171-j*.9),(.4,.36,.43),light)
line([(-7,-10,171),(-4,-11.2,170),(0,-11.34,168.2),(4,-11.2,170),(7,-10,171)],.14,gold)
oval((0,-11.46,168.3),(.73,.45,1.07),gold)
oval((0,-11.87,168.3),(.47,.3,.81),gem)
# Neck, blouse, fitted overgown, and layered circular skirt.
bone=lambda p:blend('chest','head',(p[2]-147)/6)
loft([(138,0,0,10,8),(144,0,0,6,6),(150,0,0,4.55,5.1),(158,0,1,5,5.5)],skin)
bone=body
loft([(99,0,0,16,12),(114,0,0,11,8),(128,0,-1,15,11),(133,0,-1,16.6,11.9),(139,0,0,18.4,9.4),(142,0,0,17,8.3),(145,0,0,8,6.4),(149,0,0,5.6,5.9)],linen)
ring(0,0,149,5.67,6,.28,gold)
loft([(98,0,0,17.4,13),(106,0,0,15.5,11.6),(114,0,0,12.5,9.6),(121,0,0,13.9,10.6),(127,0,-1,16.3,11.8),(132,0,-1,17.4,12.65),(135,0,-1,17.35,12.3)],green,48,4,lambda a,z:max(0,(z-129)/6)*(-3*bell(sin(a),.25)))
ring(0,-1,135,17.4,12.35,.33,gold,lambda a:-3*bell(sin(a),.25))
for s in [-1,1]:
    for a in [.45,.81,1.21,1.9,2.5]:
        line([(s*w*sin(a),y-d*cos(a),z) for z,w,d,y in [(103,16.8,12.7,0),(113,12.8,9.95,0),(121,14.1,10.8,0),(128,16.7,12.1,-1),(134.7,17.52,12.56,-1)]],.14,sage)
    line([(s*9,-6,144),(s*6,-9.4,140),(0,-14,134)],.23,gold)
    for j in range(4):
        z=116+j*3.55;y=-10.4-j*1.04
        blade((0,y,z),(s*(3+j*.75),y-.86,z+3),1.15,gold if j%2 else amber)
line([(0,-10.2,113),(0,-11.36,121),(0,-13.91,129),(0,-14.05,135)],.23,gold)
oval((0,-14,134),(1.78,.82,2.43),gold)
oval((0,-14.6,134),(1.21,.55,1.82),gem)
bone='root'
# Asymmetric overskirts reveal a pleated amber lining.
for j,(z0,w,d,col) in enumerate([(45,35,28,wine),(55,36,29,rust),(63,37,30,jade),(81,39,32.5,green)]):
    def skirt(a,t):
        f=t**.92
        pleat=(1.1+.38*cos(a*3))*cos(14*a+.42*t)*t
        lift=[-10,6,14,8][j]*cos(a+[0,.36,-.62,.8][j]) if j else 6*cos(a)
        z=108+(z0-108+lift)*t
        return V(((15.2+j*.63+(w-16)*f+pleat)*sin(a),-(11.1+j*.63+(d-12)*f+pleat)*cos(a),z))
    grid([[skirt(a,i/16) for a in angles(112)] for i in range(17)],col,flip=True)
    for t,r in [(1,.39),(.948,.14)]:
        line([skirt(a,t) for a in angles(140)+[tau]],r,light if j==1 else gold,6,1)
    if j>=2:
        for a in angles(28):
            p=skirt(a,.92);q=skirt(a,.74)
            p+=V((sin(a),-cos(a),0))*.35;q+=V((sin(a),-cos(a),0))*.35
            line([p,p.lerp(q,.4),q],[.02,.81,.02],gold if j==3 else sage,6)
loft([(105,0,0,18.1,14.1),(108,0,0,17.9,13.85),(112,0,0,14.48,11.4)],leather)
for z,w,d in [(105,18.13,14.18),(112,14.5,11.45)]:ring(0,0,z,w,d,.26,gold)
oval((0,-14,108),(3,1,3.28),gold)
oval((0,-14.9,108),(2,.7,2.4),green)
blade((-1,-15.65,106.5),(1,-15.65,109.7),.78,light)
for s in [-1,1]:
    # Fitted boots with rolled cuffs and pointed vamps.
    def legs(p):
        if p[2]>30:return blend('shin'+str(s),'thigh'+str(s),(p[2]-43)/10)
        return blend('foot'+str(s),'shin'+str(s),(p[2]-6)/7)
    bone=legs
    x=s*10.3
    loft([(5,x,0,5,6.3),(13,x,0,4.3,5.1),(29,x,0,6,6.82),(39,x,0,6,6),(48,x,0,5.42,6),(65,s*9,0,7.1,8),(88,s*8,0,8,8)],wine)
    loft([(36,x,0,6.5,6.73),(42,x,0,7,7.46),(45,x,0,7.2,7.7)],leather)
    for z,w,d in [(36,6.5,6.8),(44,7.2,7.7),(12,4.75,5.5),(15,4.7,5.52)]:ring(x,0,z,w,d,.29,gold)
    loft([(0,x,-5,5.5,12),(1.7,x,-5,5.55,12.3),(3,x,-5,5.44,12),(6,x,-5,5.45,11.56),(9,x,-2,5,8),(13,x,0,4.21,5.3)],leather)
    ring(x,-5,2,5.46,12.3,.24,gold)
    blade((x,-6,15),(x,-7.32,33),1.34,gold)
    for i in range(4):
        z=18+i*3.2
        for side in [-1,1]:blade((x,-6.5,z),(x+side*3,-6.4,z+4),.7,amber,False)
    # Relaxed left hand and upturned right palm.
    shoulder=V((s*17,0,139));elbow=V((s*(24 if s>0 else 27),-2 if s>0 else -8,111))
    wrist=V((44,-15,122) if s>0 else (-39,-25,87))
    fwd=V((.95,-.31,.08) if s>0 else (.09,-.14,-1)).normalized()
    across=V((.31,.95,0) if s>0 else (0,-1,.14)).normalized()
    up=across.cross(fwd).normalized()*(-1 if s>0 else 1)
    palm=wrist+fwd*6
    arm,fore,hand=[k+str(s) for k in ('arm','forearm','hand')]
    bones[arm]=('chest',shoulder,elbow);bones[fore]=(arm,elbow,wrist);bones[hand]=(fore,wrist,palm)
    bone=arm
    line([shoulder+V((-s*3,0,0)),shoulder,shoulder.lerp(elbow,.4),shoulder.lerp(elbow,.75),elbow],[5.6,8.35,8.6,7.5,5],linen,24,4)
    cap_axis=(elbow-shoulder).normalized()
    line([shoulder+cap_axis*t for t in (-8.2,-7,-4,0,5,9.5)],[.4,4.35,7.5,9.07,9.43,9.6],jade,36,4)
    for t in [.27,.324]:
        line([shoulder.lerp(elbow,t),shoulder.lerp(elbow,t+.017)],9.72,gold,32,1)
    bone=fore
    def along(t):return elbow.lerp(wrist,t)
    line([along(-.14),elbow,along(.14),along(.31),wrist],[3.8,6.6,6.9,4.9,2.55],linen,24)
    line([along(.26),along(.41),along(.81),wrist],[6.03,5.12,3.38,3.18],leather,24)
    for t,r in [(.26,6.13),(.33,5.87),(.91,3.42),(.99,3.28)]:
        line([along(t),along(t+.032)],r,gold,24,1)
    bone=hand
    grid([[wrist+fwd*t+across*w*cos(a)+up*h*sin(a) for a in angles(20)] for t,w,h in [(0,2.7,2.12),(4,3.65,1.94),(7,3.82,1.73),(9,3.29,1.34)]],skin,cap=True,flip=s<0)
    for i in range(4):
        start=wrist+fwd*7.45+across*((i-1.5)*1.77)
        length=[6.8,7.8,7.44,6.14][i]
        line([start+fwd*(t*length)+across*((i-1.5)*t*.46)+up*(t*t*(2.22-i*.33) if s>0 else t*t*1.55) for t in (0,.36,.74,.95,1)],[1.03,.89,.76,.59,.23],skin,10,2)
    line([palm-fwd*3-across*1.35,palm-across*3.46,palm+fwd*2-across*4.9+up,palm+fwd*4-across*5.28+up*2],[1.79,1.55,1.19,.62],skin,12)
# Additional leg chains for posing the boots beneath the skirt.
for s in (-1,1):
    thigh,shin,foot=[part+str(s) for part in ('thigh','shin','foot')]
    bones[thigh]=('root',(8*s,0,90),(10*s,-1,47))
    bones[shin]=(thigh,(10*s,-1,47),(10*s,0,9))
    bones[foot]=(shin,(10*s,0,9),(10*s,-15,4))
# Suspended maple leaf
bone='maple'; pivot=V((51,-17,139));bones[bone]=('hand1',pivot,pivot+V((0,0,5)))
outline=[(0,8),(1.44,4.6),(3,5.72),(2.25,1.66),(4.8,3.55),(5,2),(7.37,2.56),(6.15,-.2),(7.42,-.61),(3.85,-3.25),(4.64,-4.55),(0,-3.76)]
rim=[pivot+V((x,.6*sin(i*2),z)) for i,(x,z) in enumerate(outline+[(-x,z) for x,z in outline[-2:0:-1]])]
center=pivot+V((0,-1,-2.5))
for i,p in enumerate(rim):
    face([vertex(center),vertex(rim[(i+1)%len(rim)]),vertex(p)],leafmat if i%3 else amber)
    if i%2==0:line([center-V((0,.1,0)),p],[.145,.025],light,5)
line([center,center+V((0,0,-3)),center+V((-1,0,-5))],[.24,.14,.055],gold)
# Assemble a single smooth skinned mesh and a reusable skeleton.
mesh=bpy.data.meshes.new('Rowan')
mesh.from_pydata(verts,[],faces);mesh.update()
ob=bpy.data.objects.new('Rowan • Keeper of the paths',mesh);sc.collection.objects.link(ob)
for m in mats:mesh.materials.append(m)
mesh.polygons.foreach_set('material_index',mids)
mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
rig=bpy.data.armatures.new('Elvarin')
actor=bpy.data.objects.new('Rowan',rig);sc.collection.objects.link(actor)
bpy.context.view_layer.objects.active=actor;actor.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,h,t) in bones.items():
    b=rig.edit_bones.new(name)
    b.head=V(h)*.01;b.tail=V(t)*.01
    if parent:b.parent=rig.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
groups={name:ob.vertex_groups.new(name=name) for name in bones}
for i,w in enumerate(weights):
    for name,f in w.items():
        if f>0:groups[name].add([i],f,'REPLACE')
ob.parent=actor;ob.modifiers.new('Deform','ARMATURE').object=actor
sc.render.fps=30;sc.frame_start=0;sc.frame_end=180
def pose(name,rot=(0,0,0),offset=(0,0,0),scale=(1,1,1)):
    p=actor.pose.bones[name];q=p.bone.matrix_local.to_quaternion()
    p.rotation_quaternion=q.inverted()@Euler(tuple(radians(x) for x in rot)).to_quaternion()@q
    p.location=q.inverted()@(V(offset)*.01);p.scale=scale
    for k in ('rotation_quaternion','location','scale'):p.keyframe_insert(k,frame=frame)
for frame in range(181):
    t=frame*tau/180
    breath=sin(2*t);look=.5-.5*cos(t)
    pose('chest',(1.45*breath,.8*sin(t),3*look),(0,0,.42*breath))
    pose('head',(2+9*look+.8*breath,3*sin(t)-4*look,4+24*look))
    pose('arm1',(1.6*sin(t),-4*look,-2*sin(t)))
    pose('forearm1',(1.3*breath,-6*look,2*sin(t)))
    pose('hand1',(2*sin(t),4*look+3*breath,-2*sin(t)))
    pose('arm-1',(-2*breath,-1.7*sin(t),0))
    pose('forearm-1',(-2+1.4*sin(t),0,0))
    pose('hand-1',(2*sin(t),3*breath,0))
    pose('maple',(10*sin(t),19*sin(2*t),22*cos(t)),(2.2*sin(t),cos(t),2.1*breath))
    for s in [-1,1]:
        closed=max(bell(frame-k,1.65) for k in (31,132))
        pose('blink'+str(s),scale=(1,1-.963*closed,1))
        pose('gaze'+str(s),offset=(.31*look,s*.12*look,-.085*look))
actor.animation_data.action.name='Autumn vigil'
sc.frame_set(0)
print('Rowan',len(verts),'vertices',len(faces),'faces',flush=True)
bpy.ops.export_scene.gltf(filepath=str(out/'rowan.glb'),export_format='GLB',export_animations=True,export_frame_range=True,export_animation_mode='ACTIVE_ACTIONS',export_force_sampling=True,export_yup=True)
import base64
page=(root/'tools/rowan-preview.html').read_text(encoding='utf-8-sig')
(art/'Rowan.html').write_text(page.replace('ROWAN_MODEL',base64.b64encode((out/'rowan.glb').read_bytes()).decode()),encoding='utf-8')
# Studio lighting for the source file and preview renders only.
sc.world=bpy.data.worlds.new('Dusk');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.105,.14,.16,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.68
def aim(obj,target):obj.rotation_euler=(V(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def softbox(p,power,size,color):
    bpy.ops.object.light_add(type='AREA',location=p)
    l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.data.color=color;aim(l,(0,0,1.18))
softbox((-2,-3,3.5),245,2.6,(1,.81,.64))
softbox((2.5,-2,2.1),135,2.1,(.71,.87,1))
softbox((.5,1.4,2.5),310,1.55,(1,.53,.21))
bpy.ops.object.camera_add()
cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
def camera(close=False):
    cam.location=(.61,-4,1.61 if close else 1.24)
    aim(cam,(0,0,1.59) if close else (.084,0,.93))
    cam.data.ortho_scale=.57 if close else 1.99
    sc.render.resolution_x,sc.render.resolution_y=(800,800) if close else (830,1220)
camera()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(art/'Rowan.blend'))
for close in (True,False):
    sc.frame_set(0 if close else 90)
    camera(close);sc.render.filepath=str(art/('Rowan-face.png' if close else 'Rowan.png'))
    bpy.ops.render.render(write_still=True)
