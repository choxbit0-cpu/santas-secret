"""Shared light baking for areas built after the factory floor.
Six light groups share two bakes as pure red, green and blue; pack.py turns the result into textures."""
import pickle, time
from geo import *
MEAN = dict(floor="#6b472e", brick="#6b473b", plaster="#ad997a", iron="#38353a", steel="#9c9c9e", paint="#d1cfcf", felt="#bdbdbd", leather="#b8b8b8", skin="#d4d4d4", concrete="#615e59", snowfield="#dfe5ee", snow="#e6ebf2", timber="#472e1c", pine="#ab7a4c")
LOOSE = ("bulb", "xmas", "window", "beacons", "it_", "ember")

def lamp(group, kind, pos, e, rad=.05, look=None, **k):
    from mathutils import Vector
    l = bpy.data.lights.new("L_" + group, kind); l.energy = e
    if kind == "AREA": l.shape = "RECTANGLE"; l.size, l.size_y = rad
    elif kind == "SUN": l.angle = rad
    else: l.shadow_soft_size = rad
    for a, b in k.items(): setattr(l, a, b)
    o = bpy.data.objects.new("L_" + group, l); o.location = pos
    if look is not None: o.rotation_euler = Vector(look).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)

def scene(A, P, D, simple, skip=()):
    clear(); oa = to_object(A, "arch"); op = to_object(P, "props")
    for n, (g, pos) in D.items():
        if n.startswith(LOOSE if simple else ("it_",)) or n in skip: continue
        o = to_object(g, n); o.location = pos
    if simple:
        for m in bpy.data.materials:
            nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "tint"
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = (*col(MEAN.get(m.name.split(".")[0], "#ffffff")), 1)
            nt.links.new(at.outputs[0], mx.inputs[7]); bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(mx.outputs[2], bw.inputs[0]); nt.links.new(bw.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0])
    return oa, op

def bake(name, A, P, D, lights, res, spp, skip=()):
    oa, op = scene(A, P, D, True, skip); arch = A.arrays(); sc = bpy.context.scene
    import addon_utils; addon_utils.enable("cycles"); sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "OPTIX"
    c = sc.cycles; c.device = "GPU"; c.samples = spp; c.max_bounces = c.diffuse_bounces = 5; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = False; sc.render.use_persistent_data = True; t0 = time.time()
    me = oa.data; me.uv_layers.active = me.uv_layers.new(name="LM"); bpy.context.view_layer.objects.active = oa; [o.select_set(False) for o in bpy.data.objects]; oa.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.13, island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method="ADD", margin=.0009, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
    me = oa.data; lm = me.uv_layers["LM"]; uv = np.empty(len(me.loops) * 2, np.float32); lm.uv.foreach_get("vector", uv); uv = uv.reshape(-1, 2); t = uv.reshape(-1, 3, 2); e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; print("unwrap %.0fs, atlas used %.0f%%" % (time.time() - t0, 50 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum()))
    me.uv_layers.active = lm; lm.active_render = True; im = bpy.data.images.new("lm", res, res, float_buffer=True); im.colorspace_settings.name = "Non-Color"
    for m in oa.data.materials: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; m.node_tree.nodes.active = n
    va = op.data.color_attributes.new("bk", "FLOAT_COLOR", "POINT"); op.data.color_attributes.active_color = va; b = sc.render.bake; b.use_pass_color = False; b.use_pass_direct = b.use_pass_indirect = True; b.margin = 6; raw, vr = {}, {}
    for tri in ("ABC", "DME"):
        t1 = time.time(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("L_")]; [lights(g) for g in tri]
        for o in bpy.data.objects:
            if o.name.startswith("L_"): o.data.color = [1. if tri[q] == o.name[2] else 0. for q in range(3)]
        [o.select_set(False) for o in bpy.data.objects]; oa.select_set(True); bpy.context.view_layer.objects.active = oa; b.target = "IMAGE_TEXTURES"; bpy.ops.object.bake(type="DIFFUSE"); q = np.empty(res * res * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(res, res, 4); t2 = time.time()
        oa.select_set(False); op.select_set(True); bpy.context.view_layer.objects.active = op; b.target = "VERTEX_COLORS"; c.samples = 10; bpy.ops.object.bake(type="DIFFUSE"); c.samples = spp; va = op.data.color_attributes["bk"]; p = np.empty(len(va.data) * 4, np.float32); va.data.foreach_get("color", p); p = p.reshape(-1, 4)
        for k, g in enumerate(tri): raw[g] = q[..., k].copy(); vr[g] = p[:, k].copy()
        print(tri, "texture %.0fs vertex %.0fs" % (t2 - t1, time.time() - t2), "p99", [np.percentile(raw[g], 99).round(2) for g in tri])
    T_ = os.environ["TEMP"]; np.savez(os.path.join(T_, f"ss_bake_{name}.npz"), uv=uv, **{"i" + k: v for k, v in raw.items()}, **{"v" + k: v for k, v in vr.items()}); pickle.dump((arch, A.mats, P.arrays(), P.mats), open(os.path.join(T_, f"ss_geo_{name}.pkl"), "wb"))
