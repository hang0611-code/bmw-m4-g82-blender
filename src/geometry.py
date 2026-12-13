"""Small mesh builder for the Haihe architectural model. Model units are metres."""
import math
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

def srgb(code):
    def linear(channel):
        value = int(channel, 16) / 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
    return tuple(linear(code[a:a + 2]) for a in (0, 2, 4))


def material(name, code, rough=0.62, metal=0.0):
    m = bpy.data.materials.new(name)
    color = (*srgb(code), 1)
    m.diffuse_color = color
    m.use_nodes = True
    shader = m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = color
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    return m


def collection(name):
    target = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(target)
    return target


class Mesh:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.indices = []
        self.materials = []

    def part(self, verts, faces, mat):
        if mat not in self.materials:
            self.materials.append(mat)
        offset = len(self.vertices)
        self.vertices.extend(verts)
        self.faces.extend(tuple(offset + i for i in face) for face in faces)
        self.indices.extend([self.materials.index(mat)] * len(faces))

    def box(self, x, y, z, w, d, h, mat, angle=0):
        co, si = math.cos(angle), math.sin(angle)
        corners = [(x + i*w*co/2 - j*d*si/2, y + i*w*si/2 + j*d*co/2, z + k*h/2)
                   for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.part(corners,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

    def beam(self, start, end, rad, mat, sides=8, tip=None):
        a,b=Vector(start),Vector(end)
        direction=(b-a).normalized()
        e=direction.cross(Vector((0,0,1)) if abs(direction.z)<.92 else Vector((0,1,0))).normalized()
        f=direction.cross(e)
        verts=[]
        for loc, r in [(a,rad),(b,rad if tip is None else tip)]:
            for i in range(sides):
                t=2*math.pi*i/sides
                verts.append(tuple(loc + r*(math.cos(t)*e+math.sin(t)*f)))
        faces=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
        faces.extend((i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides))
        self.part(verts,faces,mat)

    def prism(self, outline, z0, z1, mat):
        points=list(outline)
        n=len(points)
        area=sum(x*points[(i+1)%n][1]-y*points[(i+1)%n][0] for i,(x,y) in enumerate(points))
        if area<0:
            points.reverse()
        coords=[Vector((x,y,0)) for x,y in points]
        tris=tessellate_polygon([coords])
        verts=[(x,y,z) for z in (z0,z1) for x,y in points]
        faces=[tuple(reversed(f)) for f in tris]+[tuple(i+n for i in f) for f in tris]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.part(verts,faces,mat)

    def uv(self, x,y,z, rx,ry,rz, mat, sides=12, rings=6, angle=0, irregular=0):
        vs=[(x,y,z-rz)]
        for j in range(1,rings):
            a=-math.pi/2+math.pi*j/rings
            for i in range(sides):
                b=angle+2*math.pi*(i+.46*(j%2))/sides
                r=1+irregular*math.sin(11.1*i+5*j+angle*7)
                vs.append((x+rx*r*math.cos(a)*math.cos(b),y+ry*r*math.cos(a)*math.sin(b),z+rz*math.sin(a)*r))
        vs.append((x,y,z+rz))
        top=len(vs)-1
        fs=[(0,1+(i+1)%sides,1+i) for i in range(sides)]
        for j in range(rings-2):
            for i in range(sides):
                p=1+j*sides+i; q=1+j*sides+(i+1)%sides
                fs.extend([(p,q,q+sides),(p,q+sides,p+sides)])
        fs.extend((top-sides+i,top-sides+(i+1)%sides,top) for i in range(sides))
        self.part(vs,fs,mat)

    def ring(self,x,y,z,inner,outer,mat,segments=96,a0=0,a1=math.tau):
        vs=[]
        for i in range(segments+1):
            a=a0+(a1-a0)*i/segments
            for r in (inner,outer): vs.append((x+r*math.cos(a),y+r*math.sin(a),z))
        self.part(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(segments)],mat)

    def finish(self,name,coll,bevel=0):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices,[],self.faces)
        for mat in self.materials:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',self.indices)
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        coll.objects.link(obj)
        if bevel:
            mod=obj.modifiers.new('Hand-finished edge','BEVEL')
            mod.width=bevel
            mod.segments=3
            mod=obj.modifiers.new('Surface normals','WEIGHTED_NORMAL')
        return obj

