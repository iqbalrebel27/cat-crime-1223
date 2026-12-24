#!/usr/bin/env python3
"""The Goldfish Saw Everything - wordless cat crime scene, original procedural art.

A night-time crime scene under a hanging lamp: an orange tabby is caught
mid-tiptoe escaping with the whole stolen plant (root ball and all) hugged
to its chest, head turned back in guilt. The evidence is enormous and in
the foreground - a toppled terracotta pot, a chalk outline, a blank
evidence cone, muddy pawprints leading to its one grounded toe. The only
witness, a goldfish in its bowl, stares. No text anywhere: no letters,
no numbers, no bubbles, no labels.
Stdlib only; renders entry.png at 1024x1024.
"""
import math, os, random, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)
rng = random.Random(20261224)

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
    for i in range(6, 0, -1):
        ellipse(cx, cy, r*i/6, r*0.8*i/6, c, a/6)

def speckles(cx, cy, rx, ry, n, colors, rmin=2, rmax=5, a=0.85):
    for _ in range(n):
        ang = rng.uniform(0, 6.283); rad = math.sqrt(rng.random())
        x = cx + math.cos(ang)*rx*rad; y = cy + math.sin(ang)*ry*rad
        circle(x, y, rng.uniform(rmin, rmax), rng.choice(colors), a)

# ---------- palette: deep teal night vs warm orange suspect ----------
WALL_T=(16,54,68); WALL_B=(10,36,50)
FLOOR_T=(74,52,38); FLOOR_B=(44,30,22)
ORANGE=(238,142,58); ORANGE_D=(198,100,36); ORANGE_L=(252,180,102); ORANGE_XL=(255,212,152)
CREAM=(255,244,224); PINK=(244,150,150); DARK=(38,28,26)
TERRA=(204,100,58); TERRA_D=(152,62,36); TERRA_L=(238,146,94); TERRA_XL=(252,188,140)
SOIL=(102,70,40); SOIL_L=(144,104,62); SOIL_D=(66,42,24); SOIL_XL=(176,136,90)
LEAF=(64,168,84); LEAF_D=(36,116,56); LEAF_L=(132,214,118)
WARM=(255,226,160)

# ---------- room: dark teal wall, dark wood floor ----------
for y in range(726):
    t = y / 726
    c = tuple(clamp(WALL_T[i]*(1-t) + WALL_B[i]*t) for i in range(3))
    buf[y*W*3:(y+1)*W*3] = bytes(c) * W
for y in range(726, H):
    t = (y-726)/(H-726)
    c = tuple(clamp(FLOOR_T[i]*(1-t) + FLOOR_B[i]*t) for i in range(3))
    buf[y*W*3:(y+1)*W*3] = bytes(c) * W
segment(0,726,W,726,7,(8,26,36),0.9)
for yy in (806, 884, 956):
    segment(0,yy,W,yy,4,(30,20,14),0.4)
    segment(0,yy+5,W,yy+5,3,(110,80,54),0.25)
for (x1,x2) in [(200,140),(560,540),(850,880)]:
    segment(x1,726,x2,1024,4,(30,20,14),0.3)
# faint wall panels
for px in (120, 420, 720):
    rrect(px+90, 400, 240, 520, 10, (24,68,84), 0.35)
    rrect(px+90, 400, 216, 496, 10, (14,46,60), 0.35)

# crooked picture frame, knocked askew by the crime (upper left)
rrect(152, 322, 196, 240, 12, (6,20,28), 0.55, -0.14)
rrect(144, 312, 196, 240, 12, (146,98,58), 1.0, -0.14)
rrect(144, 312, 168, 212, 8, (240,228,198), 1.0, -0.14)
rrect(144, 312, 142, 186, 6, (216,200,164), 1.0, -0.14)
curve([(128,392),(140,312),(158,238)], 8, LEAF_D)
for (lx,ly,lr) in [(112,272,-0.8),(172,258,0.8),(110,322,-0.7),(174,308,0.7),(118,366,-0.6)]:
    ellipse(lx,ly,16,32,LEAF,1.0,lr)
    ellipse(lx,ly,10,21,LEAF_L,0.6,lr)

# hanging lamp + interrogation spotlight cone
polygon([(252,96),(322,96),(760,1024),(40,1024)], WARM, 0.10)
polygon([(268,96),(306,96),(620,1024),(180,1024)], WARM, 0.08)
ellipse(420, 918, 400, 104, WARM, 0.16)            # pool of light on the floor
ellipse(420, 918, 300, 76, WARM, 0.12)
segment(287,0,287,58,7,(10,24,32))
polygon([(287,34),(210,124),(364,124)], (20,84,96))
polygon([(287,34),(210,124),(287,124)], (30,112,126), 0.8)
ellipse(287,124,52,10,(255,214,130))
glow(287,130,80,WARM,0.85)
circle(287,130,22,(255,240,196))

# rug under the escape route
ellipse(620, 922, 330, 72, (128,52,54), 0.9)
ellipse(620, 922, 288, 58, (158,74,66), 0.9)
ellipse(620, 922, 240, 44, (186,104,82), 0.9)
speckles(620, 922, 280, 54, 110, [(140,64,60),(200,124,96)], 1.5, 3, 0.35)

# ---------- soil spill: big fan of clumps in the foreground ----------
glow(440, 940, 280, (30,20,12), 0.4)
for _ in range(150):
    x = 430 + rng.gauss(0, 150); y = 928 + rng.gauss(0, 34)
    r = rng.uniform(9, 30)
    ellipse(x, y, r, r*0.52, rng.choice([SOIL, SOIL, SOIL_L, SOIL_D]), 0.96)
    ellipse(x-r*0.25, y-r*0.2, r*0.55, r*0.28, SOIL_L, 0.5)
for _ in range(50):
    x = rng.uniform(240, 820); y = rng.uniform(862, 1006)
    r = rng.uniform(3, 10)
    ellipse(x, y, r, r*0.55, rng.choice([SOIL, SOIL_L, SOIL_D]), 0.95)
speckles(440, 936, 230, 50, 90, [(246,240,224),(232,222,200)], 1.5, 3.5, 0.9)
speckles(440, 936, 220, 46, 50, [SOIL_XL, SOIL_L], 2, 5, 0.8)

def pawprint(cx, cy, s, rot, a=0.95):
    ellipse(cx, cy, 19*s, 15*s, (52,32,18), a, rot)
    for (ox,oy) in [(-22,-16),(-7,-23),(7,-23),(22,-16)]:
        ca,sa = math.cos(rot), math.sin(rot)
        ellipse(cx+ox*s*ca-oy*s*sa, cy+ox*s*sa+oy*s*ca, 7.5*s, 9.5*s, (52,32,18), a, rot)
# (muddy trail + chalk outline are drawn in the foreground, over the spill)

# chalk outline around the spill, dashed (pot drawn later covers its left arc)
for k in range(52):
    if k % 2: continue
    a1 = k/52*6.283; a2 = (k+0.72)/52*6.283
    segment(470+248*math.cos(a1), 940+60*math.sin(a1),
            470+248*math.cos(a2), 940+60*math.sin(a2), 7, (242,246,240), 0.85)

# ---------- the witness: goldfish bowl on a stand, far right ----------
glow(915, 600, 124, (120,200,220), 0.30)
segment(869,712,855,918,16,(52,36,26))
segment(961,712,975,918,16,(52,36,26))
segment(861,820,969,820,12,(52,36,26),0.9)
rrect(915, 704, 200, 26, 10, (84,56,38))
rrect(915, 694, 200, 10, 5, (120,84,54))
circle(915, 600, 106, (150,214,232), 0.32)          # glass
ellipse(915, 614, 98, 90, (86,176,206), 0.5)        # water
ellipse(915, 548, 90, 26, (170,228,244), 0.55)      # water surface
# goldfish, head clear of the suspect, staring left, fin pointing at it
polygon([(963,600),(1009,562),(1003,600),(1009,638)], (252,166,44))   # tail
ellipse(919, 602, 58, 40, (255,178,52))
ellipse(919, 588, 50, 27, (255,204,92), 0.8)
ellipse(901, 618, 37, 21, (244,140,40), 0.7)
polygon([(913,568),(939,536),(951,572)], (252,166,44))              # top fin
curve([(889,628),(866,652),(852,650)], 14, (252,166,44))            # pointing fin
circle(881, 590, 19, (255,255,255))                                  # huge witness eye
circle(873, 590, 10, DARK)
circle(870, 585, 4, (255,255,255))
circle(863, 616, 9, (196,104,28))                                    # shocked O mouth
circle(863, 616, 5, (120,56,16))
for (bx,by,br) in [(869,544,7),(855,566,5),(973,536,6),(983,562,4)]:
    circle(bx, by, br, (220,246,252), 0.65)
ellipse(915, 506, 64, 14, (200,238,248), 0.75)       # bowl rim
ellipse(915, 504, 52, 9, (120,196,222), 0.8)
curve([(839,548),(829,620),(859,678)], 9, (255,255,255), 0.5)       # glass shine
speckles(915, 678, 72, 16, 26, [(240,214,160),(214,182,120)], 2, 4.5, 0.9)  # gravel

# ---------- HUGE overturned pot, foreground left, mouth toward the cat ----------
glow(215, 925, 250, (24,16,10), 0.5)
polygon([(318,668),(96,724),(66,952),(318,998)], TERRA)              # tapered body
polygon([(318,668),(96,724),(84,800),(318,762)], TERRA_L, 0.7)       # top light
polygon([(66,952),(318,998),(318,908),(76,862)], TERRA_D, 0.7)       # underside
curve([(300,706),(190,756),(92,800)], 20, TERRA_XL, 0.45)           # sheen
for t in (0.34, 0.58, 0.8):                                          # thrown rings
    tx = 318 + (96-318)*t; ty = 668 + (724-668)*t
    bx = 318 + (66-318)*t; by = 998 + (952-998)*t
    curve([(tx,ty),((tx+bx)/2-14,(ty+by)/2),(bx,by)], 11, TERRA_D, 0.5)
    curve([(tx-11,ty+3),((tx+bx)/2-25,(ty+by)/2+3),(bx-11,by+3)], 5, TERRA_L, 0.4)
curve([(150,790),(168,824),(156,856),(180,884)], 5, TERRA_D, 0.6)   # crack
# rolled rim collar, fatter than the body behind it
polygon([(312,656),(378,672),(372,1004),(306,1004)], TERRA)
polygon([(312,656),(378,672),(376,748),(314,738)], TERRA_L, 0.85)
polygon([(306,1004),(372,1004),(372,924),(308,918)], TERRA_D, 0.75)
curve([(330,680),(320,830),(330,982)], 14, TERRA_XL, 0.5)
# mouth: rim rings, then dark soil inside
ellipse(352, 836, 58, 166, TERRA_D, 1.0, 0.04)
ellipse(356, 836, 50, 156, TERRA_L, 1.0, 0.04)
ellipse(358, 836, 42, 145, TERRA, 1.0, 0.04)
ellipse(360, 836, 34, 132, SOIL_D, 1.0, 0.04)
ellipse(352, 800, 22, 70, SOIL, 0.9, 0.04)
speckles(358, 836, 26, 118, 40, [SOIL_L, SOIL_XL, (246,240,224)], 2, 5, 0.9)
curve([(312,700),(300,836),(312,972)], 12, TERRA_XL, 0.55)
# broken shard + saucer half-buried in the spill
polygon([(468,884),(528,862),(538,898),(490,914)], TERRA)
polygon([(468,884),(528,862),(532,878),(480,896)], TERRA_L, 0.8)
ellipse(150, 990, 108, 26, TERRA_D)
ellipse(150, 982, 100, 22, TERRA)
ellipse(150, 980, 78, 16, TERRA_L, 0.8)
ellipse(142, 980, 52, 11, SOIL, 0.9)
speckles(142, 980, 44, 8, 18, [SOIL_L, SOIL_XL, (246,240,224)], 1.5, 4, 0.9)

# plant sprawled out of the mouth across the floor
curve([(368,880),(452,922),(548,938)], 12, LEAF_D)
curve([(366,912),(436,958),(520,972)], 10, LEAF_D)
curve([(372,796),(420,742),(462,716)], 9, LEAF_D)
for (lx,ly,lr,sc) in [(470,900,-0.45,1.0),(548,924,-0.2,0.95),(448,952,-0.7,0.85),
                       (528,964,-0.35,0.8),(424,820,-0.95,0.8),(486,700,-0.65,0.85),
                       (436,688,0.7,0.75)]:
    ellipse(lx,ly,50*sc,25*sc,LEAF,1.0,lr)
    ellipse(lx,ly,36*sc,16*sc,LEAF_L,0.6,lr)
    curve([(lx-44*sc*math.cos(lr),ly-44*sc*math.sin(lr)),
           (lx+44*sc*math.cos(lr),ly+44*sc*math.sin(lr))], 4, LEAF_D, 0.7)

# blank evidence cone (no number, no mark of any kind), big in the foreground
glow(468, 936, 74, (24,16,10), 0.45)
polygon([(424,934),(512,934),(468,812)], (250,196,52))
polygon([(468,812),(512,934),(468,934)], (226,162,36), 0.8)
polygon([(446,876),(490,876),(502,908),(434,908)], (252,248,238))
rrect(468, 940, 112, 18, 6, (226,162,36))
curve([(458,836),(448,892)], 8, (255,232,150), 0.7)
# muddy trail over the rug: from the spill to the suspect's grounded toe
pawprint(578, 978, 1.2, 1.25)
pawprint(650, 954, 1.2, 1.45)

# ---------- THE SUSPECT: caught mid-tiptoe, escaping right, head turned back ----------
glow(650, 912, 260, (24,16,10), 0.5)                 # contact shadow
# puffed tail, high and alarmed, S-curved behind the body with spiky fur
curve([(796,548),(884,508),(922,408),(884,302)], 66, ORANGE)
curve([(796,548),(884,508),(922,408),(884,302)], 36, ORANGE_L, 0.55)
for (tx,ty,ta) in [(892,478,0.55),(920,410,0.1),(906,344,-0.45)]:
    segment(tx-26*math.cos(ta), ty-26*math.sin(ta),
            tx+26*math.cos(ta), ty+26*math.sin(ta), 16, ORANGE_D, 0.8)
curve([(916,470),(940,408),(918,340)], 10, ORANGE_XL, 0.4)   # puffed fur edge light
ellipse(882, 296, 31, 27, CREAM, 1.0, -0.5)
ellipse(876, 288, 20, 16, (255,252,242), 0.8, -0.5)
# far hind leg, trailing toe just touching the floor behind
segment(664,692,598,836,80,ORANGE_D)
ellipse(590, 866, 44, 28, ORANGE_D)
ellipse(588, 882, 34, 14, SOIL, 0.9)
speckles(586, 876, 32, 15, 16, [SOIL_D, SOIL_XL], 2, 4.5, 0.9)
# body on a hard escape diagonal, shaded, warm rim from the lamp
ellipse(640, 588, 205, 158, ORANGE, 1.0, -0.32)
ellipse(700, 640, 150, 118, ORANGE_D, 0.35, -0.32)   # shadow underside
ellipse(588, 512, 150, 104, ORANGE_L, 0.5, -0.32)    # lamp-lit back
ellipse(612, 650, 112, 92, CREAM, 0.95, -0.32)       # belly
ellipse(596, 628, 84, 66, (255,252,242), 0.7, -0.32)
curve([(486,478),(566,428),(676,424)], 15, ORANGE_XL, 0.65)   # rim light
for (sx,sy,rot) in [(560,462,0.9),(640,442,1.05),(718,470,1.2),(772,540,1.35)]:
    segment(sx-30*math.cos(rot), sy-30*math.sin(rot),
            sx+30*math.cos(rot), sy+30*math.sin(rot), 16, ORANGE_D, 0.75)
speckles(640, 560, 170, 120, 60, [ORANGE_L, ORANGE_D], 1.5, 3.5, 0.3)  # fur grain
# near hind leg: down on ONE muddy toe
segment(706,696,692,852,96,ORANGE)
segment(668,706,660,846,34,ORANGE_D,0.45)
for (sx,sy) in [(700,758),(696,806)]:
    segment(sx-34,sy,sx+34,sy+8,14,ORANGE_D,0.7)
ellipse(688, 884, 48, 32, ORANGE)
ellipse(688, 896, 42, 22, SOIL)                      # the guilty muddy toe
ellipse(688, 890, 32, 16, SOIL_L, 0.8)
speckles(688, 892, 40, 18, 22, [SOIL_D, SOIL_XL, (246,240,224)], 2, 5, 0.9)
for tx in (662, 688, 714):
    segment(tx, 862, tx, 884, 5, ORANGE_D, 0.7)
# lifted hind leg, bent high, pink toe beans on show
segment(772,664,856,742,102,ORANGE)
segment(856,742,828,838,80,ORANGE)
segment(800,700,872,766,36,ORANGE_L,0.5)
segment(796,676,836,736,14,ORANGE_D,0.65)
segment(838,762,806,822,13,ORANGE_D,0.6)
ellipse(822, 866, 50, 40, CREAM)
ellipse(822, 858, 38, 30, (255,252,242), 0.85)
circle(822, 878, 15, PINK)                           # main pad
for (bx,by) in [(792,848),(812,838),(834,838),(852,850)]:
    circle(bx, by, 9, PINK)
# motion arcs by the lifted paw: the tiptoe is still happening
for (mx,my,mr) in [(896,838,34),(910,806,52)]:
    pts = [(mx+mr*math.cos(a), my+mr*math.sin(a)) for a in
           [x/10 for x in range(-8, 9, 2)]]
    curve(pts, 7, (255,250,238), 0.55)

# head, turned back over the shoulder, ears flattened
polygon([(408,306),(296,262),(386,206)], ORANGE)     # airplane ears
polygon([(622,292),(724,240),(640,196)], ORANGE)
polygon([(400,288),(342,266),(394,234)], PINK)
polygon([(622,276),(678,252),(632,226)], PINK)
ellipse(515, 362, 158, 140, ORANGE)
ellipse(448, 384, 104, 112, ORANGE_D, 0.22)          # shadow side
ellipse(576, 322, 104, 104, ORANGE_L, 0.4)           # lamp side
ellipse(515, 272, 110, 62, ORANGE_L, 0.4)
polygon([(372,404),(404,486),(356,500),(430,540),(478,500)], ORANGE)   # cheek fluff
polygon([(658,404),(626,486),(674,500),(600,540),(552,500)], ORANGE)
curve([(640,268),(672,362),(648,458)], 13, ORANGE_XL, 0.55)
for (sx,sl) in [(452,52),(515,68),(578,52)]:         # forehead stripes
    segment(sx, 238, sx, 238+sl, 16, ORANGE_D, 0.75)
ellipse(515, 452, 96, 66, CREAM)                     # muzzle
ellipse(462, 436, 56, 46, CREAM)
ellipse(568, 436, 56, 46, CREAM)
ellipse(408, 442, 34, 20, PINK, 0.4)                 # blush
ellipse(622, 442, 34, 20, PINK, 0.4)
speckles(592, 478, 34, 20, 10, [SOIL_L, SOIL], 1.5, 3.5, 0.65)  # soil on cheek
# eyes: huge, pupils slammed sideways toward the pot - caught
for ex in (452, 574):
    ellipse(ex, 362, 46, 56, (255,255,255))
    ellipse(ex-17, 366, 30, 42, (52,140,66))
    ellipse(ex-17, 358, 24, 34, (96,186,92), 0.85)
    ellipse(ex-19, 368, 13, 26, (16,14,12))
    circle(ex-28, 342, 10, (255,255,255))
    circle(ex-8, 392, 5, (255,255,255), 0.9)
    curve([(ex-44,340),(ex-16,306),(ex+22,302),(ex+46,332)], 10, DARK, 0.92)
# worried brows, high and inner ends raised highest: pure pleading
curve([(412,290),(446,268),(486,258)], 8, ORANGE_D, 0.8)
curve([(618,290),(584,268),(544,258)], 8, ORANGE_D, 0.8)
polygon([(492,428),(538,428),(515,454)], (226,102,114))   # nose
ellipse(515, 436, 14, 6, (246,152,160), 0.8)
ellipse(515, 486, 17, 21, (120,44,44))               # small shocked O mouth
ellipse(515, 496, 11, 10, (232,120,130))
curve([(515,454),(515,466)], 6, DARK, 0.8)
for (x1,y1,x2,y2) in [(448,440,330,424),(446,466,326,474),(452,490,348,522),
                      (582,440,700,424),(584,466,704,474),(578,490,682,522)]:
    curve([(x1,y1),((x1+x2)/2,(y1+y2)/2+8),(x2,y2)], 5, (255,252,244), 0.9)  # drooping whiskers
# leaf + soil stuck on the head: the signature of the crime
ellipse(578, 232, 52, 16, ORANGE_D, 0.35, -0.2)
curve([(548,238),(560,204),(580,182)], 7, LEAF_D)
ellipse(612, 168, 52, 27, LEAF, 1.0, -0.55)
ellipse(612, 168, 39, 18, LEAF_L, 0.65, -0.55)
curve([(570,192),(612,168),(652,146)], 5, LEAF_D, 0.8)
speckles(540, 240, 44, 16, 14, [SOIL, SOIL_D, SOIL_L], 2, 4.5, 0.85)
# one flying sweat drop of pure guilt
polygon([(700,300),(722,348),(678,348)], (150,214,240))
circle(700, 352, 23, (150,214,240))
circle(692, 344, 7, (230,248,255))

# ---------- the stolen plant, hugged to the chest, root ball and all ----------
for (lx,ly,lr,sc) in [(532,530,-0.95,1.0),(606,500,-0.3,1.1),(692,522,0.6,0.95),
                       (508,600,-1.3,0.85),(722,592,1.1,0.85),(566,562,-0.55,0.9),
                       (662,568,0.3,0.9),(478,516,-1.25,0.8),(728,508,1.05,0.8)]:
    ellipse(lx,ly,56*sc,28*sc,LEAF,1.0,lr)
    ellipse(lx-6*sc,ly-6*sc,38*sc,17*sc,LEAF_L,0.55,lr)
    curve([(lx-50*sc*math.cos(lr),ly-50*sc*math.sin(lr)),
           (lx+50*sc*math.cos(lr),ly+50*sc*math.sin(lr))], 3.5, LEAF_D, 0.55)
curve([(606,500),(614,566)], 8, LEAF_D, 0.8)
curve([(532,530),(596,584)], 7, LEAF_D, 0.8)
curve([(692,522),(642,584)], 7, LEAF_D, 0.8)
ellipse(616, 618, 62, 50, SOIL_D)                    # root ball
ellipse(616, 604, 50, 38, SOIL, 0.95)
ellipse(600, 590, 32, 22, SOIL_L, 0.7)
speckles(616, 612, 52, 40, 34, [SOIL_L, SOIL_XL, (246,240,224)], 2, 5, 0.9)
for (rx,ry) in [(576,652),(604,664),(636,664),(660,650)]:   # dangling roots
    curve([(rx,ry-16),(rx-4,ry+8),(rx+3,ry+26)], 5, SOIL_XL, 0.85)
speckles(616, 700, 60, 26, 18, [SOIL, SOIL_D], 2, 4.5, 0.8)  # soil raining on belly
# front paws clamped over the loot
ellipse(540, 612, 44, 36, ORANGE, 1.0, 0.4)
ellipse(694, 600, 44, 36, ORANGE, 1.0, -0.4)
ellipse(532, 602, 30, 23, ORANGE_L, 0.6, 0.4)
ellipse(702, 590, 30, 23, ORANGE_L, 0.6, -0.4)
speckles(540, 618, 34, 26, 14, [SOIL, SOIL_D], 2, 4.5, 0.85)
speckles(694, 606, 34, 26, 14, [SOIL, SOIL_D], 2, 4.5, 0.85)
for (tx,ty) in [(516,596),(524,620),(716,584),(710,610)]:
    segment(tx,ty,tx+16,ty+10,5,ORANGE_D,0.7)

# falling soil crumbs + two drifting leaves, mid-escape
for (cx,cy,cr) in [(560,724,7),(648,742,6),(604,768,5),(700,706,5)]:
    circle(cx, cy, cr, SOIL, 0.9)
for (lx,ly,lr) in [(430,640,0.6)]:
    ellipse(lx,ly,30,15,LEAF,0.95,lr)
    ellipse(lx,ly,21,9,LEAF_L,0.55,lr)
    curve([(lx-26*math.cos(lr),ly-26*math.sin(lr)),
           (lx+26*math.cos(lr),ly+26*math.sin(lr))], 4, LEAF_D, 0.7)

# ---------- vignette + grain ----------
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x-512, y-512) / 724
        if d > 0.72:
            a = min(0.26, (d-0.72)*0.65)
            for xx in range(x, min(W, x+4)):
                blend(xx, y, (4,14,20), a)
speckles(512, 512, 500, 500, 500, [(255,246,226),(10,30,40)], 1, 2, 0.10)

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
