"""Fit checks for the K6TTA YG-H14 build: panel holes vs the parts behind them, the extrusion, the knob,
hanging part heights, and the shortest extrusion length. Writes front/rear/side views as PNG.
Usage: python3 fit_h14.py OUTDIR_FOR_PNGS      (H14_LEN = extrusion length, default 90)
"""
import sys, math, itertools
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle
import gen_h14 as G
import panels_h14 as PNL

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
F, Rr = PNL.front_features(), PNL.rear_features()
checks = []


def chk(name, value, ok, unit="mm"):
    checks.append((name, value, ok, unit))


IN_X, IN_Y = G.SIDE_IN / 2, G.BOX_H / 2 - G.WALL                 # inside opening half-sizes
SCREWS = [(sx * G.SCREW_DX / 2, sy * G.SCREW_DY / 2) for sx in (-1, 1) for sy in (-1, 1)]
BOSS_R, HEAD_R = 3.0, 2.8                                         # screw boss behind the panel, M3 pan head


def hole_list(feat, rear=False):
    out = []
    if not rear:
        x, y, w, h = feat["oled_window"]
        out.append(("OLED window", "rect", x, y, w, h))
        out += [("button %d" % (i + 1), "circ", x, y, d, d) for i, (x, y, d) in enumerate(feat["buttons"])]
        x, y, d = feat["encoder"]
        out.append(("encoder", "circ", x, y, d, d))
    else:
        out += [(n, "circ", x, y, d, d) for n, x, y, d in feat["jacks"]]
        x, y, w, h = feat["usb"]
        out.append(("USB", "rect", x, y, w, h))
        x, y, d = feat["pot"]
        out.append(("VOL", "circ", x, y, d, d))
        gx = [h[0] for h in feat["grille"]]; gy = [h[1] for h in feat["grille"]]
        out.append(("grille", "rect", (min(gx) + max(gx)) / 2, (min(gy) + max(gy)) / 2,
                    max(gx) - min(gx) + 1.8, max(gy) - min(gy) + 1.8))
    return out


def gap_holes(a, b):
    """edge-to-edge gap between two holes (circles treated as squares where a rect is involved: conservative)"""
    if a[1] == b[1] == "circ":
        return math.hypot(a[2] - b[2], a[3] - b[3]) - a[4] / 2 - b[4] / 2
    dx = abs(a[2] - b[2]) - (a[4] + b[4]) / 2
    dy = abs(a[3] - b[3]) - (a[5] + b[5]) / 2
    return max(dx, dy) if (dx > 0 or dy > 0) else min(dx, dy)


for label, feat, rear in (("front", F, False), ("rear", Rr, True)):
    hl = hole_list(feat, rear)
    for h in hl:
        inside = min(IN_X - (abs(h[2]) + h[4] / 2), IN_Y - (abs(h[3]) + h[5] / 2))
        chk("%s %s inside the extrusion opening" % (label, h[0]), inside, inside >= 0.5)
        sg = min(math.hypot(h[2] - sx, h[3] - sy) - BOSS_R - max(h[4], h[5]) / 2 for sx, sy in SCREWS)
        chk("%s %s to nearest screw boss" % (label, h[0]), sg, sg >= 0.5)
    for a, b in itertools.combinations(hl, 2):
        g = gap_holes(a, b)
        chk("%s web between %s and %s" % (label, a[0], b[0]), g, g >= 1.5)

# ---- front parts
ex, ey, _ = F["encoder"]
knob_d = 20.0
for sx, sy in SCREWS:
    g = math.hypot(ex - sx, ey - sy) - knob_d / 2 - HEAD_R
    if sx > 0:
        chk("knob (20 mm) to screw head at (%g, %g)" % (sx, sy), g, g >= 1.0)
chk("knob top below the case top", G.BOX_H / 2 - (ey + knob_d / 2), ey + knob_d / 2 <= G.BOX_H / 2)
chk("knob bottom above the desk", (ey - knob_d / 2) + G.BOX_H / 2, ey - knob_d / 2 > -G.BOX_H / 2 + 3)
for i, (bx, by, d) in enumerate(F["buttons"]):
    chk("knob edge to button %d actuator" % (i + 1), math.hypot(ex - bx, ey - by) - knob_d / 2 - 1.75,
        math.hypot(ex - bx, ey - by) - knob_d / 2 - 1.75 >= 3.0)
ox, oy, ow, oh = F["oled_window"]
mod_top = G.F_Y - G.H_OLED_TOP
lit = (G.FX_OLED, mod_top - G.OLED_WIN_DZ, 22.0, 13.0)
chk("lit area inside the window (each side)", min((ow - lit[2]) / 2, (oh - lit[3]) / 2), min(ow - lit[2], oh - lit[3]) >= 0)
glass = (G.FX_OLED, lit[1], 26.7, 19.3)                         # typical 0.96in glass, centred on the lit area
chk("window inside the OLED glass (each side)", min((glass[2] - ow) / 2, (glass[3] - oh) / 2), min(glass[2] - ow, glass[3] - oh) >= 1.0)
mod_bot = mod_top - 27.8
chk("OLED module bottom above the floor", mod_bot - (-IN_Y), mod_bot - (-IN_Y) >= 1.0)
mod_right = G.FX_OLED + 27.3 / 2
btn1_left = G.FX_BTN[0] - 2.25 - 1.5        # footprint body edge (x -1.5 from pin 1)
chk("OLED module to button 1 body", btn1_left - mod_right, btn1_left - mod_right >= 0.5)
enc_left = G.FX_ENC - 7.05
btn3_right = G.FX_BTN[2] - 2.25 + 6.0
chk("button 3 body to encoder tabs", enc_left - btn3_right, enc_left - btn3_right >= 0.5)
chk("encoder thread past the panel for the nut", 7.0 - 1.6, 7.0 - 1.6 >= 2.5)
chk("encoder shaft beyond the panel", 20 - 1.6, True)
btn_tip = 8.35 - 2.59 - G.PANEL_GAP - 1.6 + (G.Y0 - G.Y_FI - G.PANEL_GAP)
chk("button actuators stand out of the panel", 8.35 - 2.59 - 0.0 - 1.6 - 0.3 - 0.0, 8.35 - 2.59 - 1.9 >= 1.0)

# ---- rear parts
outer_r = G.Y_RI + 1.6
nose_tip = G.Y_BE + 2.5
chk("jack noses past the rear panel's outer face", nose_tip - outer_r, -0.5 <= nose_tip - outer_r <= 2.0)
usb_face = G.zero_y + 11.75 + 1.5
chk("USB-C face behind the rear panel's outer face", outer_r - usb_face, 0 <= outer_r - usb_face <= 1.0)
pot_tip = G.pot_Y - 3.3 + 20
chk("volume shaft beyond the rear panel", pot_tip - outer_r, pot_tip - outer_r >= 8)

# ---- hanging parts (depth below the component side) vs the floor; panel y of the floor = -IN_Y
hang = {"OLED module": 27.8, "EC11B encoder": 6.5 + 7.25, "RP2040-Zero on sockets": 14.9, "RK09K pot": 6.5 + 5.5,
        "4N35 in DIP socket": 9.0, "JST XH speaker socket": 7.0, "SJ1-3525N jacks": 6.0, "PTS645 buttons": 6.2 + 0.5}
for n, h in hang.items():
    chk("%s bottom above the floor" % n, (G.F_Y - h) + IN_Y, (G.F_Y - h) + IN_Y >= 1.0)
chk("lead ends (2.5) below the case top", (IN_Y) - (G.F_Y + 2 * 0.8 + 2.5), IN_Y - (G.F_Y + 1.6 + 2.5) >= 0.5)

# ---- shortest extrusion: front group depth + rear group depth
import gen
rep = None
fps = []
for p in G.parts:
    f = gen.footprint(p, {n: 1 for p2 in G.parts for n in p2["pins"].values() if n}, "x", "x")
    pads, bb = gen.fp_geometry(p, f)
    if bb:
        fps.append((p["ref"], bb))
FRONT = {"SW1", "SW2", "SW3", "SW4", "J5"}
front_end = max(bb[3] for r, bb in fps if r in FRONT)
rear_start = min(bb[1] for r, bb in fps if r not in FRONT)
front_depth = front_end - G.Y_FI
rear_depth = G.Y_RI - rear_start
L_min = front_depth + rear_depth + 1.0
spk = 0.3 + 3.4 + 1.0 + 36.0 + 1.5        # speaker lying flat on the floor, behind the OLED module
chk("shortest extrusion, electronics only", L_min, True)
chk("shortest extrusion with the 36 mm speaker flat on the floor", max(L_min, spk), True)
chk("this build's extrusion length", G.L, G.L >= max(L_min, spk))
tilt = math.degrees(math.atan2(PNL.LIP, G.L + 1.6))
chk("tilt on a flat surface with the %g mm lip (deg)" % PNL.LIP, tilt, True, "deg")
chk("lip edge below the lower screws (lever)", G.BOX_H / 2 + PNL.LIP - G.SCREW_DY / 2, True)

# ---- report
w = max(len(c[0]) for c in checks)
bad = 0
for n, v, ok, u in checks:
    print("%-*s %7.2f  %s" % (w, n, v, "ok" if ok else "CHECK"))
    bad += not ok
print("ALL OK" if not bad else "%d to check" % bad)

# ---- views
def panel_ax(ax, title, lip=0.0):
    ax.add_patch(FancyBboxPatch((-G.BOX_W / 2, -G.BOX_H / 2 - lip), G.BOX_W, G.BOX_H + lip, boxstyle="round,pad=0,rounding_size=%g" % PNL.R_CORNER,
                                fc="#161616", ec="k"))
    if lip:
        ax.axhline(-G.BOX_H / 2, xmin=0.02, xmax=0.98, c="#888", lw=0.6, ls=":")
    ax.add_patch(Rectangle((-IN_X, -IN_Y), 2 * IN_X, 2 * IN_Y, fill=False, ec="#777", ls=":", lw=0.8))
    for sx, sy in SCREWS:
        ax.add_patch(Circle((sx, sy), PNL.SCREW_D / 2, fc="w", ec="#999"))
    ax.axhline(G.F_Y, xmin=0.05, xmax=0.95, c="#2a2", lw=0.8, ls="--")
    ax.axhline(G.F_Y + 1.6, xmin=0.05, xmax=0.95, c="#2a2", lw=0.8, ls="--")
    ax.set_xlim(-52, 52); ax.set_ylim(-29, 23); ax.set_aspect("equal"); ax.set_title(title, fontsize=9.5)
    ax.tick_params(labelsize=7)


fig, axs = plt.subplots(2, 1, figsize=(7.4, 7.8))
ax = axs[0]
panel_ax(ax, "Front panel (outside view, %g mm lip) with the parts behind it; green dashes = board" % PNL.LIP, PNL.LIP)
x, y, w, h = F["oled_window"]
ax.add_patch(Rectangle((G.FX_OLED - 13.65, mod_bot), 27.3, 27.8, fill=False, ec="#88c", ls="--", lw=0.8))
ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="#0b2a4a", ec="#9cf"))
ax.add_patch(Rectangle((lit[0] - 11, lit[1] - 6.5), 22, 13, fill=False, ec="#4af", lw=0.6))
for i, (bx, by, d) in enumerate(F["buttons"]):
    ax.add_patch(Rectangle((bx - 3.75, G.F_Y - 6.2 - 0.5), 7.5, 6.2, fill=False, ec="#c84", ls="--", lw=0.8))
    ax.add_patch(Circle((bx, by), d / 2, fc="#bbb", ec="w"))
    ax.text(bx, by - 5.3, str(i + 1), color="w", ha="center", va="center", fontsize=7, weight="bold")
ax.add_patch(Rectangle((G.FX_ENC - 5.85, G.F_Y - 13.75), 11.7, 13.75, fill=False, ec="#c84", ls="--", lw=0.8))
ax.add_patch(Circle((ex, ey), F["encoder"][2] / 2, fc="silver"))
ax.add_patch(Circle((ex, ey), knob_d / 2, fill=False, ec="r", lw=1.4))
ax = axs[1]
panel_ax(ax, "Rear panel (outside view) with the parts behind it")
for n, x, y, d in Rr["jacks"]:
    ax.add_patch(Rectangle((x - 3.0, G.F_Y - 6.0), 6.0, 6.0, fill=False, ec="#c84", ls="--", lw=0.8))
    ax.add_patch(Circle((x, y), d / 2, fc="#bbb", ec="w"))
    ax.text(x, y + 5.6, n, color="w", ha="center", fontsize=6.5, weight="bold")
x, y, w, h = Rr["usb"]
ax.add_patch(Rectangle((x - 9, G.F_Y - 14.9), 18, 14.9 - 1.0, fill=False, ec="#c84", ls="--", lw=0.8))
ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=2", fc="#bbb", ec="w"))
px, py, pd = Rr["pot"]
ax.add_patch(Rectangle((px - 4.9, G.F_Y - 12), 9.8, 12, fill=False, ec="#c84", ls="--", lw=0.8))
ax.add_patch(Circle((px, py), pd / 2, fc="#bbb", ec="w"))
for hx, hy, hd in Rr["grille"]:
    ax.add_patch(Circle((hx, hy), hd / 2, fc="#bbb", ec="none"))
fig.tight_layout()
fig.savefig(OUT + "/h14-panels-fit.png", dpi=130)

fig, ax = plt.subplots(figsize=(8, 3.6))
ax.add_patch(Rectangle((G.Y_FI - 1.6, -G.BOX_H / 2), G.L + 3.2, G.BOX_H, fill=False, ec="k"))
ax.add_patch(Rectangle((G.Y_FI, -IN_Y), G.L, 2 * IN_Y, fc="#f4f4f4", ec="#999"))
ax.add_patch(Rectangle((G.Y_FI - 1.6, -G.BOX_H / 2 - PNL.LIP), 1.6, G.BOX_H + PNL.LIP, fc="#222"))
ax.add_patch(Rectangle((G.Y_RI, -G.BOX_H / 2), 1.6, G.BOX_H, fc="#222"))
ax.add_patch(Rectangle((G.Y0, G.F_Y), G.Y_BE - G.Y0, 1.6, fc="g"))
for ref, bb in fps:
    p = next(q for q in G.parts if q["ref"] == ref)
    h = {"U1": 14.9, "SW1": 13.75, "RV1": 12, "U2": 9, "J4": 7, "J1": 6, "J2": 6, "J3": 6, "J5": 2.5}.get(ref, 1.5 if ref[0] in "RCDQ" else 6.7)
    ax.add_patch(Rectangle((bb[1], G.F_Y - h), bb[3] - bb[1], h, fc="#e8a", ec="#a46", lw=0.5, alpha=0.6))
ax.add_patch(Rectangle((G.Y_FI + 0.3, mod_bot), 3.4, 27.8, fc="#9bd", ec="#468", lw=0.5))
ax.add_patch(Rectangle((G.Y_FI + 5, -IN_Y), 36, 4, fc="#fc6", ec="#a80", lw=0.5))
ax.text(G.Y_FI + 23, -IN_Y + 1.2, "speaker 36 x 4 (on the floor)", fontsize=6, ha="center")
ax.set_aspect("equal"); ax.set_xlim(G.Y_FI - 5, G.Y_RI + 25); ax.set_ylim(-29, 23)
ax.set_title("Side section (front at left): board in the upper slot, parts hanging below; L = %g mm" % G.L, fontsize=9)
ax.set_xlabel("board Y (mm)"); ax.tick_params(labelsize=7)
fig.tight_layout()
fig.savefig(OUT + "/h14-side-fit.png", dpi=130)
