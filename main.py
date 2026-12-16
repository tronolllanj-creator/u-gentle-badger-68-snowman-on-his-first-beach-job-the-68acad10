# -*- coding: utf-8 -*-
"""Brave melting snowman ice-cream vendor on a sunny beach."""

import struct
import zlib
import math
import os

WIDTH = 1024
HEIGHT = 1024

# Allocate framebuffer
fb = bytearray(WIDTH * HEIGHT * 3)

def set_pixel(x, y, r, g, b):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        idx = (y * WIDTH + x) * 3
        fb[idx] = r
        fb[idx+1] = g
        fb[idx+2] = b

def fill_rect(x1, y1, x2, y2, r, g, b):
    x_start = max(0, min(x1, x2))
    x_end = min(WIDTH, max(x1, x2) + 1)
    y_start = max(0, min(y1, y2))
    y_end = min(HEIGHT, max(y1, y2) + 1)
    if x_start >= x_end or y_start >= y_end:
        return
    row_data = bytes([r, g, b]) * (x_end - x_start)
    for y in range(y_start, y_end):
        idx = (y * WIDTH + x_start) * 3
        fb[idx:idx + len(row_data)] = row_data

def fill_circle(cx, cy, radius, r, g, b):
    r_sq = radius * radius
    y_min = max(0, cy - radius)
    y_max = min(HEIGHT, cy + radius + 1)
    for y in range(y_min, y_max):
        dy = y - cy
        dx_extent = int(math.sqrt(max(0, r_sq - dy * dy)))
        x_start = max(0, cx - dx_extent)
        x_end = min(WIDTH, cx + dx_extent + 1)
        if x_start < x_end:
            idx = (y * WIDTH + x_start) * 3
            length = x_end - x_start
            fb[idx:idx + length * 3] = bytes([r, g, b]) * length

def fill_ellipse(cx, cy, rx, ry, r, g, b):
    if rx <= 0 or ry <= 0:
        return
    y_min = max(0, cy - ry)
    y_max = min(HEIGHT, cy + ry + 1)
    for y in range(y_min, y_max):
        dy = y - cy
        val = 1.0 - (dy * dy) / (ry * ry)
        if val > 0:
            dx_extent = int(rx * math.sqrt(val))
            x_start = max(0, cx - dx_extent)
            x_end = min(WIDTH, cx + dx_extent + 1)
            if x_start < x_end:
                idx = (y * WIDTH + x_start) * 3
                length = x_end - x_start
                fb[idx:idx + length * 3] = bytes([r, g, b]) * length

def draw_line(x0, y0, x1, y1, r, g, b, thickness=1):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    
    th2 = thickness * thickness
    # Bounding box for safety
    min_x = max(0, min(x0, x1) - thickness)
    max_x = min(WIDTH, max(x0, x1) + thickness + 1)
    min_y = max(0, min(y0, y1) - thickness)
    max_y = min(HEIGHT, max(y0, y1) + thickness + 1)

    # Simple distance to line segment
    length_sq = (x1 - x0)**2 + (y1 - y0)**2
    for y in range(min_y, max_y):
        for x in range(min_x, max_x):
            if length_sq == 0:
                dist_sq = (x - x0)**2 + (y - y0)**2
            else:
                t = max(0, min(1, ((x - x0)*(x1 - x0) + (y - y0)*(y1 - y0)) / length_sq))
                proj_x = x0 + t * (x1 - x0)
                proj_y = y0 + t * (y1 - y0)
                dist_sq = (x - proj_x)**2 + (y - proj_y)**2
            if dist_sq <= th2:
                set_pixel(x, y, r, g, b)

def fill_polygon(poly, r, g, b):
    if not poly:
        return
    min_y = max(0, min(p[1] for p in poly))
    max_y = min(HEIGHT, max(p[1] for p in poly) + 1)
    
    for y in range(min_y, max_y):
        node_x = []
        j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]
            xj, yj = poly[j]
            if (yi < y and yj >= y) or (yj < y and yi >= y):
                if yi != yj:
                    node_x.append(int(xi + (y - yi) * (xj - xi) / (yj - yi)))
            j = i
        node_x.sort()
        for i in range(0, len(node_x), 2):
            if i + 1 < len(node_x):
                x_start = max(0, node_x[i])
                x_end = min(WIDTH, node_x[i+1] + 1)
                if x_start < x_end:
                    idx = (y * WIDTH + x_start) * 3
                    length = x_end - x_start
                    fb[idx:idx + length * 3] = bytes([r, g, b]) * length

# 1. Background (Sky and Sea and Sand)
# Sky gradient
for y in range(650):
    ratio = y / 650.0
    # Soft warm blue sky
    cr = int(135 + (255 - 135) * (1.0 - ratio))
    cg = int(206 + (250 - 206) * (1.0 - ratio))
    cb = int(250 * (1.0 - ratio) + 240 * ratio)
    idx = y * WIDTH * 3
    row_bytes = bytes([cr, cg, cb]) * WIDTH
    fb[idx:idx + WIDTH * 3] = row_bytes

# Sea
for y in range(650, 780):
    ratio = (y - 650) / 130.0
    cr = int(32 + ratio * 20)
    cg = int(178 + ratio * 20)
    cb = int(170 + ratio * 30)
    idx = y * WIDTH * 3
    row_bytes = bytes([cr, cg, cb]) * WIDTH
    fb[idx:idx + WIDTH * 3] = row_bytes

# Sand
for y in range(780, HEIGHT):
    ratio = (y - 780) / (HEIGHT - 780)
    cr = int(244 - ratio * 15)
    cg = int(225 - ratio * 20)
    cb = int(160 - ratio * 25)
    idx = y * WIDTH * 3
    row_bytes = bytes([cr, cg, cb]) * WIDTH
    fb[idx:idx + WIDTH * 3] = row_bytes

# Huge Blazing Sun
fill_circle(850, 180, 110, 255, 230, 80)
fill_circle(850, 180, 90, 255, 180, 40)
# Sun rays
for angle_deg in range(0, 360, 30):
    rad = math.radians(angle_deg)
    x_inner = int(850 + 105 * math.cos(rad))
    y_inner = int(180 + 105 * math.sin(rad))
    x_outer = int(850 + 150 * math.cos(rad))
    y_outer = int(180 + 150 * math.sin(rad))
    draw_line(x_inner, y_inner, x_outer, y_outer, 255, 200, 50, thickness=6)

# Big Shiny Puddle on Sand under Snowman
fill_ellipse(512, 880, 320, 70, 200, 225, 240)
fill_ellipse(512, 885, 280, 45, 225, 240, 250)

# Snowman Soft Blue Shading Outline (so white snow pops against sand/sky)
fill_circle(512, 690, 205, 190, 215, 235)  # Bottom body shadow
fill_circle(500, 440, 145, 190, 215, 235)  # Head shadow

# Snowman Body (slumping to the right, melting)
fill_ellipse(512, 700, 195, 185, 255, 255, 255)
# Snowman Head (slightly offset for melting/slumping)
fill_ellipse(500, 440, 138, 135, 255, 255, 255)

# Thick pale-blue melt drips running down both sides of face and body
# Left drips
fill_ellipse(380, 480, 25, 45, 200, 225, 245)
fill_ellipse(350, 720, 35, 75, 200, 225, 245)
# Right drips (melting heavily on the right side)
fill_ellipse(620, 500, 30, 55, 200, 225, 245)
fill_ellipse(650, 740, 40, 90, 200, 225, 245)

# Rosy cheeks
fill_ellipse(425, 460, 22, 14, 255, 160, 170)
fill_ellipse(575, 460, 22, 14, 255, 160, 170)

# Coal Eyes
fill_circle(445, 410, 12, 40, 40, 45)
fill_circle(555, 410, 12, 40, 40, 45)

# Brave Wide Grin (curved smile)
for dx in range(-50, 51):
    dy = int(12 * (1.0 - (dx/50.0)**2))
    fill_circle(500 + dx, 470 + dy, 7, 40, 40, 45)

# Drooping carrot nose (pointing down-sideways, not vertical)
poly_nose = [(500, 445), (560, 480), (495, 460)]
fill_polygon(poly_nose, 240, 110, 30)

# Seller Cap (Blue with white trim)
fill_ellipse(500, 310, 110, 35, 60, 120, 210)
fill_rect(390, 290, 610, 320, 60, 120, 210)
# Cap visor sticking out
poly_visor = [(450, 320), (600, 325), (560, 345), (470, 345)]
fill_polygon(poly_visor, 30, 80, 160)

# Striped Apron on Snowman body (Red and White stripes)
fill_polygon([(360, 570), (640, 570), (670, 840), (330, 840)], 240, 240, 240)
for stripe_x in range(360, 650, 40):
    fill_rect(stripe_x, 570, stripe_x + 20, 840, 230, 60, 60)

# Coal Buttons on Apron/Chest
fill_circle(500, 620, 10, 40, 40, 45)
fill_circle(500, 670, 10, 40, 40, 45)
fill_circle(500, 720, 10, 40, 40, 45)

# Stick arms
# Left arm waving proudly (upwards)
draw_line(330, 630, 180, 480, 100, 60, 25, thickness=12)
draw_line(200, 510, 150, 490, 100, 60, 25, thickness=8)
draw_line(200, 510, 170, 540, 100, 60, 25, thickness=8)

# Right arm resting on cart
draw_line(670, 660, 750, 680, 100, 60, 25, thickness=12)

# Sweat drops flying off head
fill_ellipse(390, 330, 8, 14, 100, 180, 230)
fill_ellipse(360, 370, 6, 11, 100, 180, 230)
fill_ellipse(610, 320, 8, 14, 100, 180, 230)
fill_ellipse(640, 360, 6, 11, 100, 180, 230)

# Ice-cream cart beside snowman (Striped cart body)
cart_x, cart_y = 700, 650
fill_rect(cart_x, cart_y, cart_x + 240, cart_y + 180, 220, 220, 220)
for cx_stripe in range(cart_x, cart_x + 240, 40):
    fill_rect(cx_stripe, cart_y, cx_stripe + 20, cart_y + 180, 60, 160, 220)

# Cart wheels
fill_circle(cart_x + 40, cart_y + 180, 45, 50, 50, 50)
fill_circle(cart_x + 40, cart_y + 180, 20, 200, 200, 200)
fill_circle(cart_x + 200, cart_y + 180, 45, 50, 50, 50)
fill_circle(cart_x + 200, cart_y + 180, 20, 200, 200, 200)

# Small beach umbrella shading ONLY the cart (too small to help snowman!)
fill_rect(cart_x + 110, cart_y - 120, cart_x + 130, cart_y, 200, 200, 200)
# Umbrella top canopy
poly_umb = [(cart_x + 120, cart_y - 170), (cart_x - 10, cart_y - 120), (cart_x + 250, cart_y - 120)]
fill_polygon(poly_umb, 230, 50, 50)
fill_rect(cart_x + 50, cart_y - 145, cart_x + 90, cart_y - 120, 240, 240, 240)
fill_rect(cart_x + 150, cart_y - 145, cart_x + 190, cart_y - 120, 240, 240, 240)

# Four colourful, big, dripping ice-cream cones on cart tray
tray_y = cart_y
cone_colors = [
    (255, 130, 160), # Strawberry
    (255, 200, 80),  # Lemon
    (120, 220, 120), # Mint
    (180, 120, 230)  # Grape
]
for i, col in enumerate(cone_colors):
    cx_pos = cart_x + 35 + i * 55
    cy_pos = tray_y - 10
    # Cone waffle triangle
    fill_polygon([(cx_pos - 18, cy_pos), (cx_pos + 18, cy_pos), (cx_pos, cy_pos + 50)], 210, 150, 90)
    # Big dripping scoop
    fill_circle(cx_pos, cy_pos - 15, 28, col[0], col[1], col[2])
    # Dripping ice cream extension
    fill_ellipse(cx_pos + 8, cy_pos + 5, 14, 18, col[0], col[1], col[2])

# PNG encoder
def write_png(filepath, width, height, pixels):
    line_size = width * 3
    raw_data = bytearray()
    for y in range(height):
        raw_data.append(0) # filter type 0
        start = y * line_size
        raw_data.extend(pixels[start:start + line_size])
    compressed = zlib.compress(bytes(raw_data), 6)
    
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
    
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', compressed)
    png += chunk(b'IEND', b'')
    
    out_dir = os.path.dirname(filepath)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    with open(filepath, 'wb') as f:
        f.write(png)
    return len(png)

output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
output_path = os.path.join(output_dir, 'entry.png')
file_size = write_png(output_path, WIDTH, HEIGHT, fb)
print("snowman beach job: melting ice-cream seller, 1024x1024 entry.png written")
