"""Generate slicer-neutral 3MF plates from the bed-oriented binary STLs."""
import struct
from pathlib import Path

import lib3mf

OUT = Path('pull_down')


def plate(name, layout):
    wrapper = lib3mf.get_wrapper()
    model = wrapper.CreateModel()
    for part, x, y in layout:
        obj = model.AddMeshObject()
        obj.SetName(part)
        vertices, faces = {}, []
        for t in struct.iter_unpack('<12fH', (OUT/(part+'.stl')).read_bytes()[84:]):
            tri = lib3mf.Triangle()
            tri.Indices[:] = [vertices.setdefault(t[i:i+3], len(vertices)) for i in (3,6,9)]
            faces.append(tri)
        points = []
        for a,b,c in vertices:
            v = lib3mf.Position()
            v.Coordinates[:] = [a+x, b+y, c]
            points.append(v)
        obj.SetGeometry(points, faces)
        model.AddBuildItem(obj, wrapper.GetIdentityTransform())
    path = str(OUT/(name+'.3mf'))
    model.QueryWriter('3mf').WriteToFile(path)
    copy = wrapper.CreateModel()
    copy.QueryReader('3mf').ReadFromFile(path)
    meshes = copy.GetMeshObjects()
    bounds = []
    while meshes.MoveNext():
        obj = meshes.GetCurrentMeshObject()
        assert obj.IsValid() and obj.IsManifoldAndOriented()
        xyz = list(zip(*(tuple(v.Coordinates) for v in obj.GetVertices())))
        x0,y0,z0 = map(min,xyz)
        x1,y1,z1 = map(max,xyz)
        assert min(x0,y0)>=5 and max(x1,y1)<=175 and z0==0 and z1<=90
        for a,b,c,d in bounds:
            assert x0>=c+5 or x1<=a-5 or y0>=d+5 or y1<=b-5
        bounds.append((x0,y0,x1,y1))
        print(name,obj.GetName(),bounds[-1],z1)
    assert len(bounds)==len(layout)


if __name__ == '__main__':
    plate('dry_fit', [('face_gauge',46,90), ('collar',131,90)])
    plate('liner_tpu', [('liner',68,90), ('seat',126,90)])
    plate('rinser', [('catcher',54,90), ('rotor_standard',126,70), ('retainer',126,119)])
