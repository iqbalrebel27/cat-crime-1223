#!/usr/bin/env python3
"""The Leaf Did It - wordless cat crime scene, original procedural art, stdlib only.

A grey tabby sits proudly beside an overturned terracotta flowerpot.
No caption, no lettering, no speech bubbles: the evidence does the talking.
Round-2 revision: soft shading and window light, a pot that reads as a pot
(rolled rim collar, strong taper, saucer, drainage hole), soil broken into
scattered clumps instead of one dark blob, and the sprawled plant moved
clear of the muddy paw so the pawprint trail stays readable.
"""
import math, os, random, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)
rng = random.Random(20261223)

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

def glow(cx, cy, r, c, a):
    """Soft radial light/shadow built from stacked translucent ellipses."""
    for i in range(6, 0, -1):
        ellipse(cx, cy, r*i/6, r*0.8*i/6, c, a/6)

def speckles(cx, cy, rx, ry, n, colors, rmin=2, rmax=5, a=0.85):
    for _ in range(n):
        ang = rng.uniform(0, 6.283); rad = math.sqrt(rng.random())
        x = cx + math.cos(ang)*rx*rad; y = cy + math.sin(ang)*ry*rad
        circle(x, y, rng.uniform(rmin, rmax), rng.choice(colors), a)

# ---------- palette ----------
WALL_L=(248,230,194); WALL_D=(224,188,140)
WOOD=(164,110,66); WOOD_D=(122,76,44); WOOD_L=(196,138,88)
GREY=(142,148,158); GREY_D=(102,108,120); GREY_L=(182,188,198); GREY_XL=(208,213,222)
CREAM=(255,247,232); PINK=(244,158,158); DARK=(44,40,44)
TERRA=(198,98,60); TERRA_D=(154,64,38); TERRA_L=(232,142,94); TERRA_XL=(248,182,138)
SOIL=(104,72,42); SOIL_L=(142,102,62); SOIL_D=(70,46,26); SOIL_XL=(172,132,88)
LEAF=(72,154,82); LEAF_D=(44,114,58); LEAF_L=(124,200,112)

# ---------- background: warm wall with window light ----------
for y in range(H):
    t = y / H
    c = tuple(clamp(WALL_L[i]*(1-t) + WALL_D[i]*t) for i in range(3))
    buf[y*W*3:(y+1)*W*3] = bytes(c) * W
glow(850, 180, 420, (255,250,224), 0.55)          # daylight pooling by the window
glow(120, 900, 380, (150,104,64), 0.30)           # gentle falloff, far corner

# window, upper right: sky gradient, sun, clouds, curtains (shapes only)
rrect(846, 204, 272, 308, 16, (120,80,48), 0.35)  # frame shadow
rrect(838, 196, 268, 300, 16, (140,96,60))
for i in range(24):                                # sky, lighter toward the sun
    t = i / 23
    c = tuple(clamp((168,214,236)[j]*(1-t) + (222,242,248)[j]*t) for j in range(3))
    rrect(838, 330 - i*11, 240, 16, 6, c)
glow(902, 126, 110, (255,236,160), 0.8)
circle(902, 126, 38, (255,224,110))
ellipse(788, 152, 60, 24, (255,255,255), 0.92)
ellipse(884, 252, 72, 27, (255,255,255), 0.85)
ellipse(770, 262, 44, 18, (255,255,255), 0.7)
segment(838, 62, 838, 332, 14, (140,96,60))
segment(720, 196, 956, 196, 14, (140,96,60))
rrect(838, 360, 304, 26, 10, (158,110,68))         # sill
rrect(838, 352, 304, 8, 4, (190,140,92))           # sill top light
segment(688, 44, 988, 44, 9, (110,72,44))          # curtain rod
circle(684, 44, 13, (110,72,44)); circle(992, 44, 13, (110,72,44))
for sgn, cx0 in ((-1, 716), (1, 960)):             # draped curtains
    polygon([(cx0-34,52),(cx0+34,52),(cx0+26,290),(cx0+8,362),(cx0-16,362),(cx0-28,290)],
            (192,98,80))
    for k in (-18, -4, 10):
        curve([(cx0+k,60),(cx0+k+sgn*4,200),(cx0+k-2,352)], 6, (158,72,58), 0.55)
    curve([(cx0-30,120),(cx0,150),(cx0+28,120)], 7, (214,124,102), 0.6)

# framed leaf print, upper-left: bigger, matted, with a soft shadow
rrect(140, 226, 188, 228, 12, (120,80,48), 0.30)
rrect(130, 216, 188, 228, 12, (140,96,60))
rrect(130, 216, 164, 204, 8, (252,246,230))
rrect(130, 216, 138, 178, 6, (244,234,208))
curve([(130,292),(126,222),(134,148)], 8, LEAF_D)
for (lx,ly,lr,s) in [(102,176,-0.85,1.15),(160,164,0.85,1.15),(100,224,-0.75,1.0),
                      (162,212,0.75,1.0),(104,266,-0.65,0.85),(158,256,0.65,0.85)]:
    ellipse(lx,ly,17*s,34*s,LEAF,1.0,lr)
    ellipse(lx,ly,11*s,23*s,LEAF_L,0.6,lr)

# baseboard
for y in range(694, 726):
    t = (y-694)/32
    c = tuple(clamp((240,216,176)[i]*(1-t) + (206,172,126)[i]*t) for i in range(3))
    buf[y*W*3:(y+1)*W*3] = bytes(c) * W
segment(0,694,W,694,5,(196,156,108),0.9)
segment(0,726,W,726,6,WOOD_D,0.85)

# ---------- floor: planks with grain and perspective seams ----------
for y in range(726, H):
    t = (y-726)/(H-726)
    c = tuple(clamp(WOOD_L[i]*(1-t) + WOOD_D[i]*t) for i in range(3))
    buf[y*W*3:(y+1)*W*3] = bytes(c) * W
for yy in (800, 878, 950):
    segment(0,yy,W,yy,4,WOOD_D,0.35)
    segment(0,yy+5,W,yy+5,3,WOOD_L,0.30)
for (x1,x2) in [(180,120),(470,440),(760,790)]:    # plank end seams, splayed
    segment(x1,726,x2,1024,4,WOOD_D,0.28)
for (gx,gy,gl) in [(80,766,210),(700,840,190),(150,922,250),(560,982,220)]:
    curve([(gx,gy),(gx+gl*0.5,gy+6),(gx+gl,gy)], 3, WOOD_D, 0.28)

# light shaft from the window, falling across wall and floor
polygon([(724,352),(952,352),(806,1024),(470,1024)], (255,244,206), 0.08)
polygon([(790,352),(900,352),(770,1024),(610,1024)], (255,244,206), 0.06)

# rug under the suspect: woven rings with a soft edge
glow(384, 924, 350, (90,52,30), 0.35)
ellipse(384, 918, 332, 76, (172,80,68), 0.95)
ellipse(384, 918, 292, 62, (202,116,92), 0.95)
ellipse(384, 918, 244, 48, (230,172,128), 0.95)
ellipse(384, 918, 196, 36, (240,198,156), 0.9)
speckles(384, 918, 300, 60, 130, [(190,100,80),(220,150,110)], 1.5, 3, 0.35)

# ---------- soil spill: scattered clumps, floor still showing through ----------
glow(720, 912, 310, (66,42,22), 0.34)              # damp shadow under the spill
for _ in range(130):                               # main fan of clumps
    t = rng.random() ** 0.7
    x = 700 + rng.gauss(0, 165) + t*50
    y = 872 + rng.gauss(0, 36) + t*78
    r = rng.uniform(10, 34) * (1.15 - 0.45*t)
    ellipse(x, y, r, r*0.55, rng.choice([SOIL, SOIL, SOIL_L, SOIL_D]), 0.96)
    ellipse(x-r*0.25, y-r*0.22, r*0.55, r*0.3, SOIL_L, 0.55)
for _ in range(46):                                # stray crumbs reaching out
    x = rng.uniform(430, 1000); y = rng.uniform(852, 1002)
    if (x-384)**2/300**2 + (y-918)**2/70**2 < 0.55: continue  # keep the rug cleaner
    r = rng.uniform(3, 10)
    ellipse(x, y, r, r*0.55, rng.choice([SOIL, SOIL_L, SOIL_D]), 0.95)
speckles(730, 920, 260, 62, 90, [(246,240,224),(232,222,200)], 1.5, 3.5, 0.9)  # perlite
speckles(730, 920, 250, 58, 50, [SOIL_XL, SOIL_L], 2, 5, 0.8)

def pawprint(cx, cy, s, rot, a=0.95):
    ellipse(cx, cy, 18*s, 14*s, SOIL_D, a, rot)
    for (ox,oy) in [(-21,-15),(-7,-21),(7,-21),(21,-15)]:
        ca,sa = math.cos(rot), math.sin(rot)
        ellipse(cx+ox*s*ca-oy*s*sa, cy+ox*s*sa+oy*s*ca, 7*s, 9*s, SOIL_D, a, rot)
# (the pawprint trail is drawn in the foreground layer, after the tail)

# ---------- cat shadow + tail curled around the front ----------
glow(384, 912, 290, (64,40,20), 0.5)
curve([(604,838),(682,894),(600,940),(448,948),(318,928)], 62, GREY)
curve([(604,826),(676,880),(596,926),(452,934)], 30, GREY_L, 0.5)
for (tx,ty) in [(650,876),(582,926),(482,944)]:
    segment(tx,ty-26,tx-8,ty+26,16,GREY_D,0.8)
ellipse(302,924,46,31,CREAM)
ellipse(296,934,32,18,SOIL_L,0.6)                  # soil-dusted tail tip
speckles(300, 930, 34, 18, 16, [SOIL, SOIL_D], 2, 4.5, 0.8)

# ---------- body: seated, chest out, shaded fur, rim light from window ----------
ellipse(384, 742, 238, 210, GREY)
ellipse(384, 656, 188, 216, GREY)
ellipse(300, 700, 130, 190, GREY_D, 0.20, 0.15)    # shadow side, away from window
ellipse(478, 680, 110, 180, GREY_L, 0.28, -0.12)   # lit side
ellipse(384, 800, 200, 130, GREY_D, 0.18)          # belly shade
polygon([(318,566),(450,566),(462,700),(438,758),(412,730),(384,762),
         (356,730),(330,758),(306,700)], CREAM)    # chest fluff, zigzag hem
ellipse(384, 640, 96, 110, CREAM, 0.85)
ellipse(384, 590, 70, 60, (255,252,242), 0.8)
for (sx,sy,rot) in [(222,700,0.5),(212,766,0.4),(546,700,-0.5),(556,766,-0.4)]:
    segment(sx-34*math.cos(rot), sy-34*math.sin(rot),
            sx+34*math.cos(rot), sy+34*math.sin(rot), 15, GREY_D, 0.65)
curve([(560,600),(592,720),(578,848)], 13, GREY_XL, 0.55)   # rim light
segment(338, 708, 334, 872, 66, GREY)              # front legs, prim and parallel
segment(442, 708, 446, 872, 66, GREY)
segment(322, 712, 320, 868, 26, GREY_D, 0.45)
segment(458, 712, 460, 868, 26, GREY_L, 0.55)
ellipse(332, 890, 54, 35, CREAM)                   # left paw: spotless
ellipse(448, 890, 54, 35, SOIL)                    # right paw: CAUGHT, muddy
ellipse(448, 881, 42, 25, SOIL_L, 0.8)
speckles(448, 888, 44, 26, 26, [SOIL_D, SOIL_XL, (246,240,224)], 2, 5, 0.9)
for tx in (314, 332, 350):
    segment(tx, 868, tx, 890, 5, GREY_D, 0.65)
for tx in (430, 448, 466):
    segment(tx, 868, tx, 890, 5, SOIL_D, 0.75)
ellipse(188, 890, 64, 37, GREY); ellipse(580, 890, 64, 37, GREY)
ellipse(178, 896, 42, 25, CREAM); ellipse(590, 896, 42, 25, CREAM)
speckles(384, 700, 90, 130, 14, [SOIL_L, SOIL], 1.5, 3.5, 0.55)  # flecks on the chest

# ---------- head: HUGE, proud and innocent ----------
polygon([(176,326),(206,88),(372,198)], GREY)     # ears
polygon([(592,326),(562,88),(396,198)], GREY)
polygon([(196,306),(222,126),(348,210)], GREY_D, 0.55)
polygon([(572,306),(546,126),(420,210)], GREY_D, 0.55)
polygon([(212,300),(230,140),(340,212)], PINK)
polygon([(556,300),(538,140),(428,212)], PINK)
polygon([(228,282),(240,170),(318,218)], (250,190,190), 0.8)
polygon([(540,282),(528,170),(450,218)], (250,190,190), 0.8)
ellipse(384, 400, 272, 240, GREY)
ellipse(296, 420, 170, 200, GREY_D, 0.16)          # shadow side
ellipse(486, 372, 150, 185, GREY_L, 0.26)          # window-lit side
ellipse(384, 300, 190, 110, GREY_L, 0.35)          # forehead light
polygon([(130,438),(176,528),(120,548),(192,604),(282,566)], GREY)   # cheek fluff
polygon([(638,438),(592,528),(648,548),(576,604),(486,566)], GREY)
curve([(616,300),(652,420),(624,540)], 14, GREY_XL, 0.5)              # rim light
for (sx,sl) in [(310,64),(384,86),(458,64)]:       # tabby forehead stripes
    segment(sx, 176, sx, 176+sl, 17, GREY_D, 0.7)
ellipse(384, 524, 148, 96, CREAM)                  # muzzle
ellipse(310, 502, 84, 66, CREAM)
ellipse(458, 502, 84, 66, CREAM)
ellipse(384, 560, 90, 48, (255,252,242), 0.85)
ellipse(232, 506, 46, 27, PINK, 0.42)              # blush
ellipse(536, 506, 46, 27, PINK, 0.42)
speckles(500, 548, 42, 26, 10, [SOIL_L, SOIL], 1.5, 3.5, 0.6)  # soil flecks, cheek

# eyes: enormous green, pleading straight at the viewer
for ex in (276, 492):
    ellipse(ex, 398, 76, 88, (255,255,255))
    ellipse(ex, 404, 58, 70, (58,134,62))
    ellipse(ex, 396, 52, 62, (96,172,84), 0.85)
    ellipse(ex, 384, 42, 48, (140,206,110), 0.7)
    ellipse(ex, 408, 28, 42, (16,14,12))           # pupil
    circle(ex-21, 370, 18, (255,255,255))          # catchlights
    circle(ex+19, 438, 8, (255,255,255), 0.9)
    curve([(ex-74,374),(ex-42,322),(ex+4,310),(ex+52,326),(ex+76,372)], 11, DARK, 0.92)
    curve([(ex-58,452),(ex-20,472),(ex+24,470),(ex+58,448)], 6, GREY_D, 0.45)
# worried brows, raised toward the middle: pure pleading
curve([(212,306),(252,282),(300,282),(330,300)], 9, GREY_D, 0.85)
curve([(556,306),(516,282),(468,282),(438,300)], 9, GREY_D, 0.85)

polygon([(360,498),(408,498),(384,528)], (228,106,118))   # nose
ellipse(384, 506, 15, 7, (246,152,160), 0.8)
curve([(384,528),(384,544)], 6, DARK, 0.85)
curve([(384,544),(358,560),(332,552)], 7, DARK, 0.9)      # small prim mouth
curve([(384,544),(410,560),(436,552)], 7, DARK, 0.9)
for (x1,y1,x2,y2) in [(280,506,104,468),(276,534,98,534),(282,560,124,598),
                      (488,506,664,468),(492,534,670,534),(486,560,644,598)]:
    curve([(x1,y1),((x1+x2)/2,(y1+y2)/2-6),(x2,y2)], 5, (255,252,244), 0.95)
for (dx,dy) in [(300,516),(318,530),(468,516),(450,530)]:  # whisker dots
    circle(dx, dy, 3, GREY_D, 0.5)

# THE leaf, stuck on the head between the ears (with its little shadow)
ellipse(420, 196, 66, 20, GREY_D, 0.35, -0.2)
curve([(384,198),(392,158),(412,128)], 8, LEAF_D)
ellipse(452, 122, 62, 32, LEAF, 1.0, -0.55)
ellipse(452, 122, 47, 21, LEAF_L, 0.65, -0.55)
curve([(402,150),(452,122),(500,96)], 5, LEAF_D, 0.8)
ellipse(332, 146, 43, 23, LEAF, 1.0, 0.75)
ellipse(332, 146, 31, 14, LEAF_L, 0.6, 0.75)
curve([(356,128),(332,146),(308,164)], 4, LEAF_D, 0.7)

# ---------- overturned terracotta pot, foreground right ----------
# Resting on its side: wide rolled rim toward the cat, body tapering hard
# to a narrow base with a drainage hole. A flowerpot, never a pipe.
glow(800, 922, 240, (64,40,20), 0.5)               # contact shadow
M = (662, 798); B = (932, 848)                     # mouth centre, base centre
polygon([(684,682),(946,782),(920,916),(640,920)], TERRA)          # tapered body
polygon([(684,682),(946,782),(938,824),(668,742)], TERRA_L, 0.75)  # top light
polygon([(640,920),(920,916),(928,864),(656,852)], TERRA_D, 0.7)   # underside shade
curve([(690,716),(812,778),(940,832)], 18, TERRA_XL, 0.5)          # sheen
for t in (0.36, 0.6, 0.82):                        # thrown rings around the body
    tx = 684 + (946-684)*t; ty = 682 + (782-682)*t
    bx = 640 + (920-640)*t; by = 920 + (916-920)*t
    curve([(tx,ty),((tx+bx)/2+12,(ty+by)/2),(bx,by)], 10, TERRA_D, 0.5)
    curve([(tx+10,ty+3),((tx+bx)/2+22,(ty+by)/2+3),(bx+10,by+3)], 5, TERRA_L, 0.45)
curve([(848,800),(866,832),(856,860),(878,886)], 5, TERRA_D, 0.65) # hairline crack
# rolled rim collar: a fat band, wider than the body behind it
polygon([(692,674),(756,692),(740,928),(646,930)], TERRA)
polygon([(692,674),(756,692),(752,752),(680,742)], TERRA_L, 0.85)
polygon([(646,930),(740,928),(742,872),(660,864)], TERRA_D, 0.75)
curve([(702,692),(682,800),(692,910)], 13, TERRA_XL, 0.55)
# mouth: rim rings, then dark soil with clumps and perlite inside
ellipse(662, 798, 52, 128, TERRA_D, 1.0, 0.18)
ellipse(658, 798, 45, 119, TERRA_L, 1.0, 0.18)
ellipse(656, 798, 37, 108, TERRA, 1.0, 0.18)
ellipse(654, 798, 30, 97, SOIL_D, 1.0, 0.18)
ellipse(647, 772, 20, 50, SOIL, 0.9, 0.18)
speckles(652, 798, 22, 82, 34, [SOIL_L, SOIL_XL, (246,240,224)], 2, 5, 0.9)
curve([(622,714),(606,798),(620,884)], 12, TERRA_XL, 0.6)          # rim highlight
# narrow base end with its drainage hole
ellipse(932, 848, 29, 72, TERRA_D, 1.0, 0.18)
ellipse(934, 848, 20, 59, TERRA, 1.0, 0.18)
ellipse(936, 848, 10, 22, (96,44,26), 1.0, 0.18)                   # drainage hole
curve([(918,794),(910,848),(918,902)], 8, TERRA_XL, 0.45)
# the saucer, knocked flat in front-right, holding a little soil of its own
ellipse(892, 956, 112, 28, TERRA_D)
ellipse(892, 948, 104, 24, TERRA)
ellipse(892, 946, 82, 18, TERRA_L, 0.8)
ellipse(882, 946, 56, 12, SOIL, 0.9)
speckles(882, 946, 48, 9, 20, [SOIL_L, SOIL_XL, (246,240,224)], 1.5, 4, 0.9)
curve([(798,942),(892,924),(986,942)], 7, TERRA_XL, 0.55)
# one broken shard by the spill
polygon([(574,906),(626,888),(634,920),(590,932)], TERRA)
polygon([(574,906),(626,888),(628,902),(584,918)], TERRA_L, 0.8)
curve([(582,912),(606,902),(628,908)], 5, TERRA_D, 0.6)

# ---------- the plant, sprawled right and down, clear of the paw ----------
curve([(662,838),(736,896),(828,918)], 11, LEAF_D)
curve([(658,862),(712,916),(786,944)], 9, LEAF_D)
curve([(672,748),(700,684),(730,632)], 9, LEAF_D)   # one brave stem still reaching up
for (lx,ly,lr,sc) in [(756,884,-0.5,0.95),(828,902,-0.25,0.9),(712,850,-0.95,0.8),
                       (700,918,-0.75,0.8),(788,936,-0.35,0.75),(628,756,-1.15,0.65),
                       (612,862,-1.3,0.6)]:
    ellipse(lx,ly,46*sc,23*sc,LEAF,1.0,lr)
    ellipse(lx,ly,33*sc,15*sc,LEAF_L,0.6,lr)
    curve([(lx-40*sc*math.cos(lr),ly-40*sc*math.sin(lr)),
           (lx+40*sc*math.cos(lr),ly+40*sc*math.sin(lr))], 4, LEAF_D, 0.7)
ellipse(762, 618, 42, 22, LEAF, 1.0, -0.7)          # brave stem's two leaves
ellipse(762, 618, 30, 14, LEAF_L, 0.6, -0.7)
ellipse(706, 616, 36, 19, LEAF, 1.0, 0.8)
ellipse(706, 616, 25, 12, LEAF_L, 0.6, 0.8)

# foreground soil clumps fanning from the mouth toward the viewer,
# lighter than the damp shadow so the spill reads as texture, not a blob
for _ in range(42):
    x = 672 + rng.gauss(0, 118); y = 934 + rng.gauss(0, 30)
    r = rng.uniform(8, 24)
    ellipse(x, y, r, r*0.55, rng.choice([SOIL_L, SOIL, SOIL_XL]), 0.96)
    ellipse(x-r*0.25, y-r*0.22, r*0.55, r*0.3, SOIL_XL, 0.5)
speckles(672, 936, 190, 44, 46, [(246,240,224), SOIL_XL], 1.5, 3.5, 0.9)
# the trail: from the spill, straight to the suspect's muddy paw
pawprint(606, 864, 0.95, -0.55, 0.85)
pawprint(550, 900, 1.02, -0.95)
pawprint(508, 938, 0.98, -1.3)

# fallen leaves on the wood, clear of the spill and the paw
for (lx,ly,lr) in [(150,928,0.5),(982,896,-0.4)]:
    ellipse(lx,ly,33,16,LEAF,0.95,lr)
    ellipse(lx,ly,23,10,LEAF_L,0.55,lr)
    curve([(lx-29*math.cos(lr),ly-29*math.sin(lr)),
           (lx+29*math.cos(lr),ly+29*math.sin(lr))], 4, LEAF_D, 0.7)

# ---------- vignette ----------
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x-512, y-512) / 724
        if d > 0.74:
            a = min(0.18, (d-0.74)*0.5)
            for xx in range(x, min(W, x+4)):
                blend(xx, y, (42,30,18), a)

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
