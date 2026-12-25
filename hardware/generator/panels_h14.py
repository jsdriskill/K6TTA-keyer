"""Front and rear PCB end panels for the K6TTA keyer in the 97 x 40 extrusion (Pumay PB012 / YG-H14).

Geometry comes from gen_h14 (the same numbers that place the parts), so the holes follow the board.
Each panel is a 1.6 mm board: outline, holes and cut-outs on Edge.Cuts, white lettering on F.SilkS (the outside).
Order black solder mask with white silkscreen. No copper is needed.
Usage: python3 panels_h14.py OUTDIR      (H14_LEN = extrusion length, default 90)
"""
import os, sys, math
import gen_h14 as G
from gen import U, Str
from sexpr import dump

CX, CY = 150.0, 120.0          # page position of the panel centre
R_CORNER = 2.5                 # outline corner radius (the extrusion's outer corners, R2.5 on the drawing)
LIP = 6.0                      # front panel extends this far below the case: catches a shelf/rig edge, tilts the keyer ~4 deg
SCREW_D = 3.3                  # M3 clearance


def kx(px):
    return CX + px


def ky(py):
    return CY - py


def edge_line(a, b):
    return ["gr_line", ["start", a[0], a[1]], ["end", b[0], b[1]], ["layer", Str("Edge.Cuts")], ["width", 0.1], ["tstamp", U()]]


def edge_arc(start, mid, end):
    return ["gr_arc", ["start", start[0], start[1]], ["mid", mid[0], mid[1]], ["end", end[0], end[1]],
            ["layer", Str("Edge.Cuts")], ["width", 0.1], ["tstamp", U()]]


def circle(px, py, d, layer="Edge.Cuts", w=0.1):
    return ["gr_circle", ["center", kx(px), ky(py)], ["end", kx(px) + d / 2, ky(py)], ["layer", Str(layer)],
            ["width", w], ["fill", "none"], ["tstamp", U()]]


def rounded_rect(px, py, w, h, r):
    """closed outline centred on panel point (px, py)"""
    x1, x2, y1, y2 = kx(px - w / 2), kx(px + w / 2), ky(py + h / 2), ky(py - h / 2)
    out = [edge_line((x1 + r, y1), (x2 - r, y1)), edge_line((x2, y1 + r), (x2, y2 - r)),
           edge_line((x2 - r, y2), (x1 + r, y2)), edge_line((x1, y2 - r), (x1, y1 + r))]
    k = r * (1 - math.sqrt(0.5))
    out += [edge_arc((x2 - r, y1), (x2 - k, y1 + k), (x2, y1 + r)), edge_arc((x2, y2 - r), (x2 - k, y2 - k), (x2 - r, y2)),
            edge_arc((x1 + r, y2), (x1 + k, y2 - k), (x1, y2 - r)), edge_arc((x1, y1 + r), (x1 + k, y1 + k), (x1 + r, y1))]
    return out


def text(t, px, py, size=2.0, layer="F.SilkS", bold=False):
    th = 0.3 if bold else 0.22
    return ["gr_text", Str(t), ["at", kx(px), ky(py)], ["layer", Str(layer)], ["tstamp", U()],
            ["effects", ["font", ["size", size, size], ["thickness", th]]]]


def arrow(px, py, direction, size=2.4):
    """filled silkscreen arrow pointing left (-1) or right (+1)"""
    s = size
    pts = [(s / 2, 0), (0, s * 0.42), (0, s * 0.15), (-s / 2, s * 0.15), (-s / 2, -s * 0.15), (0, -s * 0.15), (0, -s * 0.42)]
    pts = [(px + direction * x, py + y) for x, y in pts]
    return ["gr_poly", ["pts"] + [["xy", kx(x), ky(y)] for x, y in pts], ["layer", Str("F.SilkS")], ["width", 0.1],
            ["fill", "solid"], ["tstamp", U()]]


def screws():
    return [circle(sx * G.SCREW_DX / 2, sy * G.SCREW_DY / 2, SCREW_D) for sx in (-1, 1) for sy in (-1, 1)]


# ------------------------------------------------------------------ feature lists (panel coordinates, mm)
def front_features():
    f = {}
    f["oled_window"] = (G.FX_OLED, G.F_Y - G.H_OLED_TOP - G.OLED_WIN_DZ, 24.0, 15.0)        # x, y, w, h
    f["buttons"] = [(x, G.F_Y - G.H_BTN, 4.2) for x in G.FX_BTN]                           # actuator 3.5
    f["encoder"] = (G.FX_ENC, G.F_Y - G.H_ENC, 7.4)                                         # M7 bushing
    return f


def rear_features():
    rx = lambda X: -(X - G.XC)
    f = {}
    f["jacks"] = [(name, rx(X), G.F_Y - G.H_JACK, 6.5) for name, X in (("KEY", G.X_KEY), ("RIG", G.X_RIG), ("PHONES", G.X_PHONES))]
    f["usb"] = (rx(G.X_USB), G.F_Y - G.H_USB, 10.0, 4.2)                                    # receptacle 8.94 x 3.2
    f["pot"] = (rx(G.X_POT), G.F_Y - G.H_POT, 6.8)                                          # 6 mm plastic shaft
    holes, pitch, d = [], 3.4, 1.8
    row = 0
    y = -15.6
    while y <= -5.0:
        off = pitch / 2 if row % 2 else 0
        x = -27.0 + off
        while x <= 27.0 + 1e-6:
            holes.append((x, y, d))
            x += pitch
        y += pitch * math.sqrt(3) / 2
        row += 1
    f["grille"] = holes
    return f


def front_panel():
    f = front_features()
    items = rounded_rect(0, -LIP / 2, G.BOX_W, G.BOX_H + LIP, R_CORNER) + screws()
    x, y, w, h = f["oled_window"]
    items += rounded_rect(x, y, w, h, 1.0)
    for i, (bx, by, d) in enumerate(f["buttons"]):
        items.append(circle(bx, by, d))
        items.append(text(str(i + 1), bx, by - 5.3, 2.2, bold=True))
    items.append(arrow(f["buttons"][0][0], f["buttons"][0][1] + 4.4, -1))   # above buttons 1 and 3
    items.append(arrow(f["buttons"][2][0], f["buttons"][2][1] + 4.4, 1))
    ex, ey, ed = f["encoder"]
    items.append(circle(ex, ey, ed))
    items.append(text("K6TTA", 21.0, -12.5, 3.2, bold=True))
    return items


def rear_panel():
    f = rear_features()
    items = rounded_rect(0, 0, G.BOX_W, G.BOX_H, R_CORNER) + screws()
    for name, x, y, d in f["jacks"]:
        items.append(circle(x, y, d))
        items.append(text(name, x, y + 5.6, 1.8, bold=True))
    x, y, w, h = f["usb"]
    items += rounded_rect(x, y, w, h, h / 2 - 0.01)
    items.append(text("USB", x, y + 4.0, 1.8, bold=True))
    px, py, pd = f["pot"]
    items.append(circle(px, py, pd))
    items.append(text("VOL", px, py + 5.6, 1.8, bold=True))
    for hx, hy, hd in f["grille"]:
        items.append(circle(hx, hy, hd))
    return items


def board_file(items, title):
    root = ["kicad_pcb", ["version", 20211014], ["generator", "pcbnew"], ["general", ["thickness", 1.6]],
            ["paper", Str("A4")], ["title_block", ["title", Str(title)], ["comment", 1, Str("1.6 mm, black mask, white silkscreen, no copper")]],
            G.gen.copy.deepcopy(G.gen.LAYERS), ["setup", ["pad_to_mask_clearance", 0]], ["net", 0, Str("")]] + items
    return dump(root) + "\n"


def project(name):
    return G.gen.project_file(name)


def main(out):
    for name, items, title in (("k6tta-h14-front-panel", front_panel(), "K6TTA keyer front panel (YG-H14)"),
                               ("k6tta-h14-rear-panel", rear_panel(), "K6TTA keyer rear panel (YG-H14)")):
        d = os.path.join(out, name)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, name + ".kicad_pcb"), "w").write(board_file(items, title))
        open(os.path.join(d, name + ".kicad_pro"), "w").write(project(name))
    return front_features(), rear_features()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/k6tta-h14")
    print("panels written")
