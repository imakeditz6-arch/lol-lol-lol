"""mesh health check: holes, inside-out faces, loose bits"""
import sys, bpy, bmesh
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); bad = 0; tot = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name == 'Backdrop': continue
    bm = bmesh.new(); bm.from_mesh(o.data); tot += len(bm.faces)
    nonman = sum(not e.is_manifold for e in bm.edges); loose = sum(not v.link_faces for v in bm.verts); pinch = sum(not v.is_manifold for v in bm.verts); vol = bm.calc_volume(signed=True)
    zero = sum(f.calc_area() < 1e-10 for f in bm.faces); bm.free()
    sheet = o.name in ('Wing_L','Wing_R')     # open sheets, thickened by a modifier
    ok = loose == 0 and zero == 0 and (sheet or (nonman == 0 and pinch == 0 and vol > 0)); bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {o.name:14s} faces {len(o.data.polygons):7d} open/nonmanifold {nonman:4d} pinched {pinch} loose {loose} zero-area {zero} volume {vol:+.4f}")
print('total faces', tot, '| problems', bad)
