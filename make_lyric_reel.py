#!/usr/bin/env python3
"""Usage: python3 -I make_lyric_reel.py OUT.mp4 "header" "line 1" "line 2" ...
Silent 9:16 Reel, lines appear one at a time. Music is added by hand in Instagram."""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

out, header, lines = sys.argv[1], sys.argv[2], sys.argv[3:]
font = subprocess.check_output(['fc-match', '-f', '%{file}', 'serif']).decode()
SEC = 3.5

def fit(d, text, size):
    while size > 24 and d.textlength(text, font=ImageFont.truetype(font, size)) > 920:
        size -= 2
    return ImageFont.truetype(font, size)

bg = Image.new('RGB', (1080, 1920), (10, 8, 18))
ImageDraw.Draw(bg).ellipse((140, 560, 940, 1360), fill=(70, 35, 105))
bg = bg.filter(ImageFilter.GaussianBlur(180))

with tempfile.TemporaryDirectory() as tmp:
    cmd, filters = ['ffmpeg', '-y', '-loglevel', 'error'], []
    for i, line in enumerate(lines):
        im = bg.copy()
        d = ImageDraw.Draw(im)
        d.text((540, 360), header, font=fit(d, header, 40), fill=(235, 180, 200), anchor='ma')
        d.text((540, 930), line, font=fit(d, line, 58), fill=(255, 255, 255), anchor='ma')
        d.text((540, 1500), '- Quotedtales', font=ImageFont.truetype(font, 32), fill=(170, 160, 190), anchor='ma')
        p = os.path.join(tmp, f'{i}.png')
        im.save(p)
        cmd += ['-loop', '1', '-framerate', '30', '-t', str(SEC), '-i', p]
        filters.append(f'[{i}:v]fade=t=in:d=0.6,fade=t=out:st={SEC-0.5}:d=0.5[v{i}]')
    graph = ';'.join(filters) + ';' + ''.join(f'[v{i}]' for i in range(len(lines))) + f'concat=n={len(lines)}[v]'
    subprocess.run(cmd + ['-filter_complex', graph, '-map', '[v]', '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
