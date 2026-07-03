import bpy
import math


white_mat = bpy.data.materials.new(name="WhiteMat")
white_mat.use_nodes = True
# bsdf_white = white_mat.node_tree.nodes.get("Principled BSDF")
bsdf_white = next((n for n in white_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if bsdf_white:
    bsdf_white.inputs[0].default_value = (0.9, 0.9, 0.9, 1)

black_mat = bpy.data.materials.new(name="BlackMat")
black_mat.use_nodes = True
# bsdf_black = black_mat.node_tree.nodes.get("Principled BSDF")
bsdf_black = next((n for n in black_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if bsdf_black:
    bsdf_black.inputs[0].default_value = (0.0, 0.0, 0.0, 1)

red_mat = bpy.data.materials.new(name="RedMat")
red_mat.use_nodes = True
bsdf_red = next((n for n in red_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if bsdf_red:
    bsdf_red.inputs[0].default_value = (1.0, 0.0, 0.0, 1)

blue_mat = bpy.data.materials.new(name="BlueMat")
blue_mat.use_nodes = True
bsdf_blue = next((n for n in blue_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if bsdf_blue:
    bsdf_blue.inputs[0].default_value = (0.0, 0.0, 1.0, 1)

green_mat = bpy.data.materials.new(name="GreenMat")
green_mat.use_nodes = True
bsdf_green = next((n for n in green_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if bsdf_green:
    bsdf_green.inputs[0].default_value = (0, 0.15, 0, 1)

orange_mat = bpy.data.materials.new(name="OrangeMat")
orange_mat.use_nodes = True
bsdf_orange = next((n for n in orange_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if bsdf_orange:
    bsdf_orange.inputs[0].default_value = (0.37, 0.11, 0, 1)

magenta_mat = bpy.data.materials.new(name="MagentaMat")
magenta_mat.use_nodes = True
bsdf_magenta = next((n for n in magenta_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if bsdf_magenta:
    bsdf_magenta.inputs[0].default_value = (1, 0, 1, 1)

cyan_mat = bpy.data.materials.new(name="CyanMat")
cyan_mat.use_nodes = True
bsdf_cyan = next((n for n in cyan_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if bsdf_cyan:
    bsdf_cyan.inputs[0].default_value = (0, 1, 1, 1)

yellow_mat = bpy.data.materials.new(name="YellowMat")
yellow_mat.use_nodes = True
bsdf_yellow = next((n for n in yellow_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
if bsdf_yellow:
    bsdf_yellow.inputs[0].default_value = (0.35, 0.35, 0, 1)

def color_set(name, obj):
    match name:
        case "black":
            if obj.data.materials:
                obj.data.materials[0] = black_mat
            else:
                obj.data.materials.append(black_mat)
        case "white":
            if obj.data.materials:
                obj.data.materials[0] = white_mat
            else:
                obj.data.materials.append(white_mat)
        case "red":
            if obj.data.materials:
                obj.data.materials[0] = red_mat
            else:
                obj.data.materials.append(red_mat)
        case "blue":
            if obj.data.materials:
                obj.data.materials[0] = blue_mat
            else:
                obj.data.materials.append(blue_mat)
        case "green":
            if obj.data.materials:
                obj.data.materials[0] = green_mat
            else:
                obj.data.materials.append(green_mat)
        case "orange":
            if obj.data.materials:
                obj.data.materials[0] = orange_mat
            else:
                obj.data.materials.append(orange_mat)
        case "magenta":
            if obj.data.materials:
                obj.data.materials[0] = magenta_mat
            else:
                obj.data.materials.append(magenta_mat)
        case "cyan":
            if obj.data.materials:
                obj.data.materials[0] = cyan_mat
            else:
                obj.data.materials.append(cyan_mat)
        case "yellow":
            if obj.data.materials:
                obj.data.materials[0] = yellow_mat
            else:
                obj.data.materials.append(yellow_mat)
        case _:
            print("Warning: Invalid color name. White is selected.")
            if obj.data.materials:
                obj.data.materials[0] = white_mat
            else:
                obj.data.materials.append(white_mat)


def get_or_create_coin_node_group():
    group_name = "Logic.CoinColorSwap"
    if group_name in bpy.data.node_groups:
        return bpy.data.node_groups[group_name]

    # グループの新規作成
    group = bpy.data.node_groups.new(name=group_name, type='ShaderNodeTree')
    
    # 入力ソケットの定義
    group.interface.new_socket(name="Image Color", in_out='INPUT', socket_type='NodeSocketColor')
    group.interface.new_socket(name="Image Alpha", in_out='INPUT', socket_type='NodeSocketFloat')
    group.interface.new_socket(name="Target Color", in_out='INPUT', socket_type='NodeSocketColor')
    group.interface.new_socket(name="BG Color", in_out='INPUT', socket_type='NodeSocketColor')
    # 出力ソケット
    group.interface.new_socket(name="Final Color", in_out='OUTPUT', socket_type='NodeSocketColor')

    nodes = group.nodes
    links = group.links

    # 内部ロジック
    n_in = nodes.new('NodeGroupInput')
    n_out = nodes.new('NodeGroupOutput')
    
    # ロジック1: 黒い部分を Target Color に変える
    mix_img = nodes.new('ShaderNodeMix')
    mix_img.data_type = 'RGBA'
    # Image Color(0=黒) -> Target Color, Image Color(1=白) -> 白固定
    links.new(n_in.outputs['Image Color'], mix_img.inputs[0])
    links.new(n_in.outputs['Target Color'], mix_img.inputs[6]) 
    mix_img.inputs[7].default_value = (1, 1, 1, 1) # 白

    # ロジック2: 画像の外側(Alpha=0)を BG Color で埋める
    mix_bg = nodes.new('ShaderNodeMix')
    mix_bg.data_type = 'RGBA'
    links.new(n_in.outputs['Image Alpha'], mix_bg.inputs[0])
    links.new(n_in.outputs['BG Color'], mix_bg.inputs[6])     # 外側
    links.new(mix_img.outputs[2], mix_bg.inputs[7])          # 内側

    links.new(mix_bg.outputs[2], n_out.inputs[0])
    
    return group


def apply_coin_material(marks, colors):
    # 共有グループを取得
    logic_group = get_or_create_coin_node_group()
    
    mats = []
    for mark_path, mark_name in marks:
        for color_vec, color_name in colors:
            mat = bpy.data.materials.new(name=f"{mark_name}_{color_name}")
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            nodes.clear()

            node_coord   = nodes.new('ShaderNodeTexCoord')
            node_mapping = nodes.new('ShaderNodeMapping')
            node_tex     = nodes.new('ShaderNodeTexImage')
            node_group   = nodes.new('ShaderNodeGroup')
            node_group.node_tree = logic_group
    
            node_bsdf    = nodes.new('ShaderNodeBsdfPrincipled')
            node_out     = nodes.new('ShaderNodeOutputMaterial')
            
            # individual
            node_tex.image = bpy.data.images.load(mark_path, check_existing=True)
            node_tex.extension = 'CLIP'
            node_mapping.inputs['Rotation'].default_value[2] = math.radians(-90)
            node_mapping.inputs['Scale'].default_value = (5.0, 5.0, 1.0)
            node_mapping.inputs['Location'].default_value = (0.5, 0.5, 0.0)
    
            # 色の指定（ここを変えるだけで赤にも青にもなる）
            node_group.inputs['Target Color'].default_value = color_vec
            node_group.inputs['BG Color'].default_value = (1, 1, 1, 1) # 基本は白

            # 接続
            links.new(node_coord.outputs['Object'], node_mapping.inputs['Vector'])
            links.new(node_mapping.outputs['Vector'], node_tex.inputs['Vector'])
            
            links.new(node_tex.outputs['Color'], node_group.inputs['Image Color'])
            links.new(node_tex.outputs['Alpha'], node_group.inputs['Image Alpha'])
            
            links.new(node_group.outputs[0], node_bsdf.inputs['Base Color'])
            links.new(node_bsdf.outputs['BSDF'], node_out.inputs['Surface'])

            mats.append(mat)
    return mats


def apply_centered_material_with_white_bg(target_obj, image_path, color):
    img = bpy.data.images.load(image_path, check_existing=True)

    mat = bpy.data.materials.new(name=f"Mat_{target_obj.name}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    # ノード作成
    node_coord   = nodes.new('ShaderNodeTexCoord')
    node_mapping = nodes.new('ShaderNodeMapping')
    node_tex     = nodes.new('ShaderNodeTexImage')
    node_mix_img = nodes.new('ShaderNodeMix') # 画像内の色変換用
    node_mix_bg  = nodes.new('ShaderNodeMix') # 外側を白く塗る用
    node_bsdf    = nodes.new('ShaderNodeBsdfPrincipled')
    node_out     = nodes.new('ShaderNodeOutputMaterial')

    node_tex.image = img
    node_tex.extension = 'CLIP' # 範囲外をAlpha=0にして、画像外を白で埋める

    node_mapping.inputs['Scale'].default_value = (5.0, 5.0, 1.0)
    node_mapping.inputs['Location'].default_value = (0.5, 0.5, 0.0)

    node_mix_img.data_type = 'RGBA'
    node_mix_img.inputs[6].default_value = color # 0(黒) -> 赤
    node_mix_img.inputs[7].default_value = (1, 1, 1, 1) # 1(白) -> 白

    node_mix_bg.data_type = 'RGBA'
    node_mix_bg.inputs[6].default_value = (1, 1, 1, 1) # Alpha 0(外側) -> 白

    links.new(node_coord.outputs['Object'], node_mapping.inputs['Vector'])
    links.new(node_mapping.outputs['Vector'], node_tex.inputs['Vector'])
    
    links.new(node_tex.outputs['Color'], node_mix_img.inputs[0])
    
    links.new(node_tex.outputs['Alpha'], node_mix_bg.inputs[0])
    links.new(node_mix_img.outputs[2], node_mix_bg.inputs[7]) # 内側の色をInput Bへ
    
    # node_bsdf.inputs['Roughness'].default_value = 1.0
    # node_bsdf.inputs['Specular IOR Level'].default_value = 0.0

    # 最終出力
    links.new(node_mix_bg.outputs[2], node_bsdf.inputs['Base Color'])
    links.new(node_bsdf.outputs['BSDF'], node_out.inputs['Surface'])

    # 7. 適用
    if target_obj.data.materials:
        target_obj.data.materials[0] = mat
    else:
        target_obj.data.materials.append(mat)

    # スケール適用 (Object座標を正しく反映させるため)
    bpy.context.view_layer.objects.active = target_obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
