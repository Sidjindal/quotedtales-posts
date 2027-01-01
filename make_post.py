#!/usr/bin/env python3
"""Usage: python3 -I make_post.py OUT.jpg "line 1" "line 2" ..."""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont

out, lines = sys.argv[1], sys.argv[2:]
font = subprocess.check_output(['fc-match', '-f', '%{file}', 'serif']).decode()
def card(W, H):
    """Soft dark gradient with large, wrapped white text."""
    top, bottom = (44, 26, 72), (12, 10, 24)
    im = Image.new('RGB', (1, H))
    for y in range(H):
        im.putpixel((0, y), tuple(int(a + (b - a) * y / H) for a, b in zip(top, bottom)))
    im = im.resize((W, H))
    d = ImageDraw.Draw(im)
    size = 72
    while True:
        f = ImageFont.truetype(font, size)
        rows = []
        for l in lines:
            w = d.textlength
            if w(l, font=f) <= 940 or size > 58 or ' ' not in l:
                rows.append(l)
                continue
            words = l.split()  # still too wide: split into two even halves
            rows += min(([' '.join(words[:i]), ' '.join(words[i:])] for i in range(1, len(words))),
                        key=lambda p: max(w(x, font=f) for x in p))
        step = int(size * 1.55)
        if size <= 32 or (len(rows) * step <= H * 0.5 and max(d.textlength(r, font=f) for r in rows) <= 940):
            break
        size -= 2
    y = (H - len(rows) * step) // 2 - 40
    for r in rows:
        d.text((540, y), r, font=f, fill=(250, 248, 255), anchor='ma')
        y += step
    d.text((540, y + 50), '- Quotedtales', font=ImageFont.truetype(font, 36), fill=(190, 175, 215), anchor='ma')
    return im
im = card(1080, 1350)
im.save(out, quality=95)
