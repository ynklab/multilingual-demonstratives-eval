import bpy

from lvlm_demonstratives.blender.materials import color_set, apply_coin_material
from lvlm_demonstratives.blender.objects import place_disks, place_desk_objs, place_floor, place_walls
from lvlm_demonstratives.blender.utils import delete_object, place_light, place_camera, render


def main(disk_xs, marks, colors, output_format, engine = "BLENDER_EEVEE"):
    delete_object()
    bpy.context.scene.view_settings.view_transform = 'Standard'

    table_objs = place_desk_objs()
    for table_obj in table_objs:
        color_set("black", table_obj)
        bpy.context.collection.objects.link(table_obj)

    floor = place_floor()
    color_set("white", floor)
    bpy.context.collection.objects.link(floor)

    walls = place_walls()
    for wall in walls:
        color_set("white", wall)
        bpy.context.collection.objects.link(wall)

    light_obj = place_light()
    bpy.context.collection.objects.link(light_obj)

    cam_obj = place_camera()
    bpy.context.collection.objects.link(cam_obj)

    disks = place_disks(disk_xs=disk_xs)
    for disk in disks:
        bpy.context.collection.objects.link(disk)
    # color_set("white", disk)
    materials = apply_coin_material(marks, colors)
    # apply_centered_material_with_white_bg(disk, mark_path, color)
    for disk in disks:
        for material in materials:
            for disk2 in disks:
                if disk2.name == disk.name:
                    disk2.hide_render = False
                    if disk2.data.materials:
                        disk2.data.materials[0] = material
                    else:
                        disk2.data.materials.append(material)

                    bpy.context.view_layer.objects.active = disk2
                    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
                else:
                    disk2.hide_render = True

            render(cam_obj, output_format.format(disk.name, material.name), engine)



if __name__ == "__main__":
    colors = [
        ((1, 0, 0, 1), "red"),
        ((0, 0.15, 0, 1), "green"),
        ((0.37, 0.11, 0, 1), "orange"),
        ((0, 0, 1, 1), "blue"),
        ((0.35, 0.35, 0, 1), "yellow"),
        ((0, 1, 1, 1), "cyan"),
        ((1, 0, 1, 1), "magenta"),
        ((0, 0, 0, 1), "black"),
    ]
    marks = [
        ("data/textures/square.png", "square"),
        ("data/textures/cross.png", "cross"),
        ("data/textures/circle.png", "circle"),
        ("data/textures/star.png", "star"),
        ("data/textures/triangle.png", "triangle"),
    ]

    main([-0.25, -0.50, -1.50, -1.75, -2.75, -3.00], marks, colors, "outputs/dataset/pic_{}_{}.png", engine="CYCLES")
