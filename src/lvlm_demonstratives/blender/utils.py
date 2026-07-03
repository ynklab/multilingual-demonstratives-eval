import bpy
import math

def delete_object():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def place_light():
    light_data = bpy.data.lights.new(name="MyLightData", type='AREA')
    light_data.energy = 500.0
    light_data.color = (1, 1, 1)

    light_obj = bpy.data.objects.new(name="MyLight", object_data=light_data)
    light_obj.location = (0, 0, 5)
    return light_obj

def place_camera():
    cam_data = bpy.data.cameras.new(name="MyCamData")

    cam_data.lens = 15

    cam_obj = bpy.data.objects.new(name="MyCamera", object_data=cam_data)
    # cam_obj.location = (10, -10, 8)
    cam_obj.location = (0.3, 0, 1.5)
    cam_obj.rotation_euler = (math.radians(50), 0, math.radians(90))
    return cam_obj

def render(cam_obj, output_path, engine = "CYCLES"): # BLENDER_EEVEE
    scene = bpy.context.scene

    scene.cycles.samples = 64
    scene.cycles.use_denoising = True

    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 144

    scene.render.engine = engine
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.filepath = output_path
    scene.render.image_settings.file_format = 'PNG'
    scene.camera = cam_obj

    bpy.ops.render.render(write_still=True)
