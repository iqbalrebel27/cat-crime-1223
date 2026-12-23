#!/usr/bin/env python3
"""The Leaf Did It - wordless cat crime scene, original procedural art, stdlib only.

A grey tabby sits proudly beside an overturned terracotta flowerpot.
No caption, no lettering, no speech bubbles: the evidence does the talking.
"""
import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def clamp(v): return 0 if v < 0 else 255 if v > 255 else int(v)

def blend(x, y, c, a):
    if a <= 0 or x < 0 or y < 0 or x >= W or y >= H: return
    if a > 1: a = 1
    i = (y * W + x) * 3
    buf[i]   = clamp(buf[i]   + (c[0] - buf[i])   * a)
    buf[i+1] = clamp(buf[i+1] + (c[1] - buf[i+1]) * a)
    buf[i+2] = clamp(buf[i+2] + (c[2] - buf[i+2]) * a)

def smooth(d, soft=2.0):
    t = 0.5 - d / (2 * soft)
    return 0.0 if t <= 0 else 1.0 if t >= 1 else t * t * (3 - 2 * t)

def ellipse(cx, cy, rx, ry, c, a=1.0, rot=0.0):
    R = max(rx, ry) + 3
    ca, sa = math.cos(rot), math.sin(rot)
    for y in range(max(0, int(cy-R)), min(H, int(cy+R)+1)):
        for x in range(max(0, int(cx-R)), min(W, int(cx+R)+1)):
            dx, dy = x - cx, y - cy
            u = (dx*ca + dy*sa) / rx; v = (-dx*sa + dy*ca) / ry
            d = (math.sqrt(u*u + v*v) - 1.0) * min(rx, ry)
            blend(x, y, c, a * smooth(d))

def circle(cx, cy, r, c, a=1.0): ellipse(cx, cy, r, r, c, a)

def polygon(pts, c, a=1.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(max(0, int(min(ys))-2), min(H, int(max(ys))+3)):
        for x in range(max(0, int(min(xs))-2), min(W, int(max(xs))+3)):
            inside = False; dmin = 1e9
            for i in range(n):
                x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
                if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1) + x1:
                    inside = not inside
                vx, vy = x2-x1, y2-y1
                t = max(0.0, min(1.0, ((x-x1)*vx + (y-y1)*vy) / (vx*vx + vy*vy + 1e-9)))
                dmin = min(dmin, math.hypot(x-(x1+t*vx), y-(y1+t*vy)))
            blend(x, y, c, a * smooth(-dmin if inside else dmin))

def segment(x1, y1, x2, y2, w, c, a=1.0):
    R = w/2 + 3
    vx, vy = x2-x1, y2-y1; L2 = vx*vx + vy*vy + 1e-9
    for y in range(max(0, int(min(y1,y2)-R)), min(H, int(max(y1,y2)+R)+1)):
        for x in range(max(0, int(min(x1,x2)-R)), min(W, int(max(x1,x2)+R)+1)):
            t = max(0.0, min(1.0, ((x-x1)*vx + (y-y1)*vy) / L2))
            d = math.hypot(x-(x1+t*vx), y-(y1+t*vy)) - w/2
            blend(x, y, c, a * smooth(d))

def curve(pts, w, c, a=1.0):
    for i in range(len(pts)-1):
        segment(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], w, c, a)

def rrect(cx, cy, w, h, r, c, a=1.0, rot=0.0):
    R = math.hypot(w, h)/2 + 3
    ca, sa = math.cos(rot), math.sin(rot)
    for y in range(max(0, int(cy-R)), min(H, int(cy+R)+1)):
        for x in range(max(0, int(cx-R)), min(W, int(cx+R)+1)):
            dx, dy = x-cx, y-cy
            u = dx*ca + dy*sa; v = -dx*sa + dy*ca
            qx = abs(u) - (w/2 - r); qy = abs(v) - (h/2 - r)
            d = math.hypot(max(qx,0), max(qy,0)) + min(max(qx,qy), 0) - r
            blend(x, y, c, a * smooth(d))

# ---------- palette ----------
WALL_L=(246,226,188); WALL_D=(222,186,138)
WOOD=(158,104,62); WOOD_D=(120,74,42); WOOD_L=(190,132,84)
GREY=(140,146,156); GREY_D=(104,110,122); GREY_L=(176,182,192)
CREAM=(255,246,230); PINK=(244,158,158); DARK=(44,40,44)
TERRA=(196,96,58); TERRA_D=(158,68,40); TERRA_L=(226,134,88)
SOIL=(84,56,34); SOIL_L=(120,84,50); SOIL_D=(58,38,22)
LEAF=(74,156,84); LEAF_D=(48,118,62); LEAF_L=(120,196,110)

# ---------- background: warm wall ----------
for y in range(H):
    t = y / H
    c = tuple(clamp(WALL_L[i]*(1-t) + WALL_D[i]*t) for i in range(3))
    buf[y*W*3:(y+1)*W*3] = bytes(c) * W
for rr,aa in [(360,0.03),(300,0.03),(240,0.035),(180,0.04),(120,0.045)]:
    ellipse(150, 170, rr, rr*0.78, (255,252,230), aa)
# window with daylight, upper right (no lettering, just panes + sun)
rrect(838, 196, 268, 300, 16, (140,96,60))
rrect(838, 196, 240, 272, 10, (196,228,238))
circle(900, 128, 40, (255,226,120))
ellipse(790, 150, 62, 26, (255,255,255), 0.9)
ellipse(880, 250, 74, 28, (255,255,255), 0.85)
segment(838, 62, 838, 332, 14, (140,96,60))
segment(720, 196, 956, 196, 14, (140,96,60))
rrect(838, 360, 300, 26, 10, (158,110,68))  # sill
# small framed leaf print, upper-left wall (the cat's taste in art)
rrect(104, 196, 128, 156, 10, (140,96,60))
rrect(104, 196, 108, 136, 7, (252,246,230))
curve([(104,258),(102,208),(108,158)], 7, LEAF_D)
for (lx,ly,lr) in [(84,198,-0.8),(128,186,0.8),(86,234,-0.7),(126,222,0.7)]:
    ellipse(lx,ly,15,30,LEAF,1.0,lr)

# ---------- floor ----------
for y in range(724, H):
    t = (y-724)/(H-724)
    c = tuple(clamp(WOOD_L[i]*(1-t) + WOOD_D[i]*t) for i in range(3))
    buf[y*W*3:(y+1)*W*3] = bytes(c) * W
segment(0,724,W,724,6,WOOD_D,0.8)
for yy in (812, 900, 972):
    segment(0,yy,W,yy,4,WOOD_D,0.35)
for (gx,gy,gl) in [(90,772,200),(760,856,180),(180,938,240)]:
    curve([(gx,gy),(gx+gl*0.5,gy+6),(gx+gl,gy)], 3, WOOD_D, 0.30)
# rug under the suspect
ellipse(392, 918, 330, 74, (178,84,72), 0.9)
ellipse(392, 918, 286, 58, (206,120,96), 0.9)
ellipse(392, 918, 238, 44, (232,176,132), 0.9)

# ---------- soil spill fanning toward viewer (evidence) ----------
ellipse(748, 896, 286, 88, SOIL)
ellipse(612, 868, 158, 56, SOIL)
ellipse(884, 858, 152, 54, SOIL)
ellipse(712, 874, 176, 42, SOIL_L, 0.55)
ellipse(640, 858, 82, 20, (150,108,66), 0.5)
for (dx,dy,dr) in [(452,914,17),(486,952,12),(962,940,19),(990,892,11),(548,976,13),(700,962,15)]:
    ellipse(dx,dy,dr,dr*0.55,SOIL)
for (dx,dy) in [(660,842),(742,830),(820,884),(596,900),(908,916),(764,922)]:
    circle(dx,dy,9,SOIL_D); circle(dx-3,dy-3,4,SOIL_L,0.8)

def pawprint(cx, cy, s, rot, a=0.95):
    ellipse(cx, cy, 18*s, 14*s, SOIL_D, a, rot)
    for (ox,oy) in [(-21,-15),(-7,-21),(7,-21),(21,-15)]:
        ca,sa = math.cos(rot), math.sin(rot)
        ellipse(cx+ox*s*ca-oy*s*sa, cy+ox*s*sa+oy*s*ca, 7*s, 9*s, SOIL_D, a, rot)
pawprint(548, 896, 0.95, -0.5)
pawprint(478, 928, 0.9, -0.9)

# ---------- cat shadow ----------
ellipse(392, 904, 268, 50, (70,44,24), 0.32)

# ---------- tail curled around front, tip in the soil ----------
curve([(612,838),(684,892),(604,938),(452,944),(322,926)], 60, GREY)
for (tx,ty) in [(652,874),(584,924),(484,942)]:
    segment(tx,ty-25,tx-8,ty+25,16,GREY_D,0.85)
ellipse(306,922,44,30,CREAM)
ellipse(300,930,30,18,SOIL_L,0.55)  # soil-dusted tail tip

# ---------- body: seated, chest out, chin high, paws prim ----------
ellipse(392, 738, 236, 208, GREY)
ellipse(392, 652, 186, 214, GREY)
ellipse(392, 694, 116, 166, CREAM)
ellipse(218, 766, 72, 128, GREY_D, 0.45, 0.25)
ellipse(566, 766, 72, 128, GREY_D, 0.45, -0.25)
for (sx,sy,rot) in [(224,696,0.5),(214,762,0.4),(560,696,-0.5),(570,762,-0.4)]:
    segment(sx-34*math.cos(rot), sy-34*math.sin(rot), sx+34*math.cos(rot), sy+34*math.sin(rot), 15, GREY_D, 0.8)
segment(342, 704, 338, 872, 64, GREY)
segment(446, 704, 450, 872, 64, GREY)
segment(342, 704, 338, 872, 64, GREY_L, 0.25)
ellipse(336, 888, 52, 34, CREAM)               # left paw, spotless
ellipse(452, 888, 52, 34, SOIL)                # right paw: CAUGHT
ellipse(452, 880, 40, 24, SOIL_L, 0.75)
for tx in (318, 336, 354):
    segment(tx, 866, tx, 888, 5, GREY_D, 0.7)
for tx in (434, 452, 470):
    segment(tx, 866, tx, 888, 5, SOIL_D, 0.7)
ellipse(192, 888, 62, 36, GREY); ellipse(592, 888, 62, 36, GREY)
ellipse(182, 894, 40, 24, CREAM); ellipse(602, 894, 40, 24, CREAM)

# ---------- head: HUGE, proud and innocent ----------
polygon([(182,322),(212,92),(378,196)], GREY)
polygon([(602,322),(572,92),(406,196)], GREY)
polygon([(214,304),(232,136),(350,212)], PINK)
polygon([(570,304),(552,136),(434,212)], PINK)
ellipse(392, 396, 270, 238, GREY)
ellipse(392, 456, 208, 166, GREY_L, 0.35)
polygon([(136,434),(182,524),(126,544),(198,600),(286,564)], GREY)
polygon([(648,434),(602,524),(658,544),(586,600),(498,564)], GREY)
for (sx,sl) in [(316,62),(392,82),(468,62)]:
    segment(sx, 178, sx, 178+sl, 17, GREY_D, 0.85)
ellipse(392, 520, 146, 94, CREAM)
ellipse(316, 500, 82, 64, CREAM)
ellipse(468, 500, 82, 64, CREAM)
ellipse(238, 504, 44, 26, PINK, 0.45)
ellipse(546, 504, 44, 26, PINK, 0.45)

# eyes: enormous amber-green, pleading straight at viewer
for ex in (282, 502):
    ellipse(ex, 396, 74, 86, (255,255,255))
    ellipse(ex, 402, 56, 68, (96,168,84))
    ellipse(ex, 402, 56, 68, (52,128,58), 0.35)
    ellipse(ex, 406, 27, 40, (18,16,14))
    circle(ex-20, 370, 17, (255,255,255))
    circle(ex+18, 434, 8, (255,255,255), 0.9)
    curve([(ex-72,372),(ex-40,322),(ex+6,310),(ex+52,326),(ex+74,370)], 10, DARK, 0.9)
    curve([(ex-56,294),(ex-36,276),(ex-8,268),(ex+22,270),(ex+46,286)], 8, GREY_D, 0.85)

polygon([(368,496),(416,496),(392,526)], (226,104,116))
curve([(392,526),(392,542)], 6, DARK, 0.85)
curve([(392,542),(366,558),(340,550)], 7, DARK, 0.9)
curve([(392,542),(418,558),(444,550)], 7, DARK, 0.9)
for (x1,y1,x2,y2) in [(286,504,106,466),(282,532,102,532),(288,558,126,596),
                      (498,504,678,466),(502,532,682,532),(496,558,658,596)]:
    segment(x1,y1,x2,y2,5,(255,252,244),0.95)

# THE leaf, stuck on the head between the ears
curve([(392,196),(398,160),(416,132)], 7, LEAF_D)
ellipse(448, 128, 58, 30, LEAF, 1.0, -0.55)
ellipse(448, 128, 44, 20, LEAF_L, 0.65, -0.55)
curve([(404,152),(448,128),(492,104)], 5, LEAF_D, 0.8)
ellipse(340, 150, 40, 21, LEAF, 1.0, 0.75)
ellipse(340, 150, 29, 13, LEAF_L, 0.6, 0.75)

# ---------- overturned terracotta pot, foreground right ----------
# tapered body on its side, wide mouth facing left toward the spill,
# narrow base at the far right: unmistakably a flowerpot, not a pipe
polygon([(712,724),(928,712),(946,856),(728,900)], TERRA)
polygon([(712,724),(928,712),(934,762),(720,782)], TERRA_L, 0.8)
polygon([(728,900),(946,856),(940,814),(734,850)], TERRA_D, 0.75)
# flat base at the far end (solid, slightly darker)
ellipse(938, 784, 26, 74, TERRA_D, 1.0, -0.06)
ellipse(938, 784, 15, 58, (138,62,36), 1.0, -0.06)
# decorative band grooves (shapes only, no lettering)
curve([(816,722),(826,800),(832,880)], 10, TERRA_D, 0.55)
curve([(876,718),(884,792),(888,866)], 10, TERRA_D, 0.55)
# thick rolled rim lip + dark soil inside the mouth
ellipse(708, 812, 70, 96, TERRA_D, 1.0, -0.10)
ellipse(702, 812, 62, 88, TERRA_L, 1.0, -0.10)
ellipse(700, 812, 50, 74, TERRA, 1.0, -0.10)
ellipse(696, 814, 40, 62, SOIL_D, 1.0, -0.10)
ellipse(684, 788, 22, 34, SOIL, 0.9, -0.10)
for (dx,dy) in [(686,848),(712,862),(672,820)]:
    circle(dx,dy,10,SOIL_L,0.8)
curve([(656,756),(640,812),(654,868)], 10, (255,196,160), 0.55)

# ---------- the plant, sprawled out of the pot ----------
curve([(700,820),(640,846),(566,858),(500,852)], 11, LEAF_D)
curve([(694,792),(622,792),(552,806)], 10, LEAF_D)
curve([(706,850),(656,888),(592,902)], 10, LEAF_D)
for (lx,ly,lr,s) in [(560,842,-1.1,1.0),(516,830,-0.6,0.9),(588,818,-1.4,0.85),
                      (540,792,-0.9,0.8),(606,884,-1.2,0.9),(648,862,-0.7,0.8),
                      (640,770,-1.0,0.75),(700,742,-0.5,0.7)]:
    ellipse(lx,ly,44*s,22*s,LEAF,1.0,lr)
    ellipse(lx,ly,32*s,14*s,LEAF_L,0.6,lr)
    curve([(lx-38*s*math.cos(lr),ly-38*s*math.sin(lr)),
           (lx+38*s*math.cos(lr),ly+38*s*math.sin(lr))], 4, LEAF_D, 0.7)
# one brave stem still reaching up from the wreck
curve([(716,780),(724,716),(748,668)], 9, LEAF_D)
ellipse(772, 650, 40, 21, LEAF, 1.0, -0.7)
ellipse(726, 648, 34, 18, LEAF, 1.0, 0.8)

# ---------- front soil layer + pawprints walking to the suspect ----------
ellipse(780, 958, 272, 60, SOIL)
ellipse(628, 938, 132, 42, SOIL)
ellipse(920, 934, 124, 40, SOIL)
ellipse(740, 940, 140, 26, SOIL_L, 0.38)
ellipse(664, 928, 64, 13, (150,108,66), 0.42)
for (dx,dy) in [(700,962),(806,946),(884,968),(612,956),(756,982)]:
    circle(dx,dy,10,SOIL_D); circle(dx-3,dy-3,4,SOIL_L,0.8)
for (dx,dy,dr) in [(436,962,15),(392,934,10),(988,970,14)]:
    ellipse(dx,dy,dr,dr*0.55,SOIL)
pawprint(382, 976, 0.9, -1.2)
pawprint(300, 950, 0.85, -0.7)
pawprint(226, 980, 0.8, -1.1)
# two fallen leaves on the wood, clear of the soil blob
for (lx,ly,lr) in [(512,972,-0.4),(150,916,0.5)]:
    ellipse(lx,ly,32,16,LEAF,0.95,lr)
    ellipse(lx,ly,22,10,LEAF_L,0.55,lr)
    curve([(lx-28*math.cos(lr),ly-28*math.sin(lr)),
           (lx+28*math.cos(lr),ly+28*math.sin(lr))], 4, LEAF_D, 0.7)

# ---------- vignette ----------
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x-512, y-512) / 724
        if d > 0.72:
            a = min(0.26, (d-0.72)*0.65)
            for xx in range(x, min(W, x+4)):
                blend(xx, y, (40,28,18), a)

def write_png(path):
    raw = b''.join(b'\x00' + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, 'wb') as f: f.write(png)
    return len(png)

if __name__ == '__main__':
    outs = []
    d = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if d: outs.append(os.path.join(d, 'entry.png'))
    outs += ['/output/entry.png', 'output/entry.png', 'entry.png']
    done = []
    for p in outs:
        try:
            n = write_png(p); done.append((p, n))
            if p == 'entry.png' or d: break
        except OSError:
            continue
    print('wrote', done)
