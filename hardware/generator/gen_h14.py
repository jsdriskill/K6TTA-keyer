"""K6TTA keyer, single board for the 97 x 40 mm extrusion (Foshan Pumay PB012 97x40, sold as YG-H14), length L.

The board slides into the UPPER pair of slots with its component side (F.Cu) facing DOWN, so every part hangs
below it. All front controls sit on the front edge, all connectors on the rear edge; the end panels are PCBs
(see panels_h14.py). Board coordinates: KiCad X 100 at the left as seen from the front once installed,
Y 100 = front edge, Y grows toward the rear.

Mapping to the panels (viewed from outside):
  front panel x = X - XC          rear panel x = -(X - XC)
  panel y = F_Y - h               (h = height of a feature above the board's component side)
with panel (0, 0) at the centre of the 97 x 40 outline.

Usage: python3 gen_h14.py OUTDIR [LENGTH_MM]   (or set H14_LEN)      (KICAD_LIB_DIR must point at symbols/ + footprints/)
"""
import os, sys, math

# ----------------------------------------------------------------- box and board geometry (mm)
BOX_W, BOX_H = 97.0, 40.0
WALL = 2.0                    # top and bottom walls (36 mm inside height)
# Profile from the vendor's drawing (Pumay PB012,97,40): two identical 20 mm half-shells. In each half the
# PCB slot is 2.0 wide, 6.0-8.0 mm in from that half's outer face, and the slot bottoms are 93 apart.
# Below and above the slot the side walls' inner faces are 87 apart (5.0 in from the outside), and an M3
# screw channel runs along each corner, centre 3.75 from both outer faces (89.5 x 32.5 end-panel screws).
SLOT_C = BOX_H / 2 - 7.0      # slot centre above the box centre (13.0)
SLOT_BOTTOMS = 93.0           # distance between the bottoms of the two slots
SIDE_IN = 87.0                # distance between the side walls' inner faces
SCREW_DX, SCREW_DY = 89.5, 32.5
PCB_T = 1.6
BOARD_W = 92.4                # 0.3 mm clearance each side in the slots; edges run 2.7 mm into the slots
SLOT_STRIP = (BOARD_W - SIDE_IN) / 2   # width of each edge strip that is inside a slot
PANEL_GAP = 0.3               # board end to end-panel inner face
if __name__ == "__main__" and len(sys.argv) > 2:
    os.environ["H14_LEN"] = sys.argv[2]
L = float(os.environ.get("H14_LEN", "45"))   # extrusion length

XC, Y0 = 143.3, 100.0      # board centre line (parts are placed in absolute X around it)
X0 = XC - BOARD_W / 2
Y_FI = Y0 - PANEL_GAP         # front panel inner face
Y_RI = Y_FI + L               # rear panel inner face
Y_BE = Y_RI - PANEL_GAP       # board rear edge
F_Y = SLOT_C - PCB_T / 2   # component side of the board, panel coordinates (board centred in the slot)

# heights of features below the board (above its component side), from datasheets / measurements
H_ENC = 6.5          # Alps EC11B: shaft centre above PCB
H_BTN = 4.05         # C&K PTS645Vx83: actuator centre above PCB
H_POT = 6.5          # Alps RK09K horizontal (H = 6.5)
H_JACK = 3.4         # Same Sky SJ1-3525N, measured on the populated board
H_USB = 13.1         # RP2040-Zero on 8.5 mm sockets, measured
H_OLED_TOP = 0.02    # OLED module top edge: right-angle header pin 1.27 above PCB, holes ~1.25 below module top
OLED_WIN_DZ = 12.7   # lit area centre below the module top edge (measured)

# panel layout (front panel x positions)
FX_OLED, FX_BTN, FX_ENC = -26.0, (-7.0, 3.0, 13.0), 31.0
# rear (board X positions)
X_KEY, X_RIG, X_USB, X_PHONES, X_POT = 108.0, 121.5, XC, 163.0, 177.6

os.environ.setdefault("KICAD_LIB_DIR", "/home/claude/kicadlib/root")
_argv = sys.argv
sys.argv = sys.argv[:2]
import gen
sys.argv = _argv
from gen import P, R, C, LC, GND, V5, V33, zero


# ----------------------------------------------------------------- custom footprints
def _hdr(name, descr):
    return ('(footprint "%s" (version 20211014) (generator pcbnew)\n  (layer "F.Cu")\n  (descr "%s")\n'
            '  (attr through_hole)\n' % (name, descr))


def _ln(a, b, c, d, layer, w=0.1):
    return '  (fp_line (start %g %g) (end %g %g) (layer "%s") (width %g))\n' % (a, b, c, d, layer, w)


def _box(a, b, c, d, layer, w=0.1):
    return _ln(a, b, c, b, layer, w) + _ln(c, b, c, d, layer, w) + _ln(c, d, a, d, layer, w) + _ln(a, d, a, b, layer, w)


def _txt(kind, t, x, y, layer):
    return '  (fp_text %s "%s" (at %g %g) (layer "%s")\n    (effects (font (size 1 1) (thickness 0.15))))\n' % (kind, t, x, y, layer)


def ec11b_footprint():
    """Alps EC11B horizontal encoder with push switch (EC11B15242AE), from the Alps EC11 catalogue drawing No. 2.
    Origin = shaft axis at the mounting surface (bushing shoulder); the body extends toward +Y, the shaft toward -Y.
    Terminals A C B in a row 3.8 behind the mounting surface (B at -X), switch D E 2.5 further back (E behind B),
    mounting tabs: 1.8 x 2.1 slots, 13.5 overall, 5.0 behind the mounting surface. Shaft centre 6.5 above the PCB."""
    s = _hdr("Alps_EC11B_Switch_Horizontal", "Alps EC11B horizontal rotary encoder with push switch (EC11B15242AE). "
             "Origin: shaft axis at the mounting surface. Shaft centre 6.5 mm above the PCB, M7x0.75 bushing 7 mm, shaft 20 mm.")
    s += _txt("reference", "REF**", 0, 9, "F.SilkS") + _txt("value", "EC11B", 0, 3, "F.Fab")
    s += _box(-5.85, 0, 5.85, 6.7, "F.Fab") + _box(-3.5, -7, 3.5, 0, "F.Fab") + _box(-3, -20, 3, -7, "F.Fab")
    s += _box(-5.95, 0.1, 5.95, 6.8, "F.SilkS", 0.12)
    s += _box(-7.3, -0.5, 7.3, 7.4, "F.CrtYd", 0.05)
    for name, x, y in (("B", -2.5, 3.8), ("C", 0, 3.8), ("A", 2.5, 3.8), ("S2", -2.5, 6.3), ("S1", 2.5, 6.3)):
        s += '  (pad "%s" thru_hole circle (at %g %g) (size 1.8 1.8) (drill 1) (layers *.Cu *.Mask))\n' % (name, x, y)
    for x in (-5.85, 5.85):
        s += '  (pad "" thru_hole oval (at %g 5) (size 2.6 2.9) (drill oval 1.8 2.1) (layers *.Cu *.Mask))\n' % x
    return s + ")\n"


def sj1_3525n_footprint():
    """Same Sky SJ1-3525N 3.5 mm stereo jack, horizontal. Pads copied from KiCad's Jack_3.5mm_CUI_SJ1-3525N_Horizontal
    as used on the v0.1 main board; the nose (toward +Y) is drawn to 7.0, i.e. 2.5 mm past the board edge as measured."""
    s = _hdr("Jack_3.5mm_CUI_SJ1-3525N_Horizontal", "TRS 3.5mm, horizontal, through-hole, https://www.cuidevices.com/product/resource/pdf/sj1-352xn.pdf")
    s += _txt("reference", "REF**", 0, -9, "F.SilkS") + _txt("value", "SJ1-3525N", 0, -2.5, "F.Fab")
    s += _box(-6, -7.7, 6, 4.5, "F.Fab") + _box(-3, 4.5, 3, 7.0, "F.Fab") + _box(-6.1, -7.8, 6.1, 4.6, "F.SilkS", 0.12)
    s += _box(-6.25, -7.95, 6.25, 4.75, "F.CrtYd", 0.05)
    for x, y in ((-5, 0), (-5, 2.5), (0, -5), (5, 0), (5, 2.5)):
        s += '  (pad "" np_thru_hole circle (at %g %g) (size 1.2 1.2) (drill 1.2) (layers *.Cu *.Mask))\n' % (x, y)
    for name, x, y in (("R", -5, -5), ("RN", -2.5, -5), ("T", 5, -5), ("TN", 2.5, -5)):
        s += '  (pad "%s" thru_hole oval (at %g %g) (size 1.2 2.2) (drill oval 0.4 1.4) (layers *.Cu *.Mask))\n' % (name, x, y)
    s += '  (pad "S" thru_hole oval (at 0 0) (size 2.2 1.2) (drill oval 1.4 0.4) (layers *.Cu *.Mask))\n'
    return s + ")\n"


def rk09k_symbol(name="RK09K"):
    s = gen.customlib._sym_head(name, "RV", "10k", "Potentiometer_THT:Potentiometer_Alps_RK09K_Single_Horizontal",
                                "Alps RK09K 9 mm potentiometer: pins 1, 3 = ends, 2 = wiper")
    s += ('    (symbol "%s_0_1"\n      (rectangle (start -5.08 5.08) (end 5.08 -5.08) (stroke (width 0.254) (type default) (color 0 0 0 0)) (fill (type background)))\n    )\n' % name)
    s += '    (symbol "%s_1_1"\n' % name
    for i, nm in enumerate(("END1", "WIPER", "END3")):
        s += gen.customlib._sym_pin(str(i + 1), nm, -7.62, 2.54 - 2.54 * i, 0)
    return s + "    )\n  )\n"


gen.CUSTOM_FP.update({"Alps_EC11B_Switch_Horizontal": ec11b_footprint,
                      "Jack_3.5mm_CUI_SJ1-3525N_Horizontal": sj1_3525n_footprint})
_old_symlib = gen.customlib.symbol_lib
gen.customlib.symbol_lib = lambda: _old_symlib()[:-2] + rk09k_symbol() + ")\n"
JACK = "K6TTA:Jack_3.5mm_CUI_SJ1-3525N_Horizontal"

# ----------------------------------------------------------------- placement
# front edge: encoder (mounting surface on the front panel), buttons (body 0.3 behind the panel), OLED header
enc_x = XC + FX_ENC
btn_x = [XC + x - 2.25 for x in FX_BTN]         # footprint origin = pin 1; actuator 2.25 to its right
oled_x = XC + FX_OLED - 3 * 2.54 / 2             # header pin 1 (GND) at the left
OLED_HDR_Y = 107.94                              # header pins 1..4; pins point forward (rot 90)
btn_y = Y0 + 2.59                                # body front on the board edge

# rear edge
zero_y = Y_RI - 11.75 - 0.4                      # module edge 0.4 in front of the rear panel; USB-C sticks 1.1 into it
jack_y = Y_BE + 2.5 - 7.0                        # nose 2.5 past the board edge (measured)
pot_X, pot_Y = X_POT - 2.5, Y_RI - 3.5           # rot 270: shaft axis = X + 2.5, body front (local x 3.5) on the panel
R_ = Y_RI                                        # rear-anchored helpers
dip_x, dip_y = 120.0, R_ - 23.2                  # 4N35 pin 1

parts = [
    P("U1", "K6TTA:RP2040-Zero", "RP2040-Zero", "K6TTA:RP2040-Zero_Socketed", (XC, zero_y, 180), zero,
      assembly="hand", note="Waveshare RP2040-Zero on 2.54 mm female headers (8.5 mm), USB-C at the rear panel"),
    # paddle
    P("J1", "Connector:AudioJack3_SwitchTR", "KEY (paddle)", JACK, (X_KEY, jack_y, 0),
      {"T": "DIT", "R": "DAH", "S": GND, "TN": None, "RN": None}, mfr="Same Sky SJ1-3525N", assembly="hand"),
    R("R1", "680", (104.0, R_ - 21.0, 90), "DIT", V33),
    C("C1", "1n", (106.5, R_ - 21.0, 90), "DIT", GND),
    R("R2", "680", (109.0, R_ - 21.0, 90), "DAH", V33),
    C("C2", "1n", (111.5, R_ - 21.0, 90), "DAH", GND),
    # rig output (4N35 base left open: no R4)
    P("U2", "Isolator:4N35", "4N35", "Package_DIP:DIP-6_W7.62mm", (dip_x, dip_y, 0),
      {"1": "LED_A", "2": GND, "3": None, "4": "RIG_COM", "5": "RIG_KEY", "6": None},
      mfr="4N35 DIP-6 (socket optional); base pin 6 left open", assembly="hand"),
    R("R3", "120", (116.5, dip_y + 1.0, 90), "TX_KEY", "LED_A"),
    P("J2", "Connector:AudioJack3_SwitchTR", "RIG", JACK, (X_RIG, jack_y, 0),
      {"T": "RIG_KEY", "S": "RIG_COM", "R": None, "RN": None, "TN": None}, mfr="Same Sky SJ1-3525N", assembly="hand"),
    C("C3", "10n", (131.6, R_ - 19.5, 90), "RIG_COM", GND),
    C("C4", "10n", (131.6, R_ - 15.0, 90), "RIG_KEY", "RIG_COM"),
    # sidetone / headphones / speaker
    R("R5", "470", (183.5, R_ - 13.5, 90), "SIDETONE", "VOL_IN"),
    P("RV1", "K6TTA:RK09K", "10k VOL", "Potentiometer_THT:Potentiometer_Alps_RK09K_Single_Horizontal", (pot_X, pot_Y, 270),
      {"1": "HP", "2": "HP", "3": "VOL_IN"}, lcsc="C209767", mfr="Alps RK09K1110A0J (horizontal, 20 mm knurled shaft)",
      assembly="hand", note="Rheostat: pin 3 = VOL_IN, wiper 2 tied to end 1 (HP); clockwise = louder"),
    P("J3", "Connector:AudioJack3_SwitchTR", "PHONES", JACK, (X_PHONES, jack_y, 0),
      {"T": "HP", "R": "HP", "S": GND, "TN": "HP_SW", "RN": None}, mfr="Same Sky SJ1-3525N", assembly="hand"),
    R("R6", "100", (178.0, R_ - 22.5, 90), "HP_SW", "GATE"),
    R("R7", "100k", (180.5, R_ - 22.5, 90), "GATE", GND),
    P("Q1", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23", (164.5, R_ - 19.0, 0),
      {"1": "GATE", "2": GND, "3": "SPK_N"}, LC["AO3400A"][0]),
    P("D1", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", (159.8, R_ - 19.0, 0),
      {"1": "SPK_P", "2": "SPK_N"}, LC["1N4148W"][0]),
    P("R8", "Device:R", "22R 1/2W", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",
      (158.0, R_ - 23.2, 0), {"1": V5, "2": "SPK_P"}, mfr="22 ohm 0.5W axial (change value to set speaker level)",
      assembly="hand"),
    P("J4", "Connector_Generic:Conn_01x02", "SPEAKER", "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical",
      (170.0, R_ - 22.2, 0), {"1": "SPK_P", "2": "SPK_N"}, mfr="JST B2B-XH-A", assembly="hand"),
    C("C5", "22u", (154.6, R_ - 3.6, 90), V5, GND),
    C("C6", "22u", (154.6, R_ - 7.8, 90), V5, GND),
    C("C7", "100n", (154.6, R_ - 12.0, 90), V5, GND),
    C("C8", "100n", (154.6, R_ - 16.2, 90), V33, GND),
    # front edge
    P("J5", "Connector_Generic:Conn_01x04", "OLED", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Horizontal",
      (oled_x, OLED_HDR_Y, 90), {"1": GND, "2": V33, "3": "SCL", "4": "SDA"},
      mfr="1x4 right-angle male header; 0.96in SSD1306 I2C module (GND VCC SCL SDA) hangs on its pins", assembly="hand"),
    P("SW1", "Device:RotaryEncoder_Switch", "EC11B", "K6TTA:Alps_EC11B_Switch_Horizontal", (enc_x, Y_FI, 0),
      {"A": "ENC_A", "B": "ENC_B", "C": GND, "S1": "ENC_SW", "S2": GND}, lcsc="C2830185",
      mfr="Alps EC11B15242AE (horizontal, push switch, 20 mm flat shaft)", assembly="hand"),
    P("SW2", "Switch:SW_Push", "MSG1", "Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx83-2LFS", (btn_x[0], btn_y, 0),
      {"1": "MSG1", "2": GND}, lcsc="C221893", mfr="C&K PTS645VL83-2 LFS (right angle)", assembly="hand"),
    P("SW3", "Switch:SW_Push", "MSG2", "Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx83-2LFS", (btn_x[1], btn_y, 0),
      {"1": "MSG2", "2": GND}, lcsc="C221893", mfr="C&K PTS645VL83-2 LFS (right angle)", assembly="hand"),
    P("SW4", "Switch:SW_Push", "MSG3", "Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx83-2LFS", (btn_x[2], btn_y, 0),
      {"1": "MSG3", "2": GND}, lcsc="C221893", mfr="C&K PTS645VL83-2 LFS (right angle)", assembly="hand"),
]

oled_mod = (XC + FX_OLED - 27.3 / 2, Y_FI + 0.3, XC + FX_OLED + 27.3 / 2, Y_FI + 0.3 + 3.4)
NAME = "k6tta-h14"
gen.EXTRA_NOTES[NAME] = [
    "Single board for the 97 x 40 extrusion (Pumay PB012 / YG-H14): slides into the UPPER slots with this component side facing DOWN.",
    "Front edge: SW1 EC11B horizontal encoder (mounting surface on the front panel), SW2-SW4 PTS645VL83 right-angle buttons, J5 OLED header.",
    "Rear edge: J1 KEY, J2 RIG, U1 USB-C, J3 PHONES, RV1 volume (RK09K). 4N35 base (pin 6) left open.",
    "RV1 is a rheostat: pin 3 = VOL_IN, pins 1 and 2 = HP, so clockwise is louder. Circuit otherwise as the v0.1 main + front boards.",
]
BOARD = dict(parts=parts, outline=(X0, Y0, X0 + BOARD_W, Y_BE), notches=[], title="K6TTA Keyer - single board (YG-H14)",
             texts=[("K6TTA keyer h14 v0.1   PARTS SIDE FACES DOWN", XC, Y0 + 30, "F.SilkS"),
                    ("FRONT EDGE", XC, Y0 + 13, "F.SilkS"), ("REAR EDGE", XC - 30, Y_BE - 26, "F.SilkS"),
                    ("TOP (faces up in the case)", XC, Y0 + 30, "B.SilkS"),
                    ("KEY", X_KEY, jack_y - 9.5, "F.SilkS"), ("RIG", X_RIG, jack_y - 9.5, "F.SilkS"),
                    ("PHONES", X_PHONES, jack_y - 9.5, "F.SilkS"), ("VOL", X_POT - 4, Y_RI - 12, "F.SilkS"),
                    ("SPK", 170.0, R_ - 26.0, "F.SilkS"), ("TRIM OLED PINS FLUSH", oled_x + 4, OLED_HDR_Y + 3.5, "F.SilkS")],
             drawings=[("OLED module (front, hangs below)", oled_mod)])


def main(out):
    d = os.path.join(out, NAME)
    os.makedirs(os.path.join(d, "lib", "K6TTA.pretty"), exist_ok=True)
    fps = {"RP2040-Zero_Socketed": gen.customlib.rp2040_zero_footprint, **gen.CUSTOM_FP}
    for n, f in fps.items():
        open(os.path.join(d, "lib", "K6TTA.pretty", n + ".kicad_mod"), "w").write(f())
    open(os.path.join(d, "lib", "K6TTA.kicad_sym"), "w").write(gen.customlib.symbol_lib())
    open(os.path.join(d, "sym-lib-table"), "w").write(
        '(sym_lib_table\n  (version 7)\n  (lib (name "K6TTA")(type "KiCad")(uri "${KIPRJMOD}/lib/K6TTA.kicad_sym")(options "")(descr "K6TTA keyer parts"))\n)\n')
    open(os.path.join(d, "fp-lib-table"), "w").write(
        '(fp_lib_table\n  (version 7)\n  (lib (name "K6TTA")(type "KiCad")(uri "${KIPRJMOD}/lib/K6TTA.pretty")(options "")(descr "K6TTA keyer footprints"))\n)\n')
    sym_uuid = {p["ref"]: gen.U() for p in parts}
    open(os.path.join(d, NAME + ".kicad_sch"), "w").write(gen.schematic(NAME, parts, sym_uuid, BOARD["title"]))
    brd, fpl, netidx = gen.pcb(parts, sym_uuid, NAME + ".kicad_sch", BOARD["outline"], BOARD["texts"], BOARD["drawings"])
    open(os.path.join(d, NAME + ".kicad_pcb"), "w").write(brd)
    open(os.path.join(d, NAME + ".kicad_pro"), "w").write(gen.project_file(NAME))
    return {NAME: dict(fps=fpl, netidx=netidx, cfg=BOARD)}


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/k6tta-h14").keys(), "L =", L)
