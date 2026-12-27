import bpy,math,sys,random
from mathutils import Vector
shot=sys.argv[1];f0,f1=int(sys.argv[2]),int(sys.argv[3]);SM=int(sys.argv[4]);PC=int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;random.seed(4)
s.render.engine='CYCLES';c=s.cycles;c.samples=SM;c.use_adaptive_sampling=True;c.adaptive_threshold=.05;c.use_denoising=True;c.max_bounces=5;c.glossy_bounces=3;c.diffuse_bounces=2;c.caustics_reflective=False
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=PC;s.render.use_persistent_data=True;s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.95
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.024,.04,1)
def mat(col,rough=.5,metal=0,bump=0,scale=30,emit=0,coat=0,rv=0):
  m=bpy.data.materials.new('m');m.use_nodes=True;t=m.node_tree;I=t.nodes['Principled BSDF'].inputs;I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Coat Weight'].default_value=coat
  if emit:I['Emission Color'].default_value=(*col,1);I['Emission Strength'].default_value=emit
  if bump or rv:
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=8
    co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],n.inputs['Vector'])
    if bump:k=t.nodes.new('ShaderNodeBump');k.inputs['Strength'].default_value=bump;k.inputs['Distance'].default_value=.01;t.links.new(n.outputs[0],k.inputs['Height']);t.links.new(k.outputs[0],I['Normal'])
    if rv:r=t.nodes.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=rough-rv;r.inputs['To Max'].default_value=rough+rv;t.links.new(n.outputs[0],r.inputs['Value']);t.links.new(r.outputs[0],I['Roughness'])
  return m
rub=mat((.022,.022,.026),.5,0,.12,260,rv=.12);chrome=mat((.75,.76,.8),.16,1,.05,60,rv=.08);steel=mat((.05,.052,.06),.35,.9,.1,40,rv=.1);wall=mat((.035,.037,.045),.8,0,.4,6);floor=mat((.018,.018,.021),.38,0,.35,140,rv=.18);whi=mat((.8,.8,.82),.5)
def link(o):bpy.context.collection.objects.link(o)
def fin(o,m,bev=0):
  o.data.materials.append(m)
  if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_auto_smooth(angle=.6);o.select_set(False);return o
def box(sz,loc,m,rot=(0,0,0),bev=.01):bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.scale=sz;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return fin(o,m,bev)
def cyl(r,d,loc,m,rot=(0,0,0),bev=0,v=64):bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v);return fin(bpy.context.object,m,bev)
Y=(math.pi/2,0,0);X=(0,math.pi/2,0)
def bell(k): # hex dumbbell along Y; joined once, then instanced
  L=[cyl(.017*1.05,.17,(0,0,0),chrome,Y)]
  bpy.ops.mesh.primitive_uv_sphere_add(radius=.021,location=(0,0,0),segments=32,ring_count=16);o=bpy.context.object;o.scale=(1,2.6,1);L.append(fin(o,chrome))
  for sg in(-1,1):
    h=cyl(.075*k,.105*k,(0,sg*(.075+.052*k),0),rub,(math.pi/2,math.pi/6,0),.012,6);L.append(h)
    L.append(cyl(.042*k,.004,(0,sg*(.075+.105*k+.001),0),chrome,Y,.001));L.append(cyl(.024,.02,(0,sg*.072,0),chrome,Y,.003))
  for q in L:q.select_set(True)
  bpy.context.view_layer.objects.active=L[0]
  for q in L:
    for md in list(q.modifiers):
      bpy.context.view_layer.objects.active=q;bpy.ops.object.modifier_apply(modifier=md.name)
  bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();o=bpy.context.object;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);bpy.ops.object.select_all(action='DESELECT');return o
D=[bell(k) for k in(.8,.95,1.1,1.25)]
for d in D:d.location=(0,50,0)
def put(i,loc,rot):o=bpy.data.objects.new('i',D[i].data);link(o);o.location=loc;o.rotation_euler=rot
box((30,30,.1),(0,0,-.05),floor,bev=0);box((30,.1,6),(0,2.2,3),wall,bev=0)
# rack: three tilted shelves
for r,(z,y) in enumerate(((.32,.62),(.72,.86),(1.12,1.1))):
  for dy in(-.12,.12):box((6,.05,.05),(0,y+dy,z-.02+dy*.3),steel,(.3,0,0),.008)
  for i in range(22):
    x=-2.75+i*.262;put(min(3,max(0,(r+1)%3+(i%7==0))),(x,y,z+.085+.012*((r+1)%3)),(.3,0,random.uniform(-.03,.03)))
for x in(-3,0,3):
  box((.07,.07,1.6),(x,1.3,.7),steel,(-.35,0,0),.01);box((.07,1.1,.06),(x,.9,.03),steel,bev=.01)
# light tubes on the wall and ceiling
blue=mat((.09,.16,1),emit=26);cool=mat((.8,.88,1),emit=16)
box((7,.03,.03),(0,2.12,1.95),blue,bev=0);box((.03,.03,2.6),(-1.9,2.12,2.7),cool,bev=0);box((.03,.03,2.6),(1.75,2.12,2.7),cool,bev=0)
def area(loc,e,size,to,col=(1,1,1),sy=None):
  l=bpy.data.lights.new('a','AREA');l.energy=e;l.color=col
  if sy:l.shape='RECTANGLE';l.size=size;l.size_y=sy
  else:l.size=size
  o=bpy.data.objects.new('a',l);link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-1.8,-.6,2.8),75,.5,(0,.7,.6),(.9,.94,1),2.4);area((2.6,.1,1.6),26,.4,(0,.7,.6),(.25,.36,1),1.8);area((0,-2.5,1.3),16,1.6,(0,.6,.5))
# hero dumbbell and plates on the floor
put(3,(.10,-.32,.094*1.0),(0,math.pi/6*0,.95));put(3,(-.36,-.05,.094),(0,0,-.35))
for i,(x,y,rz) in enumerate(((.95,.12,.4),)):
  for q in range(3):cyl(.225-.0*q,.05,(x+.02*q,y+.01*q,.03+q*.056),rub,bev=.012,v=96);cyl(.05,.053,(x+.02*q,y+.01*q,.03+q*.056),chrome,bev=.003)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);link(co);s.camera=co;cam.dof.use_dof=True
def look(p,t,lens,fst,foc):co.location=p;co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.lens=lens;cam.dof.aperture_fstop=fst;cam.dof.focus_distance=(Vector(foc)-Vector(p)).length
import time
for f in range(f0,f1,int(sys.argv[6]) if len(sys.argv)>6 else 1):
  T0=time.time()
  u=f/90
  if shot=='a': # low push-in on the floor dumbbell, rack behind
    look((.62-.34*u,-1.75+.38*u,.30+.05*u),(.02,.05,.36),42,1.6,(.10,-.32,.1))
  elif shot=='b': # glide along the rack
    look((-1.15+.75*u,-.28,1.02),(-.25+.75*u,.95,.86),50,1.4,(-.42+.75*u,.72,.86))
  else: # wide still for the website hero
    look((1.5,-2.6,1.15),(-.05,.8,.75),30,5.6,(0,.6,.7))
  s.render.filepath=f'{__import__("os").getcwd()}/{shot}{f:03d}.png';bpy.ops.render.render(write_still=True);print('T',f,round(time.time()-T0,1),flush=True)
