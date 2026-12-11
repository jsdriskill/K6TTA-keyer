"""Python mirror of k6tta-enclosure.scad for fit checks and previews: python3 fit_check.py out.png (keep its numbers in step with the .scad)."""
import numpy as np, math, sys
from scipy.spatial import ConvexHull
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

R, Rb, wall, floor_t, D = 8, 4, 2.5, 4, 74
W_front, H_front, W_rear, H_rear, Y_taper = 88, 70, 76, 48, 18
lip_drop, lip_t = 6.35, 2.5
gap_front, pcb_t, hdr_spacer, standoff, fb_drop = 6.4, 1.6, 2.3, 5, 1.5
jack_z, wheel_z, usb_z = 3.4, 1.5, 13.1
spk_d, spk_h, spk_y = 36, 4, 44
slope = (H_front - H_rear) / ((D - R) - R)
tilt = math.atan(slope)
top_z = lambda y: H_front - slope * (y - R)
fb_front = wall + gap_front; fb_back = fb_front + pcb_t; mb_front = fb_back + hdr_spacer
mb_bot = floor_t + standoff; mb_top = mb_bot + pcb_t
fb_bot = mb_bot - fb_drop; fb_top = fb_bot + 54
fbx = lambda x: x - 138; fbz = lambda y: fb_top - (y - 100)
mbx = lambda x: x - 132; mby = lambda y: mb_front + (156 - y)

def sphere_pts(c, r, n=14):
    if r <= 0.011:
        return [np.array(c)]
    out = []
    for i in range(n + 1):
        th = math.pi * i / n
        for j in range(2 * n):
            ph = 2 * math.pi * j / (2 * n)
            out.append(np.array(c) + r * np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)]))
    return out

class Union:
    """union of convex hulls (the model is hull(front, taper) + hull(taper, rear))"""
    def __init__(self, hulls): self.hulls = hulls
    @property
    def points(self): return np.vstack([h.points for h in self.hulls])

def body_hull(inset):
    secs = [(R, Rb, W_front, H_front), (Y_taper, Y_taper, W_rear, top_z(Y_taper)), (D - R, D - Rb, W_rear, H_rear)]
    def pts_for(ss, square):
        pts = []
        for yt, yb, w, h in ss:
            for sx in (-1, 1):
                pts += sphere_pts((sx * (w / 2 - R), yt, h - R), max(R - inset, 0.01))
                pts += sphere_pts((sx * (w / 2 - Rb), yb, Rb), max(Rb - inset, 0.01))
        if square:
            for x in (-(W_front / 2 - Rb), W_front / 2 - Rb):
                for y in (0, lip_t):
                    for z in (0, Rb):
                        pts.append(np.array([x, y, z]))
        return ConvexHull(np.array(pts))
    return Union([pts_for(secs[:2], inset == 0), pts_for(secs[1:], False)])

outer, inner = body_hull(0), body_hull(wall)

def depth(u, p):
    """distance inside the union (positive = inside)"""
    return max(-np.max(h.equations[:, :3] @ np.asarray(p) + h.equations[:, 3]) for h in u.hulls)

def box(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]

checks = []
def need_inside(name, pts, margin=0.4):
    m = min(depth(inner, p) for p in pts)
    checks.append((name, m, m >= margin))

need_inside("front board", box(-38, 38, fb_front, fb_back, fb_bot, fb_top))
need_inside("OLED module, glass 7.0 in front (pocket 1.0)", box(fbx(106), fbx(133.3), fb_front - 7.0 + 1.0, fb_front, fbz(128.8), fbz(101)))
need_inside("main board", box(-32, 32, mb_front, mb_front + 56, mb_bot, mb_top))
need_inside("RP2040-Zero + USB-C on sockets (top 14.9)", box(mbx(119), mbx(137), mby(123.5), mby(100) + 1.5, mb_top, mb_top + 14.9), margin=0.2)
need_inside("4N35 in socket", box(mbx(137), mbx(149), mby(110), mby(102), mb_top, mb_top + 9))
need_inside("J5 right-angle socket", box(-11, 11, mb_front, mb_front + 8.6, mb_top, mb_top + 5.2))
need_inside("main-board jacks body", box(-32, 32, mby(146), mby(127), mb_top, mb_top + 6))

# speaker ring lowest point (ring OD/2 = 20.2, ring height spk_h + 1.2 below the top wall)
lift = R * (1 / math.cos(tilt) - 1)
n = np.array([0, math.sin(tilt), math.cos(tilt)])
origin = np.array([0, spk_y, top_z(spk_y) + lift])
u = np.array([0, math.cos(tilt), -math.sin(tilt)])   # local y axis in world
ring_low = []
for a in np.linspace(0, 2 * math.pi, 72, endpoint=False):
    for rr in (spk_d / 2 + 2.2,):
        p = origin + rr * (math.cos(a) * np.array([1, 0, 0]) + math.sin(a) * u) - (wall + spk_h + 1.2) * n
        ring_low.append(p)
ring_low = np.array(ring_low)
checks.append(("speaker ring clears RP2040 module top (mm)", ring_low[:, 2].min() - (mb_top + 14.9), ring_low[:, 2].min() - (mb_top + 14.9) > 3))
checks.append(("speaker ring inside cover", min(depth(inner, p) for p in ring_low), min(depth(inner, p) for p in ring_low) > -0.01))
checks.append(("speaker ring behind front board (Y gap)", ring_low[:, 1].min() - fb_back, ring_low[:, 1].min() - fb_back > 1))

# jack recess: outer wall to jack nose
def outer_x(y, z, side):
    lo, hi = 0, 60
    for _ in range(50):
        mid = (lo + hi) / 2
        if depth(outer, (side * mid, y, z)) > 0: lo = mid
        else: hi = mid
    return lo
for name, side, y, edge in [("PHONES jack recess (outer wall to nose)", -1, mby(133), -mbx(100)), ("KEY jack recess", 1, mby(140), mbx(162.6))]:
    r = outer_x(y, mb_top + jack_z, side) - (edge + 2.5)
    checks.append((name, r, 0 < r < 6))
rig_recess = D - (mb_front + 56 + 2.5)
checks.append(("RIG jack recess", rig_recess, 0 < rig_recess < 4))
checks.append(("thumbwheel edge to outer wall", outer_x(mby(148), mb_top + wheel_z, -1) - 34.0, True))
usb_face = mb_front + 56 + 1.5
checks.append(("USB-C face behind rear outer surface", D - usb_face, 0 < D - usb_face < 5))
# front panel stack (distances from the front board face)
checks.append(("encoder shoulder to panel inner face", gap_front - 6.38, -0.05 <= gap_front - 6.38 <= 0.3))
thr = 6.38 + 7 - (gap_front + wall)
checks.append(("encoder thread past panel for the nut", thr, thr >= 2.5))
spare = 26.6 - (gap_front + wall) - 14
checks.append(("shaft left over behind a 14 mm deep knob", spare, spare >= 1))
ez = fbz(115); kr = 25.5 / 2
checks.append(("knob top below front top-edge rounding start", (H_front - R) - (ez + kr), (ez + kr) <= H_front - R))
dz = math.sqrt(kr**2 - (fbx(161) - fbx(153))**2)
checks.append(("knob edge above button 3 label top", (ez - dz) - (fbz(139) + 10.5 + 2.5), (ez - dz) - (fbz(139) + 10.5 + 2.5) > 0.5))
checks.append(("front board bottom above floor (mm)", fb_bot - floor_t, fb_bot - floor_t > 1.5))

print("dims: outer W %.1f-%.1f  D %.1f  H front %.1f rear %.1f  lip to %.2f  top tilt %.1f deg" %
      (W_front, W_rear, D, H_front, H_rear, -lip_drop, math.degrees(tilt)))
print("front board Z %.2f..%.2f, main board Z %.2f..%.2f, main front edge Y %.2f" % (fb_bot, fb_top, mb_bot, mb_top, mb_front))
ok = True
for name, val, good in checks:
    print("%-48s %7.2f  %s" % (name, val, "ok" if good else "CHECK"))
    ok &= bool(good)

# ---------------------------------------------------------------- preview
fig = plt.figure(figsize=(13, 6.5))
for k, (el, az, title) in enumerate([(18, -55, "front-left"), (22, 125, "rear-right")]):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d")
    tri = np.vstack([h.points[h.simplices] for h in outer.hulls])
    cy = tri[:, :, 1].mean(1); cz = tri[:, :, 2].mean(1)
    isA = (cy < wall + 0.3) | (cy > D - wall - 0.3) | (cz < floor_t)
    cols = np.where(isA[:, None], np.array([[0.93, 0.93, 0.95, 1]]), np.array([[0.25, 0.62, 0.86, 0.75]]))
    ax.add_collection3d(Poly3DCollection(tri, facecolors=cols, edgecolors="none"))
    # lip
    lx = W_front / 2 - Rb
    ax.add_collection3d(Poly3DCollection([[(-lx, 0, 0), (lx, 0, 0), (lx, 0, -lip_drop), (-lx, 0, -lip_drop)]],
                                         facecolors=[(0.93, 0.93, 0.95)], edgecolors="gray"))
    # front panel features (drawn on the face)
    def circ(x, z, d, y=-0.05, c="k"):
        t = np.linspace(0, 2 * np.pi, 40)
        ax.plot(x + d / 2 * np.cos(t), np.full_like(t, y), z + d / 2 * np.sin(t), c=c, lw=1)
    if k == 0:
        for bx in (115, 138, 161):
            circ(fbx(bx), fbz(139), 13.0)
            ax.text(fbx(bx), -0.1, fbz(139) + 10.5, str((bx - 115) // 23 + 1), ha="center", fontsize=8)
        ax.text(fbx(115), -0.1, fbz(139) - 10.5, "<-", ha="center", fontsize=8)
        ax.text(fbx(161), -0.1, fbz(139) - 10.5, "->", ha="center", fontsize=8)
        circ(fbx(153), fbz(115), 7.4)
        ox, oz = fbx(119.65), fbz(113.7)
        ax.plot([ox - 11.5, ox + 11.5, ox + 11.5, ox - 11.5, ox - 11.5], [-0.05] * 5, [oz - 7, oz - 7, oz + 7, oz + 7, oz - 7], c="k")
        # left side: phones jack + thumbwheel
        yy = mby(133); t = np.linspace(0, 2 * np.pi, 40)
        ax.plot(np.full_like(t, -38.1), yy + 5.5 * np.cos(t), mb_top + jack_z + 5.5 * np.sin(t), c="k")
        ax.plot(np.full_like(t[:21], -38.1), mby(148) + 7.5 * np.cos(t[:21]), np.full_like(t[:21], mb_top + wheel_z), c="k")
    else:
        t = np.linspace(0, 2 * np.pi, 40)
        ax.plot(mbx(157) + 5.5 * np.cos(t), np.full_like(t, D + 0.05), mb_top + jack_z + 5.5 * np.sin(t), c="k")
        ux, uz = mbx(128), mb_top + usb_z
        ax.plot([ux - 6.5, ux + 6.5, ux + 6.5, ux - 6.5, ux - 6.5], [D + 0.05] * 5, [uz - 3.75, uz - 3.75, uz + 3.75, uz + 3.75, uz - 3.75], c="k")
        yy = mby(140)
        ax.plot(np.full_like(t, 38.1), yy + 5.5 * np.cos(t), mb_top + jack_z + 5.5 * np.sin(t), c="k")
    # grille
    for i in range(-6, 7):
        for j in range(-6, 7):
            x = i * 3.6 + (j % 2) * 1.8; y = j * 3.6 * math.sin(math.radians(60))
            if math.hypot(x, y) <= 14:
                p = origin + x * np.array([1, 0, 0]) + y * u + 0.05 * n
                ax.scatter(*p, s=2, c="k")
    ax.set_xlim(-50, 50); ax.set_ylim(-12, 88); ax.set_zlim(-10, 75)
    ax.set_box_aspect((100, 100, 85)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(title)
fig.suptitle("K6TTA keyer enclosure (white = base: front, floor, rear;  blue = cover: top, sides)")
fig.tight_layout()
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "/tmp/encl.png", dpi=110)

# side section
fig, ax = plt.subplots(figsize=(8, 6))
def section_outline(h):
    pts = []
    for zz in np.linspace(-1, 75, 400):
        for yy in np.linspace(-1, 76, 400)[::1]:
            pass
    return pts
ys = np.linspace(-1, 76, 300); zs = np.linspace(-8, 74, 300)
Y, Z = np.meshgrid(ys, zs)
P = np.stack([np.zeros_like(Y), Y, Z], -1).reshape(-1, 3)
dout = np.max([-np.max(P @ h.equations[:, :3].T + h.equations[:, 3], axis=1) for h in outer.hulls], axis=0).reshape(Y.shape)
din = np.max([-np.max(P @ h.equations[:, :3].T + h.equations[:, 3], axis=1) for h in inner.hulls], axis=0).reshape(Y.shape)
ax.contourf(Y, Z, ((dout > 0) & (din < 0)).astype(float), levels=[0.5, 1.5], colors=["#9cc"])
ax.add_patch(plt.Rectangle((0, -lip_drop), lip_t, lip_drop, color="#9cc"))
ax.add_patch(plt.Rectangle((fb_front, fb_bot), pcb_t, 54, color="green"))
ax.add_patch(plt.Rectangle((mb_front, mb_bot), 56, pcb_t, color="green"))
ax.add_patch(plt.Rectangle((mby(123.5), mb_top + 11), 23.5, 1, color="gray"))
ax.add_patch(plt.Rectangle((mby(123.5), mb_top), 23.5, 11, fill=False, ec="gray"))
ax.plot(ring_low[:, 1], ring_low[:, 2], ".", ms=1, c="r")
ax.plot([-10, 90], [0, 0], "k--", lw=0.5)
ax.set_aspect("equal"); ax.set_title("Section at X=0 (front at left): boards in green, speaker ring in red")
ax.set_xlabel("Y (mm)"); ax.set_ylabel("Z (mm)")
fig.tight_layout(); fig.savefig((sys.argv[1] if len(sys.argv) > 1 else "/tmp/encl.png").replace(".png", "-section.png"), dpi=110)
print("ALL OK" if ok else "SOME CHECKS NEED ATTENTION")
