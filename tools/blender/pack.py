"""Denoises the raw bake, packs six light groups into two textures plus vertex attributes, writes the static GLB.
usage: pack.py <webp quality> [area]   (area defaults to factory)"""
import pickle, json, numpy as np, sys
from geo import *
AREA = sys.argv[2] if len(sys.argv) > 2 else "factory"; SUF, PRE = ("", "") if AREA == "factory" else ("_" + AREA, AREA + "_")
T_ = os.environ["TEMP"]; z = np.load(os.path.join(T_, f"ss_bake{SUF}.npz")); arch_, mats, PA, pm = pickle.load(open(os.path.join(T_, f"ss_geo{SUF}.pkl"), "rb")); clear(); RES = z["iA"].shape[0]
def denoise(rgb):
    sc = bpy.context.scene; im = bpy.data.images.new("in", RES, RES, float_buffer=True); im.colorspace_settings.name = "Non-Color"; b = np.ones((RES, RES, 4), np.float32); b[..., :3] = rgb; im.pixels.foreach_set(b.ravel()); im.update()
    t = bpy.data.node_groups.new("c", "CompositorNodeTree"); t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); a = t.nodes.new("CompositorNodeImage"); a.image = im; d = t.nodes.new("CompositorNodeDenoise"); o = t.nodes.new("NodeGroupOutput"); t.links.new(a.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], o.inputs[0]); sc.compositing_node_group = t; sc.render.use_compositing = True
    if not sc.camera: c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c
    sc.render.resolution_x = sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = "Raw"; f = os.path.join(T_, "ss_dn.exr"); sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    r = bpy.data.images.load(f); r.colorspace_settings.name = "Non-Color"; q = np.empty(RES * RES * 4, np.float32); r.pixels.foreach_get(q); bpy.data.images.remove(r); os.remove(f); return q.reshape(RES, RES, 4)[..., :3]
scale = {}; tex = []
for tri in ("ABC", "DME"):
    raw = np.stack([z["i" + k] for k in tri], -1); dn = np.stack([denoise(np.repeat(raw[..., i:i + 1], 3, -1))[..., 0] for i in range(3)], -1); print(tri, "raw", raw.mean((0, 1)).round(3), "denoised", dn.mean((0, 1)).round(3)); s = np.array([np.percentile(dn[..., i], 99.8) for i in range(3)]); [scale.__setitem__(k, float(s[i])) for i, k in enumerate(tri)]; tex.append(np.sqrt(np.clip(dn / s, 0, 1)))
for n, a in zip(("lmA", "lmB"), tex):
    im = bpy.data.images.new(n, RES, RES); b = np.ones((RES, RES, 4), np.float32); b[..., :3] = a + (np.random.default_rng(1).random(a.shape) - .5) / 255; im.pixels.foreach_set(np.clip(b, 0, 1).ravel()); im.file_format = "WEBP"; f = os.path.join(ASSETS, PRE + n + ".webp"); im.save(filepath=f, quality=int(sys.argv[1]) if len(sys.argv) > 1 else 96); print(n, round(os.path.getsize(f) / 1e6, 2), "MB")
# split vertices where the light UV has seams
V, N, UV, C, F, M, J, W = arch_; uv = z["uv"]; key = np.stack([F.ravel(), np.round(uv[:, 0] * 65535), np.round(uv[:, 1] * 65535)], 1).astype(np.int64); u, inv = np.unique(key, axis=0, return_inverse=True); i = u[:, 0]; print("arch verts", len(V), "->", len(u))
g = GLB(); g.mesh("arch", (V[i], N[i], UV[i], C[i], inv.reshape(-1, 3), M, J[i], W[i]), extra=dict(_mats=mats), uv2=u[:, 1:] / 65535)
q = lambda t: np.stack([np.sqrt(np.clip(z["v" + k] / scale[k], 0, 1)) for k in t], 1); g.mesh("props", PA, extra=dict(_mats=pm, _LA=q("ABC"), _LB=q("DME"))); g.save(os.path.join(ASSETS, AREA + ".glb")); p = os.path.join(ASSETS, AREA + ".json"); L = json.load(open(p)); L["scale"] = scale; json.dump(L, open(p, "w"), separators=(",", ":")); print(scale)
