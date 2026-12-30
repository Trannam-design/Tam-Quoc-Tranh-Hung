#!/usr/bin/env python3
"""Button pictures for Tung tin đồn and Ly gián, made from the Trị an and Ngoại giao buttons of the game itself:
words painted out, evening light, new words. usage: icons.py <index.html>"""
import base64, io, os, re, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
t = open(sys.argv[1], encoding='utf-8').read()
here = os.path.dirname(os.path.abspath(__file__))
F = '/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf'
def art(k): return Image.open(io.BytesIO(base64.b64decode(re.search(r'"' + k + r'":"data:image/webp;base64,([^"]+)', t)[1]))).convert('RGBA')
def make(src, box, out, words, tint, size, at):
    im = art(src); a = im.getchannel('A'); rgb = np.array(im.convert('RGB'))
    x0, y0, x1, y1 = box; m = np.zeros(rgb.shape[:2], np.uint8)
    z = rgb[y0:y1, x0:x1].astype(int); lum = z.sum(2) / 3
    ink = ((z[..., 0] - z[..., 1] > 45) & (lum < 175)) | (lum < 90)   # dark red letters
    m[y0:y1, x0:x1] = ink * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8)); m[:, :x0] = 0
    rgb = cv2.inpaint(rgb, m, 5, cv2.INPAINT_TELEA)
    h, w = rgb.shape[:2]; g = rgb.astype(float)
    inner = np.zeros((h, w)); inner[8:h - 8, 8:w - 8] = 1; inner = cv2.GaussianBlur(inner, (0, 0), 2)
    fall = np.clip(1.15 - np.arange(w) / w * 1.25, 0, 1)[None, :] * inner   # evening light over the scene, not over the words
    g = g * (1 - fall[..., None]) + g * np.array(tint) * fall[..., None]
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize((w * 4, h * 4), Image.LANCZOS)
    d = ImageDraw.Draw(im); f = ImageFont.truetype(F, size * 4)
    d.text((at[0] * 4, at[1] * 4), words, font=f, fill=(112, 22, 14), anchor='mm', stroke_width=2, stroke_fill=(112, 22, 14))
    im = im.resize((w, h), Image.LANCZOS).convert('RGBA'); im.putalpha(a); im.save(os.path.join(here, out), quality=88, method=6)
make('k_trian', (143, 20, 250, 66), 'k_tungtin.webp', 'Tung Tin', (.62, .62, .86), 29, (196, 40))
make('k_ngoaigiao', (131, 12, 250, 50), 'k_lygian.webp', 'Ly Gián', (.72, .6, .74), 30, (196, 32))
