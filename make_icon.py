#!/usr/bin/env python3
"""Generate icon-512.png (coral background, white house, coral heart) without PIL."""
import struct, zlib

W = H = 512
BG = (232, 146, 124)      # coral #E8927C
WHITE = (255, 250, 246)
HEART = (224, 116, 92)

px = [[BG] * W for _ in range(H)]

def in_rect(x, y, x0, y0, x1, y1):
    return x0 <= x <= x1 and y0 <= y <= y1

def in_tri(x, y, ax, ay, bx, by, cx, cy):
    def sign(px_, py_, qx, qy, rx, ry):
        return (px_ - rx) * (qy - ry) - (qx - rx) * (py_ - ry)
    d1 = sign(x, y, ax, ay, bx, by)
    d2 = sign(x, y, bx, by, cx, cy)
    d3 = sign(x, y, cx, cy, ax, ay)
    neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (neg and pos)

def in_circle(x, y, cx, cy, r):
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r

def in_heart(x, y, cx, cy, s):
    # two circles + triangle
    if in_circle(x, y, cx - 0.5 * s, cy - 0.35 * s, 0.62 * s):
        return True
    if in_circle(x, y, cx + 0.5 * s, cy - 0.35 * s, 0.62 * s):
        return True
    return in_tri(x, y, cx - 1.06 * s, cy - 0.12 * s, cx + 1.06 * s, cy - 0.12 * s, cx, cy + 1.15 * s)

# house: roof triangle + body rect, centered
for y in range(H):
    for x in range(W):
        house = in_tri(x, y, 256, 96, 96, 246, 416, 246) or in_rect(x, y, 128, 246, 384, 420)
        if house:
            px[y][x] = WHITE
            if in_heart(x, y, 256, 330, 52):
                px[y][x] = HEART

raw = b''.join(b'\x00' + b''.join(struct.pack('BBB', *px[y][x]) for x in range(W)) for y in range(H))

def chunk(tag, data):
    c = struct.pack('>I', len(data)) + tag + data
    return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

png = (b'\x89PNG\r\n\x1a\n'
       + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9))
       + chunk(b'IEND', b''))

open('icon-512.png', 'wb').write(png)
print('icon-512.png written:', len(png), 'bytes')
