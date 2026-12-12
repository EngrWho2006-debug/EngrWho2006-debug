import os, colorsys, requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

USER = os.environ["GH_USER"]

# ---- yahan se tweak karo ----
COLS = 100            # detail
FONT_SIZE = 14        # bada = color zyada dikhta hai
SATURATION = 2.2      # 1.0 normal, 2-2.5 deep
CONTRAST = 1.25
BRIGHTNESS = 1.0
BG_STRENGTH = 0.35    # 0 = no cell background, 0.5 = bahut rich
CHARS = " .:-=+*#%@"
BASE_BG = (10, 12, 18)
# -----------------------------

img = Image.open(BytesIO(
    requests.get(f"https://github.com/{USER}.png?size=500", timeout=30).content
)).convert("RGB")

try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", FONT_SIZE)
except OSError:
    font = ImageFont.load_default()

cw = max(1, int(font.getlength("M")))
ch = FONT_SIZE + 2
rows = int(img.height / img.width * COLS * cw / ch)

small = img.resize((COLS, rows), Image.LANCZOS)
small = ImageEnhance.Color(small).enhance(SATURATION)
small = ImageEnhance.Contrast(small).enhance(CONTRAST)
small = ImageEnhance.Brightness(small).enhance(BRIGHTNESS)
gray = ImageOps.autocontrast(small.convert("L"))

def deepen(rgb):
    """Color ko vivid rakho aur bahut dark na hone do."""
    r, g, b = [v / 255 for v in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    s = min(1.0, s * 1.15)
    v = max(v, 0.55)               # dark pixels me bhi color dikhe
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)

out = Image.new("RGB", (COLS * cw, rows * ch), BASE_BG)
d = ImageDraw.Draw(out)

for y in range(rows):
    for x in range(COLS):
        px = small.getpixel((x, y))
        if BG_STRENGTH > 0:
            bg = tuple(int(BASE_BG[i] + (px[i] - BASE_BG[i]) * BG_STRENGTH) for i in range(3))
            d.rectangle([x * cw, y * ch, (x + 1) * cw, (y + 1) * ch], fill=bg)
        c = CHARS[gray.getpixel((x, y)) * (len(CHARS) - 1) // 255]
        if c != " ":
            d.text((x * cw, y * ch), c, font=font, fill=deepen(px))

out.save("ascii-avatar.png")
