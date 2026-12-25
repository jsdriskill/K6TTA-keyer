# K6TTA keyer: single board for the YG-H14 aluminium case (draft v0.1, unrouted)

One board plus two PCB end panels for the 97 x 40 mm aluminium extrusion sold as **YG-H14** (length cut to order).
The geometry follows the vendor's drawing, Foshan Pumay **PB012 97x40**.
The circuit is the v0.1 main + front board circuit on one board. It has three changes:

* The 4N35 base (pin 6) is left open, so there is no R4.
* The thumbwheel is replaced by an Alps RK09K pot on the rear panel. It is wired as the same rheostat, with
  clockwise for louder.
* The front parts are right-angle versions.

The firmware does not change.

* `k6tta-h14/`: the board (schematic + placed footprints, **not routed yet**)
* `k6tta-h14-front-panel/`, `k6tta-h14-rear-panel/`: the end panels (outline, holes, lettering)
* `generator/gen_h14.py`, `panels_h14.py`: the source for all three; `check_h14.py`, `fit_h14.py` check them
* `previews/h14-*.png`: placement, panel fit, side section, and the panels as fabricated

Regenerate (for example, for another case length) **before routing**:

```
cd hardware/generator
python3 gen_h14.py .. 90        # board for a 90 mm case
H14_LEN=90 python3 panels_h14.py ..
H14_LEN=90 python3 fit_h14.py ../previews
```

## How it goes together

* The case is two identical 20 mm half-shells. Each has a 2 mm PCB slot 6-8 mm in from its outer face, so the
  upper slot's centre is 33 mm above the bottom. The slot bottoms are 93 mm apart; the side walls' inner faces
  are 87 mm apart.
* The board is 92.4 mm wide (0.3 mm clearance in the slots, 2.7 mm of each edge inside a slot). It slides into
  the **upper** pair of slots **with its parts facing down**, so everything hangs below it. The board is 0.6 mm shorter than the case; each end panel is 0.3 mm from a board end.
* **Front edge:**
  * The EC11B encoder's bushing shoulder sits on the inside of the front panel, and its nut clamps the panel.
    This also holds the board.
  * Three PTS645 right-angle buttons sit with their bodies on the board edge; the 3.5 mm stems stand 3.9 mm
    out of the panel.
  * The OLED module hangs, the right way up, on a right-angle 4-pin header. Its glass is 0.3 mm behind the panel.
* **Rear edge:**
  * KEY, RIG and PHONES jacks; their noses come 0.6 mm through the panel.
  * The RP2040-Zero, whose USB-C sits 0.5 mm inside the panel's outer face.
  * The RK09K volume pot; its knurled shaft comes 11.6 mm out of the panel.
  * A speaker grille of 1.8 mm holes in the lower half.
* **Speaker:** a 36 mm speaker lies on the case floor, behind the OLED, and plugs into J4. In a 90 mm case
  the middle of the case is empty below the board (30 mm high); even under the RP2040-Zero there is 15 mm.

Front panel, left to right: OLED window, buttons 1-2-3 (arrows above 1 and 3, numbers below), encoder (20 mm knob).
The front panel runs 6 mm below the case (`LIP` in `panels_h14.py`). The lip hooks over the edge of whatever the
keyer sits on, and on a flat desk it tilts the keyer back about 3.75 degrees, resting on the case's rear edge.
Put rubber feet or felt along that rear edge. Standard 1.6 mm is stiff enough for a 6 mm lip.
Rear panel seen from behind, left to right: VOL, PHONES, USB, RIG, KEY, and the grille below.

## Shortest case

| | Length |
|---|---|
| Electronics only (front parts about 10 mm deep, rear group about 25 mm deep) | 36 mm |
| With the 36 mm speaker lying flat on the floor | 42 mm |
| This build | 90 mm; the board is 89.4 mm long |

## Assembly notes

* **Top side:** trim every lead on the board's top side (the side facing up in the case) to 2 mm or less,
  including the RP2040-Zero and 4N35 socket tails. 4.2 mm is left under the lid, but an M3 screw channel runs
  along each top corner, 1.75 mm above the board and reaching 1 mm in from the side walls. The outermost pads
  clear it by 0.9 mm.
* **OLED header:**
  1. Solder J5's right-angle header to the board with the pins pointing forward.
  2. Slide the OLED module onto the pins, with its glass toward the front and its pin row at the top.
  3. Set the glass 0.3 mm behind the board edge, and solder.
  4. Trim the pin ends flush with the module's front, or they will hit the panel.
* **Encoder:** fit it with its washer and nut on the front panel *after* the board is in the case. Slide the
  board in from the front end, put the panel on over the encoder bushing, then fit the nut.
* **Rear panel:** goes on over the jack noses, USB-C and pot shaft.
* **Encoder direction:** the encoder's A and B go to the same RP2040 pins as on the v0.1 boards (A to GP6,
  B to GP7). The current firmware (A = GP7, B = GP6) therefore turns the same way. If it turns backwards,
  swap them in `config.h`.

## Check before ordering

1. **Slot height:** taken from the vendor's drawing (Pumay PB012 97x40): upper slot centre 33 mm above the
   bottom. Every panel hole height depends on it, so check it on the first sample case (the slot's top edge
   should be 6.0 mm below the top surface).
2. **Panel corners:** R2.5, from the drawing. The vendor's own end panels are 97.3 x 40 x 1.5; these PCB
   panels are 97.0 x 40 (front 46 with the lip), so they sit flush with the extrusion.
3. **Footprints:** the EC11B footprint is drawn from the Alps catalogue (drawing No. 2). The SJ1-3525N is
   the KiCad one from the v0.1 board. The PTS645 and RK09K are KiCad library footprints. Check them against
   real parts (a 1:1 print is enough).
4. **Box length:** decide the case length before routing, then regenerate if it isn't 90 mm.

## Parts (beyond the JLCPCB-assembled 0805 parts, Q1 and D1)

| Ref | Part | LCSC | Notes |
|---|---|---|---|
| SW1 | Alps EC11B15242AE horizontal encoder with switch | C2830185 | 20 mm flat shaft; 20 mm knob |
| SW2-SW4 | C&K PTS645VL83-2 LFS right-angle tactile switch | C221893 | 3.5 mm round stem |
| RV1 | Alps RK09K1110A0J 10k, horizontal | C209767 | Knurled 6 mm shaft; push-on knob optional |
| J1-J3 | Same Sky SJ1-3525N 3.5 mm jack | | As on v0.1 |
| J5 | 1x4 right-angle male header, 2.54 mm | | Plus a 0.96" SSD1306 I2C OLED (GND VCC SCL SDA) |
| U1 | RP2040-Zero on 1x9, 1x9, 1x5 female headers | | As on v0.1 |
| U2 | 4N35 (+ optional DIP-6 socket) | | Pin 6 not connected |
| R8 | 22 ohm 1/2 W axial | | Speaker level |
| J4 | JST XH 2-pin + plug | | Speaker lead |
| | YG-H14 / Pumay PB012 case, 97 x 40, length to order | | 8 x M3 screws come with it |
| | 36 mm 8 ohm speaker | | Lies on the floor |
