#!/usr/bin/env python3
"""Generate print.png and demo.gif (PIL only, offline, deterministic)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ACCENT = "#52e39a"
ACCENT2 = "#2dd4bf"


def font(size, bold=False):
    p = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
         else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()


def hx(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def frame(t=0.0):
    W, H = 1200, 750
    img = Image.new("RGB", (W, H), (4, 18, 11))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(4 + int(6 * y / H), 18 + int(16 * y / H), 11 + int(14 * y / H)))
    d.ellipse([-180, -220, 420, 320], fill=hx(ACCENT) + (50,))
    d.ellipse([840, 440, 1380, 920], fill=hx(ACCENT2) + (42,))
    d.rounded_rectangle([48, 36, 620, 92], 28, fill=(255, 255, 255, 18), outline=(255, 255, 255, 45))
    d.text((72, 50), "ARA 1066 · Public Transport Guide", font=font(25, True), fill=(236, 253, 243))
    for i, lab in enumerate(["EN", "PT", "ES"]):
        x = 930 + i * 72
        d.rounded_rectangle([x, 36, x + 60, 92], 28, fill=hx(ACCENT) if i == 0 else (255, 255, 255, 20))
        d.text((x + 16, 52), lab, font=font(20, True), fill=(4, 18, 11) if i == 0 else (220, 245, 230))
    d.text((52, 118), "Central  ->  Aeroporto", font=font(34, True), fill=(240, 253, 244))
    # hero route panel: line map with moving train dot
    d.rounded_rectangle([48, 180, 760, 690], 32, fill=(255, 255, 255, 16), outline=(255, 255, 255, 50), width=2)
    verde = [(120, 600), (250, 500), (380, 520), (500, 400)]
    azul = [(500, 400), (660, 280)]
    amarela = [(120, 600), (330, 640), (660, 280)]
    d.line(amarela, fill=(250, 204, 21, 120), width=8, joint="curve")
    d.line(verde, fill=hx(ACCENT), width=16, joint="curve")
    d.line(azul, fill=hx(ACCENT2), width=16, joint="curve")
    stops = [(120, 600, "Central"), (250, 500, "Mercado"), (380, 520, "Universidade"),
             (500, 400, "Parque"), (660, 280, "Aeroporto")]
    for i, (x, y, name) in enumerate(stops):
        r = 17 if i in (0, 3, 4) else 12
        d.ellipse([x - r, y - r, x + r, y + r], fill=hx(ACCENT) if i < 4 else hx(ACCENT2),
                  outline=(255, 255, 255), width=3)
        d.text((x - 30, y + 26), name, font=font(19, True), fill=(217, 255, 233))
    d.text((512, 352), "transfer", font=font(19, True), fill=(250, 204, 21))
    # animated vehicle along the chosen route
    path = verde + azul[1:]
    total = sum(math.dist(path[i], path[i + 1]) for i in range(len(path) - 1))
    dist = total * t
    for i in range(len(path) - 1):
        seg = math.dist(path[i], path[i + 1])
        if dist <= seg:
            f = dist / seg if seg else 0
            x = path[i][0] + (path[i + 1][0] - path[i][0]) * f
            y = path[i][1] + (path[i + 1][1] - path[i][1]) * f
            d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=(255, 255, 255, 60))
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 255, 255))
            break
        dist -= seg
    cards = [("ESTIMATED TOTAL", "38 min"), ("FARE", "8.50"), ("TRANSFERS", "1")]
    for i, (lab, val) in enumerate(cards):
        y = 180 + i * 132
        d.rounded_rectangle([792, y, 1152, y + 112], 28, fill=(255, 255, 255, 18), outline=(255, 255, 255, 45))
        d.text((822, y + 18), lab, font=font(19, True), fill=hx(ACCENT))
        d.text((822, y + 48), val, font=font(40, True), fill=(255, 255, 255))
    d.rounded_rectangle([792, 576, 1152, 690], 28, fill=(82, 227, 154, 40), outline=hx(ACCENT) + (200,), width=2)
    d.text((822, 598), "Verde -> Azul", font=font(26, True), fill=(236, 253, 243))
    d.text((822, 638), "wait 7 · ride 26 · pen. 5", font=font(20), fill=(187, 247, 208))
    return img


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    frame(0.45).save(os.path.join(ROOT, "assets", "print.png"))
    frames = [frame(i / 11) for i in range(12)]
    frames[0].save(os.path.join(ROOT, "assets", "demo.gif"), save_all=True,
                   append_images=frames[1:], duration=140, loop=0)
    print("assets ok")


if __name__ == "__main__":
    main()
