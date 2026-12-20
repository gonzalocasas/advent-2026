"""Run with Blender background Python. Arguments are scene JSON and output folder."""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def linear(rgb):
    channels=[int(rgb[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(value/12.92 if value<.04045 else ((value+.055)/1.055)**2.4 for value in channels)+(1,)


def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def area(name,position,target,power,size,color):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=power
    data.shape="DISK"
    data.size=size
    data.color=color
    light=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(light)
    light.location=position
    aim(light,target)
    return light


def main():
    args=sys.argv[sys.argv.index("--")+1:]
    source,output=map(Path,args[:2])
    output.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    materials={}
    collections={}
    document=json.loads(source.read_text())
    if isinstance(document,list):
        document={"meshes":document}
    width=document.get("width_mm",1100)/1000
    depth=document.get("depth_mm",320)/1000
    closeup=document.get("closeup_x_mm",590)/1000
    for i,entry in enumerate(document["meshes"]):
        key=entry["color"],entry["emission"]
        if key not in materials:
            surface=bpy.data.materials.new(entry["color"])
            surface.use_nodes=True
            shader=surface.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Base Color"].default_value=linear(key[0])
            shader.inputs["Roughness"].default_value=.86
            shader.inputs["Emission Color"].default_value=linear(key[0])
            shader.inputs["Emission Strength"].default_value=key[1]
            materials[key]=surface
        mesh=bpy.data.meshes.new(f"Village mesh {i+1}")
        mesh.from_pydata([[v/1000 for v in point] for point in entry["vertices"]],[],entry["faces"])
        mesh.update()
        obj=bpy.data.objects.new(entry.get("part_id",mesh.name),mesh)
        if "filament_id" in entry:
            obj["filament_id"]=entry["filament_id"]
        if "explode" in entry:
            obj["explode"]=[v/1000 for v in entry["explode"]]
        group=entry.get("group","Scenery")
        if group not in collections:
            collections[group]=bpy.data.collections.new(group)
            scene.collection.children.link(collections[group])
        collections[group].objects.link(obj)
        mesh.materials.append(materials[key])

    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
    floor=bpy.context.object
    floor.hide_set(True)
    backdrop=bpy.data.materials.new("Blue hour")
    backdrop.use_nodes=True
    backdrop_shader=backdrop.node_tree.nodes.get("Principled BSDF")
    backdrop_shader.inputs["Base Color"].default_value=(.032,.052,.080,1)
    backdrop_shader.inputs["Roughness"].default_value=1
    bpy.context.object.data.materials.append(backdrop)
    world=bpy.data.worlds.new("Winter evening")
    world.use_nodes=True
    world.node_tree.nodes["Background"].inputs[0].default_value=(.19,.25,.36,1)
    world.node_tree.nodes["Background"].inputs[1].default_value=.3
    scene.world=world
    area("Soft front light",(.23,-.55,.58),(.5,.15,0),9,.75,(1,.84,.69))
    area("Blue winter sky",(.85,.45,.63),(.5,.15,0),16,.8,(.65,.78,1))
    area("Soft side fill",(1.35,-.24,.35),(.5,.1,.05),4,.6,(1,.92,.82))

    scene.render.engine="CYCLES"
    scene.cycles.samples=24
    scene.cycles.use_denoising=True
    scene.view_settings.view_transform="AgX"
    scene.render.image_settings.file_format="PNG"
    scene.render.resolution_percentage=100
    scene.render.threads_mode="FIXED"
    scene.render.threads=6
    camera=bpy.data.objects.new("Camera",bpy.data.cameras.new("Camera"))
    bpy.context.collection.objects.link(camera)
    scene.camera=camera
    camera.data.type="ORTHO"
    for name,position,target,scale,resolution in [
        ("village-at-dusk",(width/2+.57,-1.5,1.08),(width/2,depth/2,.045),
         max(width*1.127,depth*2), (1700,840)),
        ("village-close-up",(closeup+.16,-.66,.39),(closeup,depth*.35,.045),.48,(1450,950)),
        ("facade-detail",(width*.718+.23,-.68,.265),(width*.718,.072,.059),.31,(1280,900)),
    ]:
        camera.location=position
        aim(camera,target)
        camera.data.ortho_scale=scale
        scene.render.resolution_x,scene.render.resolution_y=resolution
        scene.render.filepath=str(output/(name+".png"))
        if name == "village-at-dusk":
            bpy.context.preferences.filepaths.save_version=0
            bpy.ops.wm.save_as_mainfile(filepath=str(output/"village.blend"))
        bpy.ops.render.render(write_still=True)

    def shoot(name,position,target,scale,resolution):
        camera.location=position
        aim(camera,target)
        camera.data.ortho_scale=scale
        scene.render.resolution_x,scene.render.resolution_y=resolution
        scene.render.filepath=str(output/(name+".png"))
        bpy.ops.render.render(write_still=True)

    def explode(direction):
        for obj in scene.objects:
            if "explode" in obj:
                obj.location=tuple(a+direction*b for a,b in zip(obj.location,obj["explode"]))

    # Exploded: roofs clear, bodies raised over the house boards, base board out of its box.
    explode(1)
    shoot("village-exploded",(width/2,-.72,1.1),(width/2,depth/2+.02,.12),width*1.12,(1700,1050))
    box=collections.get("Base board box")
    if box is not None:
        corners=[obj.matrix_world@Vector(c) for obj in box.objects for c in obj.bound_box]
        low=Vector([min(c[i] for c in corners) for i in range(3)])
        high=Vector([max(c[i] for c in corners) for i in range(3)])
        middle=(low+high)/2
        shoot("base-board-box",(middle.x+.22,middle.y+.3,middle.z+.3),middle,.24,(1300,950))
    explode(-1)

    # Underneath: the four chains below the deck, seen from below.
    floor.hide_render=True
    area("Underside light",(width/2,depth/2,-.9),(width/2,depth/2,0),40,1.4,(1,.97,.93))
    shoot("wiring-underneath",(width/2,depth*.35,-1.2),(width/2,depth/2,0),width*1.12,(1700,620))

if __name__ == "__main__":
    main()
