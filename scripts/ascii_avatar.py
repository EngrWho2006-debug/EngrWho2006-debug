import os, requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

USER = os.environ["GH_USER"]
COLS = 90          # zyada = zyada detail
FONT_SIZE = 12
CHARS = " .:-=+*#%@"   # dark -> bright (dark background ke liye)
BG = (13, 17, 23)      # GitHub dark color

img = Image.open(BytesIO(
    requests.get(f"https://github.com/{USER}.png?size=400", timeout=30).content
)).convert("RGB")

try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", FONT_SIZE)
except OSError:
    font = ImageFont.load_default()

cw = max(1, int(font.getlength("M")))   # character width
ch = FONT_SIZE + 2                      # character height
rows = int(img.height / img.width * COLS * cw / ch)

small = img.resize((COLS, rows))
small = ImageEnhance.Color(small).enhance(1.4)       # colors thode vivid
small = ImageEnhance.Brightness(small).enhance(1.15)
gray = ImageOps.autocontrast(small.convert("L"))

out = Image.new("RGB", (COLS * cw, rows * ch), BG)
d = ImageDraw.Draw(out)
for y in range(rows):
    for x in range(COLS):
        c = CHARS[gray.getpixel((x, y)) * (len(CHARS) - 1) // 255]
        if c != " ":
            d.text((x * cw, y * ch), c, font=font, fill=small.getpixel((x, y)))

out.save("ascii-avatar.png")
