"""Prepare a neutral product study with Cycles, an animated camera and three lights.

Example, after installing/reviewing a specific Blender version:
blender --background --factory-startup --python \
  biblioteca/iluminacao-de-estudio/blender_product_scene.py -- \
  --output projetos/estudo/previews/product-study.blend --kind card --render-frame 60

Creates a new file and optional PNG preview. It does not operate the studio's
final-export gate, import brand assets, call APIs or claim a finished campaign.
The studio reference render uses Blender 3.0.1 in CPU mode.
"""

from __future__ import annotations

import argparse
import json
from math import radians, sin, cos
from pathlib import Path
import sys


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--kind", choices=("card", "phone", "laptop"), default="card")
    parser.add_argument("--frames", type=int, default=180)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--width", type=int, default=360)
    parser.add_argument("--height", type=int, default=640)
    parser.add_argument("--samples", type=int, default=128)
    parser.add_argument("--render-frame", type=int)
    script_args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = parser.parse_args(script_args)
    if args.output.suffix != ".blend":
        parser.error("--output must be a new .blend file")
    if args.output.exists():
        parser.error("Output already exists; choose a new filename")
    if not 2 <= args.frames <= 1800 or not 1 <= args.fps <= 120:
        parser.error("frames must be 2..1800 and fps 1..120")
    if not 16 <= args.width <= 1920 or not 16 <= args.height <= 1920:
        parser.error("Preview dimensions must be 16..1920")
    if not 1 <= args.samples <= 256:
        parser.error("samples must be 1..256")
    if args.render_frame is not None and not 1 <= args.render_frame <= args.frames:
        parser.error("--render-frame must be inside the requested frame range")
    return args


def check_visible(bpy, path, minimum_range=0.1):
    """Reject black or flat frames; this does not assess artistic quality."""
    image = bpy.data.images.load(str(path))
    pixels = image.pixels[:]
    values = [max(pixels[i:i + 3]) for i in range(0, len(pixels), 4)]
    bpy.data.images.remove(image)
    if max(values) - min(values) < minimum_range:
        raise RuntimeError(f"Rendered frame is black or flat: {path}")


def main():
    args = arguments()
    # Imports live here so --help and py_compile work without a Blender runtime.
    import bpy
    from mathutils import Vector

    output = args.output.resolve()
    image_output = output.with_name(output.stem + f"-frame-{args.render_frame}.png")
    if args.render_frame is not None and image_output.exists():
        raise FileExistsError(f"Preview already exists: {image_output}")
    if bpy.app.version < (3, 0, 0):
        raise RuntimeError("Blender 3.0 or later required")

    resources = Path(__file__).resolve().parents[1] / "dispositivos-3d" / "device-meshes.json"
    dims = json.loads(resources.read_text(encoding="utf-8"))[args.kind]
    width, height, depth = (float(dims[key]) for key in ("width", "height", "depth"))
    if min(width, height, depth) <= 0:
        raise ValueError("Device dimensions must be positive")

    scene = bpy.data.scenes.new("Studio_Product_Preview")
    if bpy.context.window:
        bpy.context.window.scene = scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    # Denoising is on by default, but a build without OpenImageDenoise (such as
    # Ubuntu's 3.0.1 package) writes a black frame instead of reporting an error.
    import _cycles
    denoise = bool(getattr(_cycles, "with_openimagedenoise", False))
    scene.cycles.use_denoising = denoise
    # Ubuntu's build only offers the Standard view, which clips this light rig.
    scene.view_settings.exposure = -1.1
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.fps = args.fps
    scene.frame_start = 1
    scene.frame_end = args.frames
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_file_extension = True
    scene.render.film_transparent = False
    if not hasattr(scene.render, "use_motion_blur"):
        raise RuntimeError("This Blender version needs a reviewed motion-blur adapter")
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.5

    def material(name, color, metallic, roughness):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        principled = nodes.get("Principled BSDF")
        if principled is None:
            principled = nodes.new("ShaderNodeBsdfPrincipled")
        principled.inputs["Base Color"].default_value = (*color, 1)
        principled.inputs["Metallic"].default_value = metallic
        principled.inputs["Roughness"].default_value = roughness
        return mat

    product_mat = material("Neutral_Metal_Study", (0.54, 0.35, 0.14), 0.48, 0.30)
    floor_mat = material("Neutral_Matte_Floor", (0.025, 0.03, 0.045), 0, 0.5)

    def box(name, size, location, mat):
        sx, sy, sz = (value / 2 for value in size)
        vertices = [(-sx,-sy,-sz),(sx,-sy,-sz),(sx,sy,-sz),(-sx,sy,-sz),
                    (-sx,-sy,sz),(sx,-sy,sz),(sx,sy,sz),(-sx,sy,sz)]
        faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        mesh = bpy.data.meshes.new(name + "_Mesh")
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(obj)
        obj.location = location
        obj.data.materials.append(mat)
        return obj

    product = box("Neutral_" + args.kind, (width,height,depth), (0,0,1.65), product_mat)
    bevel = product.modifiers.new("Rounded_Edge_Study", "BEVEL")
    bevel.width = min(depth / 3, 0.035)
    bevel.segments = 4
    if args.kind == "card":
        # Raised face details made from the same three-dimensional scene geometry.
        brass = material("Brushed_Brass", (0.82, 0.58, 0.19), 0.62, 0.26)
        enamel = material("Dark_Enamel", (0.045, 0.095, 0.11), 0.1, 0.34)
        for i, w in enumerate((width * 0.21, width * 0.31, width * 0.13)):
            strip = box(f"Inlay_{i}", (w, height * 0.026, depth * 0.05),
                        (-width * 0.40 + w / 2, -height * (0.24 + 0.054*i), depth * 0.525), enamel)
            strip.parent = product
        for i in range(6):
            contact = box(f"Contact_{i}", (width * 0.043, height * 0.052, depth * 0.07),
                          (width * (-0.38 + (i%3)*0.048), height * (0.10 + (i//3)*0.059), depth * 0.535), brass)
            contact.parent = product
    box("Floor", (200,200,0.05), (0,0,-0.05), floor_mat)

    focus = bpy.data.objects.new("Focus_Target", None)
    scene.collection.objects.link(focus)
    focus.location = (0,0,1.65)

    camera_data = bpy.data.cameras.new("Studio_Camera")
    camera = bpy.data.objects.new("Studio_Camera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera_data.lens = 58
    camera_data.clip_start = 0.05
    camera_data.clip_end = 250
    camera_data.dof.use_dof = True
    camera_data.dof.focus_object = focus
    camera_data.dof.aperture_fstop = 5.6

    def look_at(obj, target):
        direction = Vector(target) - obj.location
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    def area(name, location, power, size):
        light_data = bpy.data.lights.new(name, "AREA")
        light_data.energy = power
        light_data.shape = "DISK"
        light_data.size = size
        light = bpy.data.objects.new(name, light_data)
        scene.collection.objects.link(light)
        light.location = location
        look_at(light, focus.location)
        return light

    area("Key_Softbox", (-3,-4,5), 700, 4)
    area("Rim_Softbox", (3,2,4), 1000, 3)
    area("Fill_Softbox", (1,-3,2.5), 180, 3)

    world = bpy.data.worlds.new("Studio_World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.03,0.035,0.05,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    scene.world = world

    # Keep two seconds at rest where possible. Changes are keyframed, not driven
    # by wall-clock timing, and the geometric object persists through the study.
    motion_end = max(2, args.frames - 2 * args.fps)
    for frame, angle in ((1,-22), (motion_end,22), (args.frames,22)):
        product.rotation_euler = (radians(75),radians(8),radians(angle))
        product.keyframe_insert(data_path="rotation_euler", frame=frame)
        orbit = radians(-12 + 24 * (frame - 1) / max(1,motion_end - 1)) if frame <= motion_end else radians(12)
        camera.location = (sin(orbit) * 7, -cos(orbit) * 7, 3.2)
        look_at(camera, focus.location)
        camera.keyframe_insert(data_path="location", frame=frame)
        camera.keyframe_insert(data_path="rotation_euler", frame=frame)

    scene["studio_scope"] = "Neutral preview source; no brand campaign or approved final export."
    scene["studio_runtime_status"] = "Generated source. Inspect PBR/DOF/shadows and record runtime evidence."
    scene["studio_geometry_units"] = "Arbitrary dimensions from device-meshes.json."
    output.parent.mkdir(parents=True, exist_ok=True)
    scene.frame_set(args.render_frame or 1)
    bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=True)
    if args.render_frame is not None:
        scene.render.filepath = str(image_output)
        bpy.ops.render.render(write_still=True, scene=scene.name)
        check_visible(bpy, image_output)
    print(json.dumps({"blend":str(output),"png":str(image_output) if args.render_frame is not None else None,
                      "blender_version":bpy.app.version_string,"denoise":denoise,"scope":"preview","runtime_review":"pending"}))


if __name__ == "__main__":
    main()
