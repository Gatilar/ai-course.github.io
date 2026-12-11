import trimesh, numpy as np, manifold3d as mf
from shapely.geometry import box, Point, LineString
from shapely import affinity
src='/root/.claude/uploads/00f06d27-73ca-5337-9463-667d2c961b07/54a098ff-ofg_stealth_petg_a1mini.stl'
def M(t): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
def T(mm): o=mm.to_mesh(); return trimesh.Trimesh(o.vert_properties[:,:3],o.tri_verts)
def rr(w,h,r,z0,z1):
    p=box(-w/2+r,-h/2+r,w/2-r,h/2-r).buffer(r,quad_segs=32)
    return trimesh.creation.extrude_polygon(p,z1-z0).apply_translation([0,0,z0])
case=M(trimesh.load(src))
# ---------- бортик над экраном ----------
FLOOR,PH_T=2.6,7.65; z0=FLOOR+PH_T+0.2; TOP=12.0; OW,OH=69.7,146.1
_sec=trimesh.load(src).section([0,0,1],[0,0,10.2]).to_2D(to_2D=np.eye(4))[0]
_outer=max(_sec.polygons_full,key=lambda p:p.area)
from shapely.geometry import Polygon
_op=Polygon(_outer.exterior).buffer(-0.6,join_style=1)
rim=M(trimesh.creation.extrude_polygon(_op,TOP-z0).apply_translation([0,0,z0]))
void=M(trimesh.convex.convex_hull(np.vstack([rr(72.1,147.3,10.3,z0-0.3,z0).vertices,
      rr(OW,OH,9.0,z0+1.2,z0+1.25).vertices])))+M(rr(OW,OH,9.0,z0+1.2,TOP+0.5))
case=case+(rim-void)
# ---------- кнопки ----------
ZC=6.43; YT=73.35                      # ось окна по высоте; верх телефона
y=lambda d: YT-d                       # d = мм от верхнего торца телефона
def stad(y0,y1,zc=ZC,r=2.5): return LineString([(y0+r,zc),(y1-r,zc)]).buffer(r,quad_segs=24)
def prism_yz(poly,x0,x1):
    # профиль в плоскости (y,z) -> тело вдоль x
    t=trimesh.creation.extrude_polygon(poly,x1-x0)      # профиль в XY, выдавлен по Z
    R=np.array([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]]) # (x,y,z)->(y,z,x)
    t.apply_transform(R); t.apply_translation([x0,0,0]); return M(t)
SLOT=0.6; TAB_T=0.8; XO=37.65   # наружная плоскость боковой стенки
def side(sign, win, tabs):
    out=None
    for (ya,yb,anchor,ribs) in tabs:
        p=stad(*win).buffer(-SLOT).intersection(box(ya,0,yb,20))
        a0,a1=anchor; p=p.union(box(a0,ZC-1.7,a1,ZC+1.7))
        tab=prism_yz(p,XO-TAB_T,XO)
        for (yc,L) in ribs:
            tab=tab+M(trimesh.creation.box(extents=[XO-TAB_T+0.05-36.5,L,1.6]).apply_translation([(36.5+XO-TAB_T+0.05)/2,yc,ZC]))
            tab=tab+prism_yz(stad(yc-L/2,yc+L/2,ZC,0.8),XO-0.05,XO+0.55)          # выпуклая метка снаружи
        if sign<0: tab=tab.mirror([1,0,0])
        out=tab if out is None else out+tab
    return out
# кнопка питания (+x): окно y 10.35..36.35, язычок крепится снизу, ребро 12 мм по центру кнопки (~48.5 мм от верха)
pw=side(+1,(10.35,36.35),[(-99,36.35-SLOT-0.1,(8.6,12.0),[(y(48.5),12)])])
# громкость (-x): окно y 10.35..37.35, два язычка, разрез на 50 мм от верха
split=y(50.0)
vol=side(-1,(10.35,37.35),[(split+0.4,99,(34.0,39.2),[(y(44.5),5)]),
                            (-99,split-0.4,(8.6,12.0),[(y(55.0),5)])])
case=case+pw+vol
t=T(case); t.merge_vertices()
print('watertight',t.is_watertight,'extents',np.round(t.extents,2),'PETG g≈',round(t.volume/1000*1.27,1))
t.export('/home/user/ai-course.github.io/ofg_iphone13_v3_buttons.stl')
