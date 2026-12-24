"""Draw the generated panel .kicad_pcb files (Edge.Cuts + F.SilkS) as they would be fabricated."""
import sys, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.patches import PathPatch
from matplotlib.transforms import Affine2D
from sexpr import parse, find, find1
out = sys.argv[1]; files = sys.argv[2:]
fig, axs = plt.subplots(len(files), 1, figsize=(7.4, 3.9 * len(files)))
for ax, f in zip(axs, files):
    t = parse(open(f).read())
    ax.set_facecolor("white")
    for e in t:
        if not isinstance(e, list): continue
        lay = find1(e, "layer"); lay = lay[1] if lay else ""
        col = "k" if lay == "Edge.Cuts" else "#444"
        if e[0] == "gr_line":
            s, en = find1(e, "start"), find1(e, "end")
            ax.plot([float(s[1]), float(en[1])], [-float(s[2]), -float(en[2])], c=col, lw=0.8)
        elif e[0] == "gr_arc":
            pts = [find1(e, k) for k in ("start", "mid", "end")]
            (x1, y1), (x2, y2), (x3, y3) = [(float(p[1]), -float(p[2])) for p in pts]
            ax.plot([x1, x2, x3], [y1, y2, y3], c=col, lw=0.8)
        elif e[0] == "gr_circle":
            c, en = find1(e, "center"), find1(e, "end")
            r = math.hypot(float(en[1]) - float(c[1]), float(en[2]) - float(c[2]))
            ax.add_patch(plt.Circle((float(c[1]), -float(c[2])), r, fill=False, ec=col, lw=0.8))
        elif e[0] == "gr_poly":
            pts = [(float(p[1]), -float(p[2])) for p in find1(e, "pts")[1:]]
            ax.add_patch(Polygon(pts, fc="#444"))
        elif e[0] == "gr_text":
            at = find1(e, "at"); size = float(find1(find1(find1(e, "effects"), "font"), "size")[1])
            tp = TextPath((0, 0), str(e[1]), size=size * 1.0, prop=FontProperties(family="DejaVu Sans", weight="bold"))
            bb = tp.get_extents()
            ax.add_patch(PathPatch(Affine2D().translate(-(bb.x0 + bb.x1) / 2, -(bb.y0 + bb.y1) / 2).translate(float(at[1]), -float(at[2])).transform_path(tp), fc="#444", ec="none"))
    title = find1(find1(t, "title_block"), "title")[1]
    ax.set_title(str(title) + " (as fabricated, outside view)", fontsize=9)
    ax.set_aspect("equal"); ax.set_xlim(98, 202); ax.set_ylim(-149, -97); ax.axis("off")
fig.tight_layout(); fig.savefig(out, dpi=130)
