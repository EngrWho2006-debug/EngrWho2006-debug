import os, random, requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageOps

USER = os.environ["GH_USER"]

# ---- tweak karo ----
COLS = 110             # zyada = chehra zyada clear
FONT_SIZE = 12
BG_STRENGTH = 0.80     # 0.6-0.9: zyada = photo jaisa, kam = zyada ASCII jaisa
ZOOM = 1.0             # 1.3-1.6 = chehre pe zoom (face chhota ho to)
FACE_Y = 0.40          # zoom me crop ki vertical position (0 = upar, 1 = neeche)
CHARS = " .:-=+*#%@"
GLITCH = "01#$%&@*+=<>/\\|{}[]"
BASE_BG = (8, 10, 16)

FRAMES = 34
SCAN_SPAN = 22
JITTER = 9
FRAME_MS = 70
HOLD_MS = 4000
# --------------------

random.seed(7)

img = Image.open(BytesIO(
    requests.get(f"https://github.com/{USER}.png?size=500", timeout=30).content
)).convert("RGB")

if ZOOM > 1:
    w, h = img.size
    nw, nh = int(w / ZOOM), int(h / ZOOM)
    left, top = (w - nw) // 2, int((h - nh) * FACE_Y)
    img = img.crop((left, top, left + nw, top + nh))

try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", FONT_SIZE)
except OSError:
    font = ImageFont.load_default()

cw = max(1, int(font.getlength("M")))
ch = FONT_SIZE + 2
rows = int(img.height / img.width * COLS * cw / ch)

small = img.resize((COLS, rows), Image.LANCZOS)          # ORIGINAL colors, no edits
gray = ImageOps.equalize(small.convert("L"))             # sirf character choose karne ke liye

cells = []
for y in range(rows):
    for x in range(COLS):
        col = small.getpixel((x, y))
        bg = tuple(int(v * BG_STRENGTH) for v in col)
        c = CHARS[gray.getpixel((x, y)) * (len(CHARS) - 1) // 255]
        reveal = int(y / rows * SCAN_SPAN + random.uniform(0, JITTER))
        cells.append((x, y, col, bg, c, reveal))

def render(f):
    out = Image.new("RGB", (COLS * cw, rows * ch), BASE_BG)
    d = ImageDraw.Draw(out)
    for x, y, col, bg, c, reveal in cells:
        px, py = x * cw, y * ch
        if f >= reveal:
            d.rectangle([px, py, px + cw, py + ch], fill=bg)
            if c != " ":
                d.text((px, py), c, font=font, fill=col)
        elif f >= reveal - 3:
            dim = tuple(int(v * 0.55) for v in col)
            d.text((px, py), random.choice(GLITCH), font=font, fill=dim)
    return out

frames = [render(f) for f in range(FRAMES)]

# ek hi palette sab frames ke liye (colors accurate rahenge, flicker nahi)
pal_img = frames[-1].quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
pal = [fr.quantize(palette=pal_img, dither=Image.Dither.NONE) for fr in frames]
durations = [FRAME_MS] * (len(pal) - 1) + [HOLD_MS]

pal[0].save(
    "ascii-avatar.gif",
    save_all=True,
    append_images=pal[1:],
    duration=durations,
    loop=0,
    disposal=1,
)
