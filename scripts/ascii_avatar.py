import os, re, requests
from io import BytesIO
from PIL import Image, ImageOps

USER = os.environ["GH_USER"]
WIDTH = 70
CHARS = "@%#*+=-:. "  # dark -> light

img = Image.open(BytesIO(requests.get(f"https://github.com/{USER}.png?size=400").content))
img = ImageOps.autocontrast(img.convert("L"))

# characters taller than wide, so squash height
h = int(img.height / img.width * WIDTH * 0.5)
img = img.resize((WIDTH, h))

lines = []
for y in range(h):
    row = "".join(CHARS[img.getpixel((x, y)) * (len(CHARS) - 1) // 255] for x in range(WIDTH))
    lines.append(row.rstrip())
art = "\n".join(lines)

block = f"<!-- ASCII-START -->\n```\n{art}\n```\n<!-- ASCII-END -->"
readme = open("README.md", encoding="utf-8").read()
readme = re.sub(r"<!-- ASCII-START -->.*?<!-- ASCII-END -->", lambda m: block, readme, flags=re.S)
open("README.md", "w", encoding="utf-8").write(readme)
