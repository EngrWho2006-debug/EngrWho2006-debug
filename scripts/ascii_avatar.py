import os, random, colorsys, requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

USER = os.environ["GH_USER"]

# ---- tweak karo ----
COLS = 80              # kam = GIF chhoti aur fast
FONT_SIZE = 12
SAT_MULT = 1.8
GAMMA = 1.5
MIN_V, MAX_V = 0.22, 0.92
BG_STRENGTH = 0.18
CONTRAST = 1.2
CHARS = " .:-=+*#%@"
GLITCH = "01#$%&@*+=<>/\\|{}[]"
BASE_BG = (8, 10, 16)

FRAMES = 34            # animation length
SCAN_SPAN = 22         # upar se neeche kitne frames me pahunche
JITTER = 9             # random delay, zyada = zyada glitchy
FRAME_MS = 70
HOLD_MS = 4000         # final image kitni der rukti hai, phir loop
# --------------------

random.seed(7)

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
    v = MIN_V + (MAX_V - MIN_V) * (v ** GAMMA)
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)

# har cell ka data pehle se nikal lo
cells = []
for y in range(rows):
    for x in range(COLS):
        col = deepen(small.getpixel((x, y)))
        ch_final = CHARS[gray.getpixel((x, y)) * (len(CHARS) - 1) // 255]
        bg = tuple(int(BASE_BG[i] + (col[i] - BASE_BG[i]) * BG_STRENGTH) for i in range(3))
        reveal = int(y / rows * SCAN_SPAN + random.uniform(0, JITTER))
        cells.append((x, y, col, bg, ch_final, reveal))

def render(f):
    out = Image.new("RGB", (COLS * cw, rows * ch), BASE_BG)
    d = ImageDraw.Draw(out)
    for x, y, col, bg, c, reveal in cells:
        px, py = x * cw, y * ch
        if f >= reveal:                       # final character
            d.rectangle([px, py, px + cw, py + ch], fill=bg)
            if c != " ":
                d.text((px, py), c, font=font, fill=col)
        elif f >= reveal - 3:                 # glitch phase
            dim = tuple(int(v * 0.55) for v in col)
            d.text((px, py), random.choice(GLITCH), font=font, fill=dim)
    return out

frames = [render(f) for f in range(FRAMES)]
pal = [fr.convert("P", palette=Image.ADAPTIVE, colors=128) for fr in frames]
durations = [FRAME_MS] * (len(pal) - 1) + [HOLD_MS]

pal[0].save(
    "ascii-avatar.gif",
    save_all=True,
    append_images=pal[1:],
    duration=durations,
    loop=0,
    optimize=True,
    disposal=1,
)
