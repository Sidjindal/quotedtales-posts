#!/usr/bin/env python3
"""Usage: python3 -I make_reel.py OUT.mp4 love|night "line 1" "line 2" ...
Renders a 9:16 quote Reel with original, self-generated soft music."""
import math, os, random, struct, subprocess, sys, tempfile, wave
from PIL import Image, ImageDraw, ImageFont

out, mood, lines = sys.argv[1], sys.argv[2], sys.argv[3:]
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
im = card(1080, 1920)

SR, DUR, BEAT = 44100, 8, 0.5
# MIDI chord notes, one chord per 2 seconds
CHORDS = {'love':  [[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,65]],
          'night': [[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]]}[mood]
buf = [0.0] * (SR * DUR)

def note(midi, start, length, vol):
    hz = 440 * 2 ** ((midi - 69) / 12)
    i0 = int(start * SR)
    for i in range(min(int(length * SR), len(buf) - i0)):
        t = i / SR
        env = min(1, t / 0.02) * math.exp(-2.2 * t)
        w = 2 * math.pi * hz * t
        buf[i0 + i] += vol * env * (math.sin(w) + 0.35 * math.sin(2 * w) + 0.12 * math.sin(3 * w))

rng = random.Random(' '.join(lines))
for bar in range(DUR // 2):
    ch = CHORDS[bar % 4]
    note(ch[0] - 12, bar * 2, 2.0, 0.30)
    order = rng.choice([[0,1,2,3], [0,2,1,3], [0,1,3,2]])
    for k, n in enumerate(order):
        note(ch[n] + 12, bar * 2 + k * BEAT, 1.8, 0.18)

peak = max(map(abs, buf))
with tempfile.TemporaryDirectory() as tmp:
    png, wav = os.path.join(tmp, 'f.png'), os.path.join(tmp, 'a.wav')
    im.save(png)
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b''.join(struct.pack('<h', int(v / peak * 26000)) for v in buf))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30',
        '-i', png, '-i', wav, '-t', str(DUR), '-af', f'afade=t=out:st={DUR-1.5}:d=1.5',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
        '-ar', '44100', '-ac', '2', '-movflags', '+faststart', out], check=True)
