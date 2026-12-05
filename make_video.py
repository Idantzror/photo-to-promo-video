"""
Product promo video maker
Turns 3-5 product photos into a 9:16 (1080x1920) silent MP4 with slow zooms,
crossfades and text overlays.

Needs: Python 3, Pillow (pip install pillow) and ffmpeg (on your PATH).
Run:   python make_video.py
Edit the SETTINGS section below for each order.
"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont

# ======================= SETTINGS =======================
PHOTO_FOLDER = "photos"            # folder with the photos
OUTPUT_FILE  = "promo.mp4"
FONT_FILE    = "Poppins-SemiBold.ttf"  # any .ttf file next to this script
TEXT_COLOR   = (74, 46, 31)       # dark brown (R, G, B)
TOP_FADE     = (246, 238, 226)    # cream fade behind the text; set to None to turn off
TEXT_TOP     = 170                # pixels from the top where text starts

# One line per clip:
#  photo file, focus x, focus y (0-1, where to center the crop),
#  zoom start, zoom end, seconds, [ (second the text appears, ["line 1", "line 2"]), ... ]
CLIPS = [
    ("1.jpg", 0.45, 0.70, 1.00, 1.12, 3.0, [(0, ["THE ART OF", "SLOW LIVING"])]),
    ("2.jpg", 0.60, 0.75, 1.00, 1.10, 3.0, [(0, ["Handcrafted.", "Naturally beautiful."])]),
    ("3.jpg", 0.50, 0.50, 1.12, 1.00, 3.0, [(0, ["A moment", "just for you"])]),
    ("4.jpg", 0.47, 0.55, 1.00, 1.18, 6.0, [(0, ["Bring warmth", "into your space."]),
                                            (3.0, ["MADE WITH CARE.", "MADE FOR YOU."])]),
]
CROSSFADE = 0.5   # seconds of overlap between clips
# ========================================================

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
COLOR = TEXT_COLOR + (255,)

def prep(f, fx, fy):
    im = Image.open(os.path.join(HERE, PHOTO_FOLDER, f)).convert("RGB")
    iw, ih = im.size; tr = W / H
    cw, ch = (ih * tr, ih) if iw / ih > tr else (iw, iw / tr)
    cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2)
    im = im.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2)))
    return im.resize((int(W * 1.2), int(H * 1.2)), Image.LANCZOS)

srcs = [prep(*c[:3]) for c in CLIPS]

def base(i, t):
    im = srcs[i]; z0, z1, D = CLIPS[i][3], CLIPS[i][4], CLIPS[i][5]
    p = min(1, max(0, t / D)); p = p * p * (3 - 2 * p); z = z0 + (z1 - z0) * p
    sw, sh = im.size; cw, ch = sw / z, sh / z; x0 = (sw - cw) / 2; y0 = (sh - ch) / 2
    return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC).convert("RGBA")

shade = None
if TOP_FADE:
    GH = 640; g = Image.new("L", (1, GH))
    for y in range(GH): g.putpixel((0, y), int(215 * (1 - y / GH) ** 1.4))
    shade = Image.new("RGBA", (W, GH), TOP_FADE + (0,)); shade.putalpha(g.resize((W, GH)))

def text_layer(lines):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    size = 86
    while True:
        f = ImageFont.truetype(os.path.join(HERE, FONT_FILE), size)
        if max(d.textlength(s, font=f) for s in lines) <= 940 or size < 40: break
        size -= 4
    y = TEXT_TOP
    for s in lines:
        w = d.textlength(s, font=f); d.text(((W - w) / 2, y), s, font=f, fill=COLOR); y += int(size * 1.25)
    return L

layers = [[(st, text_layer(ln)) for st, ln in c[6]] for c in CLIPS]

def fade(L, a):
    if a >= 1: return L
    L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * a))); return L

def clip_img(i, t):
    D = CLIPS[i][5]; img = base(i, t)
    if shade: img.alpha_composite(shade, (0, 0))
    segs = layers[i]
    for k, (st, L) in enumerate(segs):
        en = segs[k + 1][0] if k + 1 < len(segs) else D
        last = (i == len(CLIPS) - 1 and k == len(segs) - 1)
        a = min(1, max(0, (t - st - 0.3) / 0.5))
        if not last: a *= min(1, max(0, (en - t) / 0.4))
        if a > 0: img.alpha_composite(fade(L, a))
    return img.convert("RGB")

starts = []; s = 0
for c in CLIPS: starts.append(s); s += c[5] - CROSSFADE
total = starts[-1] + CLIPS[-1][5]; N = int(round(total * FPS))
out = os.path.join(HERE, OUTPUT_FILE)
p = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                      "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                      "-movflags", "+faststart", out], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
for k in range(N):
    t = k / FPS
    i = max(j for j in range(len(CLIPS)) if starts[j] <= t); lt = t - starts[i]
    img = clip_img(i, lt)
    if i > 0 and lt < CROSSFADE:
        img = Image.blend(clip_img(i - 1, t - starts[i - 1]), img, lt / CROSSFADE)
    p.stdin.write(img.tobytes())
    if k % FPS == 0: print(f"rendering... {k // FPS}s of {total:.1f}s")
p.stdin.close(); p.wait()
print("Done:", out)
