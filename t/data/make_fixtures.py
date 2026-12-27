#!/usr/bin/env python3
# Makes the pictures in this directory with Pillow, an implementation that has
# nothing to do with GD. Usage: make_fixtures.py DIRECTORY
import math, struct, sys, zlib
from PIL import Image, ImageOps
out = sys.argv[1] + "/"

def base(w, h):
    im = Image.new("RGB", (w, h))
    for y in range(h):
        for x in range(w):
            im.putpixel((x, y), (x * 255 // (w - 1), y * 255 // (h - 1), int(127 + 120 * math.sin(x * y / 90.0))))
    return im

b = base(60, 40)
b.save(out + "base.png")
b.resize((23, 15), Image.LANCZOS).save(out + "small.png")
b.resize((150, 100), Image.LANCZOS).save(out + "large.png")
b.resize((20, 20), Image.LANCZOS, box=(10, 0, 50, 40)).save(out + "cover.png")
b.convert("L").save(out + "gray.png")
b.quantize(16).save(out + "palette.png")
a = b.convert("RGBA")
for y in range(40):
    for x in range(60):
        r, g, bl, _ = a.getpixel((x, y))
        a.putpixel((x, y), (r, g, bl, (x * 4) % 256))
a.save(out + "alpha.png")
a.save(out + "alpha.webp", lossless=True, exact=True)
b.save(out + "lossy.webp", quality=90)
Image.open(out + "lossy.webp").convert("RGB").save(out + "lossy.png")
under = Image.new("RGBA", (60, 40), (200, 100, 50, 255))
Image.alpha_composite(under, a).save(out + "composite.png")
key = b.copy()
key.save(out + "colorkey.png", transparency=(0, 0, 127))
# eight orientations: the stored pixels are such that turning gives the same picture
undo = {1: None, 2: Image.FLIP_LEFT_RIGHT, 3: Image.ROTATE_180, 4: Image.FLIP_TOP_BOTTOM, 5: Image.TRANSPOSE, 6: Image.ROTATE_90, 7: Image.TRANSVERSE, 8: Image.ROTATE_270}
blocks = Image.new("RGB", (48, 32), (255, 255, 255))
blocks.paste((255, 0, 0), (0, 0, 16, 16)); blocks.paste((0, 0, 255), (32, 0, 48, 16)); blocks.paste((0, 160, 0), (0, 16, 16, 32))
for o, t in undo.items():
    s = blocks if t is None else blocks.transpose(t)
    ex = Image.Exif(); ex[0x0112] = o
    s.save(out + "exif%d.jpg" % o, quality=95, subsampling=0, exif=ex)
    im = ImageOps.exif_transpose(Image.open(out + "exif%d.jpg" % o))
    assert im.size == (48, 32) and im.getpixel((4, 4))[0] > 240 and im.getpixel((40, 4))[2] > 240, o
ex = Image.Exif(); ex[0x0112] = 6
blocks.transpose(Image.ROTATE_90).save(out + "exif6.webp", lossless=True, exif=ex)
blocks.transpose(Image.ROTATE_90).save(out + "exif6.png", exif=ex)
b.convert("CMYK").save(out + "cmyk.jpg", quality=95)
b.save(out + "progressive.jpg", quality=95, progressive=True, subsampling=0)
Image.open(out + "progressive.jpg").save(out + "progressive.png")
im2 = Image.eval(b, lambda v: 255 - v)
b.save(out + "animated.webp", save_all=True, append_images=[im2], duration=100)
# a PNG that says 60000 x 60000
def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
open(out + "bomb.png", "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 60000, 60000, 1, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"\0" * 7501 * 20)) + chunk(b"IEND", b""))
