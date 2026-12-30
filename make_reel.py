#!/usr/bin/env python3
"""Usage: python3 -I make_reel.py OUT.mp4 love|night "line 1" "line 2" ...
Renders a 9:16 quote Reel with original, self-generated soft music."""
import math, os, random, struct, subprocess, sys, tempfile, wave
from PIL import Image, ImageDraw, ImageFont

out, mood, lines = sys.argv[1], sys.argv[2], sys.argv[3:]
font = subprocess.check_output(['fc-match', '-f', '%{file}', 'serif']).decode()
im = Image.new('RGB', (1080, 1920), (220, 220, 220))
d = ImageDraw.Draw(im)
size = 52
while size > 24 and max(d.textlength(l, font=ImageFont.truetype(font, size)) for l in lines) > 920:
    size -= 2
f = ImageFont.truetype(font, size)
y = 900 - len(lines) * 42
for l in lines:
    d.text((540, y), l, font=f, fill=(20, 20, 20), anchor='ma')
    y += 84
d.text((540, y + 50), '- Quotedtales', font=ImageFont.truetype(font, 34), fill=(60, 60, 60), anchor='ma')

SR, DUR, BEAT = 44100, 12, 0.5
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
