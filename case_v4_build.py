# iPhone 13 case v4 — all dimensions from Apple "iPhone 13 Dimensional Drawings" (2021-09-28)
import trimesh, numpy as np, manifold3d as mf
from shapely.geometry import box, LineString, Polygon
src='/root/.claude/uploads/00f06d27-73ca-5337-9463-667d2c961b07/54a098ff-ofg_stealth_petg_a1mini.stl'
def M(t): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def T(mm): o=mm.to_mesh(); return trimesh.Trimesh(o.vert_properties[:,:3],o.tri_verts)
def ext(poly,z0,z1): return trimesh.creation.extrude_polygon(poly,z1-z0).apply_translation([0,0,z0])
def rrp(x0,y0,x1,y1,r): return box(x0+r,y0+r,x1-r,y1-r).buffer(r,quad_segs=32)
orig=trimesh.load(src); case=M(orig)
# ---- Apple data ----
PW,PL,PT=71.52,146.70,7.65
HX,HY=PW/2,PL/2                 # 35.76, 73.35 — phone edges in model coords
FLOOR=2.6                        # back of phone sits here
ZC=FLOOR+3.82                    # button centre line (Apple: 3.82 from back)
dT=lambda d: HY-d                # distance from phone top -> model y
dS=lambda d: HX-d                # distance from phone side (camera side, +x) -> model x
WIN_IN, WALL_OUT = 36.05, 37.65  # cavity wall inner / outer plane on long sides
# ---- 1. camera: plateau 1.15..35.12 from top & side (Apple Detail D) + 0.5 clearance ----
cam=rrp(dS(35.12+0.5),dT(35.12+0.5),dS(1.15-0.5),dT(1.15-0.5),9.0)
case=case-M(ext(cam,-1,FLOOR+0.5))
# ---- 2. lip over the rounded glass edge (Apple Detail B profile) ----
z0=9.7; TOP=12.0; OW,OH=69.7,146.1
sec=orig.section([0,0,1],[0,0,10.2]).to_2D(to_2D=np.eye(4))[0]
outer=Polygon(max(sec.polygons_full,key=lambda p:p.area).exterior).buffer(-0.6,join_style=1)
rim=M(ext(outer,z0,TOP))
cav=trimesh.creation.extrude_polygon(rrp(-36.05,-73.65,36.05,73.65,10.3),0.3).apply_translation([0,0,z0-0.3])
opn=trimesh.creation.extrude_polygon(rrp(-OW/2,-OH/2,OW/2,OH/2,9.0),0.05).apply_translation([0,0,z0+1.2])
void=M(trimesh.convex.convex_hull(np.vstack([cav.vertices,opn.vertices])))+M(ext(rrp(-OW/2,-OH/2,OW/2,OH/2,9.0),z0+1.2,TOP+1))
case=case+(rim-void)
# ---- 3. side openings: close old ones, cut exact ones ----
def stad(ya,yb,zc=ZC,r=2.5): return LineString([(ya+r,zc),(yb-r,zc)]).buffer(r,quad_segs=24)
R=np.array([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
def pyz(poly,x0,x1):
    t=trimesh.creation.extrude_polygon(poly,x1-x0); t.apply_transform(R); t.apply_translation([x0,0,0]); return M(t)
def mir(m): return m.mirror([1,0,0])
fill=pyz(box(dT(70),ZC-3.3,dT(15),ZC+2.8),WIN_IN+0.01,WALL_OUT)        # wall back in, both sides
case=case+fill+mir(fill)
# Apple: vol+ 45.53±5.82, vol- 59.53±5.82, side 52.53±9.07, ring/silent 32.22±2.90 (from top), button height 3.11, protrusion 0.45/0.60
VOLW=(dT(66.4),dT(38.7)); PWRW=(dT(62.6),dT(42.5)); MUTE=(dT(36.4),dT(28.0))
cutp=pyz(stad(*PWRW),WIN_IN-0.5,WALL_OUT+1)
cutv=mir(pyz(stad(*VOLW),WIN_IN-0.5,WALL_OUT+1)); cutm=mir(pyz(stad(*MUTE),WIN_IN-0.5,WALL_OUT+1))
case=case-cutp-cutv-cutm
# ---- 4. flexible button tabs with inner pushers ----
SLOT,TAB=0.6,0.8; RIB_IN=HX+0.45+0.2     # pusher face 0.2 mm off the button
def tab(win,keep,anchor,yc,L):
    p=stad(*win).buffer(-SLOT).intersection(box(keep[0],0,keep[1],20)).union(box(anchor[0],ZC-1.7,anchor[1],ZC+1.7))
    t=pyz(p,WALL_OUT-TAB,WALL_OUT)
    t=t+M(trimesh.creation.box(extents=[WALL_OUT-TAB+0.05-RIB_IN,L,2.0]).apply_translation([(RIB_IN+WALL_OUT-TAB+0.05)/2,yc,ZC]))
    t=t+pyz(stad(yc-L/2,yc+L/2,ZC,0.8),WALL_OUT-0.05,WALL_OUT+0.55)    # tactile mark
    return t
pw=tab(PWRW,(-99,PWRW[1]-SLOT-0.1),(PWRW[0]-1.6,PWRW[0]+2.0),dT(52.53),12)
split=dT(52.53)
vu=tab(VOLW,(split+0.4,99),(VOLW[1]-2.0,VOLW[1]+1.6),dT(45.53),7)
vd=tab(VOLW,(-99,split-0.4),(VOLW[0]-1.6,VOLW[0]+2.0),dT(59.53),7)
case=case+pw+mir(vu)+mir(vd)
t=T(case); t.merge_vertices()
print('watertight',t.is_watertight,'extents',np.round(t.extents,2),'PETG g≈',round(t.volume/1000*1.27,1))
t.export('/home/user/ai-course.github.io/ofg_iphone13_v4_apple_exact.stl')
