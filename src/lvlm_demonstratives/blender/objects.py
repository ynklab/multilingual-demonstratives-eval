import bmesh
import bpy


def place_disk(radius=0.0325 * 4, depth=0.03, disk_x=-0.25):
    # Disk
    disk_mesh = bpy.data.meshes.new("DiskMesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=64,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    bm.to_mesh(disk_mesh)
    bm.free()
    disk = bpy.data.objects.new("MyObjectName", disk_mesh)
    # -0.375, ..., -2.875
    disk.location = (disk_x, 0, 0.685)
    return disk

def place_disks(radius=0.0325 * 4, depth=0.03, disk_xs=[-0.25]):
    # Disks
    disk_mesh = bpy.data.meshes.new("DiskMesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=64,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    bm.to_mesh(disk_mesh)
    bm.free()

    disks = []
    for disk_x in disk_xs:
        disk = bpy.data.objects.new(f"disk-{str(abs(disk_x)).replace('.', '-')}", disk_mesh)
        disk.location = (disk_x, 0, 0.685)
        disks.append(disk)
    return disks


def place_desk_objs():
    # Table top
    tabletop_mesh = bpy.data.meshes.new("TableTopMesh")
    tabletop_bm = bmesh.new()
    bmesh.ops.create_cube(tabletop_bm, size=1.0)
    bmesh.ops.scale(
        tabletop_bm, 
        vec=(3.26, 0.9, 0.05), 
        verts=tabletop_bm.verts
    )
    tabletop_bm.to_mesh(tabletop_mesh)
    tabletop_bm.free()
    tabletop_obj = bpy.data.objects.new("TableTop", tabletop_mesh)
    tabletop_obj.location = (-1.625, 0, 0.655)

    # Table leg
    table_leg_mesh = bpy.data.meshes.new("TableLegMesh")
    table_leg_bm = bmesh.new()

    bmesh.ops.create_cube(table_leg_bm, size=1.0)
    bmesh.ops.scale(
        table_leg_bm,
        vec=(3.25, 0.05, 0.655),
        verts=table_leg_bm.verts
    )

    table_leg_bm.to_mesh(table_leg_mesh)
    table_leg_bm.free()

    table_leg_obj = bpy.data.objects.new("TableLegMesh", table_leg_mesh)
    table_leg_obj.location = (-1.625, 0.4, 0.325)

    table_leg_obj2 = bpy.data.objects.new("TableLeg", table_leg_mesh)
    table_leg_obj2.location = (-1.625, -0.4, 0.325)

    return tabletop_obj, table_leg_obj, table_leg_obj2


def place_floor():
    mesh = bpy.data.meshes.new("FloorMesh")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=10.0)
    bm.to_mesh(mesh)
    bm.free()

    floor_obj = bpy.data.objects.new("Floor", mesh)
    floor_obj.location = (0, 0, -0.01)
    return floor_obj

def place_walls():
    ret = []
    for i in range(3):
        bm = bmesh.new()
        mesh = bpy.data.meshes.new(f"Wall{i}Mesh")
        bmesh.ops.create_cube(bm, size=1.0)
        if i < 2:
            bmesh.ops.scale(
                bm, 
                vec=(10.1, 0.1, 10.1), 
                verts=bm.verts
            )
        else:
            bmesh.ops.scale(
                bm, 
                vec=(0.1, 10.1, 10.1), 
                verts=bm.verts
            )
        
        bm.to_mesh(mesh)
        bm.free()

        wall_obj = bpy.data.objects.new(f"Wall{i}", mesh)
        if i == 0:
            wall_obj.location = (0, -5, 5)
        elif i == 1:
            wall_obj.location = (0, 5, 5)
        else:
            wall_obj.location = (-5, 0, 5)
        ret.append(wall_obj)
    return ret