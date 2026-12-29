#!/usr/bin/env python3
"""Usage: python3 -I make_post.py OUT.jpg "line 1" "line 2" ..."""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont

out, lines = sys.argv[1], sys.argv[2:]
font = subprocess.check_output(['fc-match', '-f', '%{file}', 'serif']).decode()
im = Image.new('RGB', (1080, 1350), (220, 220, 220))
d = ImageDraw.Draw(im)
size = 52
while size > 24 and max(d.textlength(l, font=ImageFont.truetype(font, size)) for l in lines) > 960:
    size -= 2
f = ImageFont.truetype(font, size)
y = 675 - len(lines) * 42
for l in lines:
    d.text((540, y), l, font=f, fill=(20, 20, 20), anchor='ma')
    y += 84
d.text((540, y + 50), '- Quotedtales', font=ImageFont.truetype(font, 34), fill=(60, 60, 60), anchor='ma')
im.save(out, quality=95)
