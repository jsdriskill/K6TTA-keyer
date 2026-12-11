# K6TTA keyer enclosure (draft v0.1)

Two-piece printed case, loosely after the CRT iMac G3: a wide rounded front that narrows to a straight body, a top that
slopes down to the back, and rounded corners everywhere. Parametric OpenSCAD source: `k6tta-enclosure.scad`.

* **Base** (`part="base"`): front panel, floor and rear wall. Includes the 1/4" radio lip under the front edge, four magnet
  pockets underneath, the main-board standoffs and the front-board bosses.
* **Cover** (`part="cover"`): top and sides. Includes the speaker ring with snap catches, the grille, the side jack
  openings and the thumbwheel scallop.

Outside size: 88 mm wide at the front (76 mm from 18 mm back), 74 mm deep, 70 mm tall at the front and 48 mm at the rear,
top sloping about 21 degrees. The lip adds 6.35 mm below the bottom at the front.

## Render the STLs

```
sudo pacman -S openscad
openscad -o base.stl  -D 'part="base"'  k6tta-enclosure.scad
openscad -o cover.stl -D 'part="cover"' k6tta-enclosure.scad
```

Open the file in OpenSCAD with `part = "assembly"` (the default) to see both halves with the boards ghosted in.
The labels use Liberation Sans Bold (`ttf-liberation`); OpenSCAD substitutes another font if it isn't installed.

`section-x0.png` is a cross-section through the middle from `fit_check.py` (boards in green, speaker ring in red).

## Hardware

* 12 x M3 x 8 mm screws, self-tapping into 2.6 mm printed pilots: 4 hold the main board, 4 hold the front board to the
  front panel, 4 come up through the floor to join the halves (heads sit in counterbores so the bottom stays flat).
  Change `pilot_d` if the screws are too tight (2.7) or too loose (2.5). Don't overtighten; the threads are plastic.
* 4 x 10 x 3 mm neodymium disc magnets, glued into the pockets under the floor (`mag_d`, `mag_h`).
* Speaker: 36 mm round, about 5 mm thick at the rim, snapped into the ring under the grille (`spk_d`, `spk_h`).

## Measurements

Measured on the populated boards (December 2026) unless marked otherwise. `fit_check.py` mirrors the model's
geometry and checks the fits below (`python3 fit_check.py preview.png`); keep its numbers in step with the .scad.

| Parameter | Value | Notes |
|---|---|---|
| `gap_front` | 6.4 mm | Front board face to the panel's inner face. Set by the encoder's bushing shoulder (6.38 mm), so the panel rests on it and the nut clamps. |
| `oled_glass`, `oled_pocket` | 7.0 mm, 1.0 mm | The OLED (soldered directly to J2, no socket) stands 7 mm out, past the panel's inner face, so the panel has a 1 mm pocket over the module (1.5 mm of wall left there). |
| `oled_win`, `oled_dz` | 23 x 14 mm, 12.7 mm | Lit area about 22 x 13 mm, centred 12.7 mm below the module's top edge. |
| Encoder | EC11, M7 x 7 mm bushing, shaft 26.6 mm from the board | Leaves 4.5 mm of thread for the nut and 3.7 mm of shaft spare behind a 14 mm deep knob (25.5 mm diameter). |
| `btn_hole` | 13.0 mm | **Not measured yet**: set it from the caps once they arrive (cap diameter plus about 0.4 mm). |
| `hdr_spacer`, `fb_drop` | 2.3 mm, 1.5 mm | Front board back face to the main board's front edge; front board's bottom edge below the main board's bottom face. |
| `jack_z` | 3.4 mm | Jack centre above the main board's top face. Noses (5.9 mm) stick out 2.5 mm past the board edge; side and rear holes are 11 mm so the plug body enters the wall. |
| `usb_z` | 13.1 mm | USB-C centre above the main board's top face; the connector sticks out 1.5 mm past the rear edge, 3.7 mm inside the rear surface. |
| `wheel_z`, `wheel_out` | 1.5 mm, 2.0 mm | Thumbwheel (14 mm, 1 mm thick) mid-plane above the board's top face, and how far it sticks out past the left edge. |
| `spk_h` | 4 mm | Speaker rim thickness (36 mm speaker). |
| Magnets, screws | 10 x 3 mm, M3 x 8 mm | **Not measured yet**: check `mag_d`/`mag_h` and `pilot_d` when they arrive. |

Board positions come straight from the routed KiCad files (front board holes, buttons at x 115/138/161, encoder shaft at
153,115; main board holes, jacks, thumbwheel and USB-C).

## Printing

* **Cover:** stand it on its rear edge (the flat rear opening). The sloped top and grille then print without supports.
* **Base:** print it floor-down with supports under the floor only. The radio lip hangs 6.35 mm below the floor, so
  the floor needs that much support; the front panel and rear wall print upright with clean holes and labels.
* PETG or PLA, 0.2 mm layers, 3 to 4 walls so the screw pilots have solid plastic around them.

## Assembly

1. Glue the magnets into the base (check polarity matches whatever they stick to).
2. Screw the front board to the four bosses behind the front panel (component side toward the panel).
3. Screw the main board to the four standoffs, sliding its right-angle socket onto the front board's header.
4. Snap the speaker into the ring under the cover's grille and plug it into J4.
5. Lower the cover over the base (the rim on the floor locates it) and fit the four screws from underneath.
