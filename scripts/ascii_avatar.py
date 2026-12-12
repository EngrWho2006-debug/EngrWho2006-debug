import os, colorsys, requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

USER = os.environ["GH_USER"]

# ---- yahan se tweak karo ----
COLS = 100
FONT_SIZE = 14
SAT_MULT = 1.8        # saturation multiplier (HSV me)
GAMMA = 1.5           # 1.0 normal, >1 = colors gehre/dark
MIN_V = 0.22          # kam = dark pixels dark hi rahenge
MAX_V = 0.92          # bright pixels ko safed hone se rokta hai
BG_STRENGTH = 0.18    # 0 = plain background
CONTRAST = 1.2
CHARS = " .:-=+*#%@"
BASE_BG = (8, 10, 16)
# -----------------------------

img = Image.open(BytesIO(
    requests.get(f"https://github.com/{USER}.png?size=500", timeout=30).content
)).convert("RGB")
img = ImageEnhance.Contrast(img).enhance(CONTRAST)

try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", FONT_SIZE)
except OSError:
    font = ImageFont.load_default()

cw = max(1, int(font.getlength("M")))
ch = FONT_SIZE + 2
rows = int(img.height / img.width * COLS * cw / ch)

small = img.resize((COLS, rows), Image.LANCZOS)
gray = ImageOps.autocontrast(small.convert("L"))

def deepen(rgb):
    r, g, b = [v / 255 for v in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    s = min(1.0, s * SAT_MULT)
    v = v ** GAMMA                      # gehra karo
    v = MIN_V + (MAX_V - MIN_V) * v     # range limit
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)

out = Image.new("RGB", (COLS * cw, rows * ch), BASE_BG)
d = ImageDraw.Draw(out)

for y in range(rows):
    for x in range(COLS):
        col = deepen(small.getpixel((x, y)))
        if BG_STRENGTH > 0:
            bg = tuple(int(BASE_BG[i] + (col[i] - BASE_BG[i]) * BG_STRENGTH) for i in range(3))
            d.rectangle([x * cw, y * ch, (x + 1) * cw, (y + 1) * ch], fill=bg)
        c = CHARS[gray.getpixel((x, y)) * (len(CHARS) - 1) // 255]
        if c != " ":
            d.text((x * cw, y * ch), c, font=font, fill=col)

out.save("ascii-avatar.png")
