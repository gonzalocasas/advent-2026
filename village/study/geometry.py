"""COMPAS meshes shared by exports, diagrams and the ThreeJS viewer."""
from compas.datastructures import Mesh
from math import ceil, cos, hypot, pi, sin
from .model import rear_terrace


def box_vertices_faces(x0,y0,z0,x1,y1,z1):
    vertices = [[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],
                [x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]]
    faces = [[3,2,1,0],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]]
    return vertices, faces


def box(x0,y0,z0,x1,y1,z1):
    return Mesh.from_vertices_and_faces(*box_vertices_faces(x0,y0,z0,x1,y1,z1))


def radial(x,y,rings,sides=12,phase=0):
    """Build a capped surface from (height, x radius, y radius) rings."""
    vertices = [(x+rx*cos(phase+i*2*pi/sides),y+ry*sin(phase+i*2*pi/sides),z)
                for z,rx,ry in rings for i in range(sides)]
    faces = [list(reversed(range(sides)))]
    for ring in range(len(rings)-1):
        offset = ring*sides
        for i in range(sides):
            j = (i+1)%sides
            faces.append([offset+i,offset+j,offset+j+sides,offset+i+sides])
    faces.append(list(range(len(vertices)-sides,len(vertices))))
    return Mesh.from_vertices_and_faces(vertices,faces)


def gable(x0,y0,z0,x1,y1,height):
    mid = (x0+x1)/2
    vertices = [[x0,y0,z0],[x1,y0,z0],[mid,y0,z0+height],
                [x0,y1,z0],[x1,y1,z0],[mid,y1,z0+height]]
    # Outward winding; ridge runs along Y, matching the original prototype.
    faces = [[0,1,2],[5,4,3],[0,3,4,1],[0,2,5,3],[1,4,5,2]]
    return Mesh.from_vertices_and_faces(vertices,faces)


def parts(h,p):
    x0,y0,x1,y1 = h.bounds(p)
    floor = h.body_z(p)
    z = floor+h.wall_h
    body = box(h.x-h.w/2,h.y-h.d/2,floor,h.x+h.w/2,h.y+h.d/2,z)
    roof = gable(x0,y0,z,x1,y1,h.roof_h) if h.roof == "gable" else box(x0,y0,z,x1,y1,z+h.roof_h)
    center = floor+h.window_center_z
    windows = [box(h.x+offset-5,h.y-h.d/2-.6,center-8,
                   h.x+offset+5,h.y-h.d/2-.2,center+8)
               for offset in (-h.w*.2,h.w*.2)]
    return body,roof,windows


def terrace_mesh(items,p):
    terrace = rear_terrace(items,p)
    if terrace is None:
        return None
    z = p.base_height
    profile = [
        (terrace["slope_start_y"],z),
        (p.depth,z),
        (p.depth,z+terrace["rise"]),
        (terrace["deck_start_y"],z+terrace["rise"]),
    ]
    vertices = [(x,y,z) for x in (0,p.width) for y,z in profile]
    faces = [[3,2,1,0],[4,5,6,7]]
    faces.extend([i,(i+1)%4,(i+1)%4+4,i+4] for i in range(4))
    return Mesh.from_vertices_and_faces(vertices,faces)


def fence_mesh(run):
    """Pale wood pickets with two ties, modeled as one viewer object per run."""
    x0,y0,z = run["start"]
    x1,y1,_ = run["end"]
    height = run["height"]
    length = hypot(x1-x0,y1-y0)
    dx,dy = (x1-x0)/length,(y1-y0)/length
    vertices,faces = [],[]
    pitch_count = max(1,ceil((length-4)/6))
    for i in range(pitch_count+1):
        x = 2+i*(length-4)/pitch_count
        profile = [(x-2,z),(x+2,z),(x+2,z+height-3),(x,z+height),
                   (x-2,z+height-3)]
        offset=len(vertices)
        vertices.extend((px,py,pz) for py in (-1,1) for px,pz in profile)
        faces.extend([[offset+i for i in range(5)],[offset+i for i in reversed(range(5,10))]])
        faces.extend([offset+j for j in (i,i+5,(i+1)%5+5,(i+1)%5)] for i in range(5))
    for rail_z in (z+6,z+14):
        offset=len(vertices)
        rail_vertices,rail_faces = box_vertices_faces(0,-1.6,rail_z,length,-.7,rail_z+.7)
        vertices.extend(rail_vertices)
        faces.extend([offset+i for i in face] for face in rail_faces)
    return Mesh.from_vertices_and_faces(
        [(x0+dx*x-dy*y,y0+dy*x+dx*y,z) for x,y,z in vertices],faces)


def to_trimesh(mesh):
    import trimesh
    vertices, polygons = mesh.to_vertices_and_faces()
    faces = [[face[0],face[i],face[i+1]] for face in polygons for i in range(1,len(face)-1)]
    result = trimesh.Trimesh(vertices=vertices,faces=faces,process=True)
    result.fix_normals()
    return result


def from_trimesh(mesh):
    return Mesh.from_vertices_and_faces(mesh.vertices.tolist(),mesh.faces.tolist())


def base_meshes(p):
    """Show individual 9 mm deck boards and their underside crosspieces."""
    from .construction import boards
    stock = [b for b in boards(p) if b['origin'][2] < p.base_height]
    if not stock:
        return [box(0,0,0,p.width,p.depth,p.base_height)]
    meshes=[]
    for b in stock:
        x,y,z=b['origin']; w,d,t=b['size']
        if b.get('role')=='crosspiece':
            mesh=box(x,y,z,x+w,y+d,z+t)
            mesh.attributes['board_role']='crosspiece'
        else:
            # Tiny visual seam only; cut dimensions remain exact in the board data.
            mesh=box(x+(.15 if x else 0),y+(.15 if y else 0),z,
                     x+w-(.15 if x+w<p.width else 0),
                     y+d-(.15 if y+d<p.depth else 0),z+t)
        mesh.name=b['name']
        meshes.append(mesh)
    return meshes
