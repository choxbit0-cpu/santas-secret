# Halves the relief and roughness textures: at this picture height nobody can see the difference, and graphics cards hold a quarter as much.
import bpy, os, glob
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'tex')
before = after = 0
for p in sorted(glob.glob(os.path.join(D, '*_n.webp')) + glob.glob(os.path.join(D, '*_r.webp'))):
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; w, h = im.size[0], im.size[1]
    if w <= 512: continue
    before += os.path.getsize(p); im.scale(512, int(512 * h / w)); im.file_format = 'WEBP'; im.filepath_raw = p; im.save(quality=90); after += os.path.getsize(p)
print('shrunk %.1f MB to %.1f MB' % (before / 1e6, after / 1e6))
