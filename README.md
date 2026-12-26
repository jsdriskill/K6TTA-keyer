# K6TTA Keyer (Raspberry Pi Pico)

CW paddle keyer for RP2040 with SSD1306 UI, rotary encoder setup, flash-backed settings, and a USB composite device: K1EL WinKeyer v2-style serial port, a USB audio source that mirrors the sidetone, USB MIDI key events, and a USB keyboard interface for VBand.

## Pins

| Function | GPIO |
| --- | --- |
| Dit paddle (active low, external pull-up) | 2 |
| Dash paddle (active low, external pull-up) | 3 |
| TX key out | 4 |
| Sidetone (PWM sine) | 5 |
| Encoder A | 7 (6 on the prototype) |
| Encoder B | 6 (7 on the prototype) |
| Encoder switch | 8 |
| Message button 1 / 2 / 3 (active low, pull-up) | 9 / 10 / 11 |
| OLED SDA (I2C0) | 12 |
| OLED SCL | 13 |
| SSD1306 address | 0x3C |

**Sidetone (pin 5).** A sine wave made with the PWM as a one-pin DAC: 11-bit steps, about 61 kHz carrier and sample rate, a 256-point sine table with linear interpolation, and 4 ms attack/release ramps (no key clicks). The pin swings between 0 V and 3.3 V, so use a series resistor and, for a speaker, a coupling capacitor; a piezo can be driven directly. A small low-pass (for example 1 kohm + 100 nF) removes the 61 kHz carrier if you feed an amplifier. The volume (below) scales the whole wave, DC part included, in 3 dB steps; the 11-bit duty is worked out with 16 fractional bits and the remainder is carried to the next sample (first-order error feedback), which keeps the quiet levels clean (harmonics below -70 dBc even at level 1, against about -44 dBc without it). Set the loudest level you want with the series resistor. The wave comes from a PWM wrap interrupt on core 0, about 3 % of that core; the pin is parked low whenever the tone is off.

## Build

Uses Pico SDK 2.3.1 from `~/.pico-sdk` when the VS Code Pico extension CMake snippet is present.

```bash
export PICO_SDK_PATH="$HOME/.pico-sdk/sdk/2.3.1"
cmake -S . -B build -DPICO_BOARD=pico
cmake --build build
```

For Pico 2, pass `-DPICO_BOARD=pico2`.

Flash `build/k6tta-keyer.uf2` by holding BOOTSEL, plugging USB, and copying the UF2, or with `picotool load -x build/k6tta-keyer.uf2` while the board is in BOOTSEL.

Once this firmware is on the board, picotool can reboot the running keyer into BOOTSEL itself, so it can be updated without opening the case:

```bash
picotool load -f -x build/k6tta-keyer.uf2 --vid 0xcafe --pid 0x4019
```

`-f` reboots the keyer into BOOTSEL through its USB reset interface, and `-x` starts the new firmware after loading. `--vid`/`--pid` are needed because picotool only looks at Raspberry Pi's vendor id by default. On Linux, picotool needs permission to open the keyer; if it only works with `sudo`, add a udev rule:

```bash
echo 'SUBSYSTEM=="usb", ATTRS{idVendor}=="cafe", ATTRS{idProduct}=="4019", TAG+="uaccess"' | \
  sudo tee /etc/udev/rules.d/60-k6tta-keyer.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```

(The board in BOOTSEL mode uses Raspberry Pi's vendor id, which picotool's own udev rules cover.)

## USB

The keyer enumerates as one composite device ("K6TTA Keyer"):

| Function | What the host sees |
| --- | --- |
| Serial (CDC) | WinKeyer v2-style port |
| Audio | A mono 48 kHz, 16-bit USB microphone ("K6TTA Keyer Sidetone", UAC2). It carries the same sidetone as the buzzer (same frequency, 4 ms attack/release ramps), but it is always on: the menu's sidetone switch only turns off the local speaker/headphone output. Mute the device on the computer if you don't want it. Windows needs 10 (1703) or later; macOS and Linux work out of the box. |
| MIDI | A class-compliant MIDI device ("K6TTA Keyer MIDI") |
| Keyboard (HID) | A boot keyboard ("K6TTA Keyer VBand") that sends only Left/Right Ctrl, and only when the VBAND setting is on. See [VBand](#vband). |
| Reset | Raspberry Pi's vendor reset interface ("K6TTA Keyer Reset"), used by `picotool load -f` to reboot into BOOTSEL. No driver needed on Linux or macOS. |

### MIDI messages

MIDI follows the [Vail adapter MIDI spec](https://github.com/Vail-CW/vail-adapter/blob/master/docs/MIDI_INTEGRATION_SPEC.md), which web CW tools such as Vail and VBand-style adapters use. Channel 1:

| Event | Message |
| --- | --- |
| Key down (each dit/dah element, or straight key down) | Note On, note 0, velocity 127 (`90 00 7F`) |
| Key up | Note Off, note 0 (`80 00 00`) |

The keyer does its own iambic/ultimatic/bug timing, so it reports keyed elements on note 0 (as Vail adapters do in their keyer modes) rather than raw paddle contacts on notes 1 and 2. Incoming MIDI (mode, speed, keyer-type messages) is ignored: configure the keyer from its menu or over WinKeyer.

### VBand

[VBand](https://hamradio.solutions/vband/) reads the keyboard: Left Ctrl is the dit paddle (or a straight key) and Right Ctrl is the dah paddle, as with VBand's own USB adapter and the Vail adapter's keyboard mode. The VBAND page in the setup menu chooses what the keyer sends:

| VBAND | Keystrokes | Set VBand's key type to |
| --- | --- | --- |
| OFF (default) | none | |
| KEYED | Left Ctrl while the keyer's output is down: the keyer's own timing, stored messages and WinKeyer text | Straight key |
| PADDLE | the paddle contacts themselves, dit = Left Ctrl, dah = Right Ctrl; VBand does the iambic timing | Iambic (A or B, as you like) |

Only the Ctrl modifier is sent, so nothing is ever typed, but the keystrokes go to whichever window has focus: keep the VBand tab focused, and turn VBAND off when you are done, since a Ctrl held by the paddle changes what other programs do with mouse clicks and keys. The rig output and sidetone keep working in both modes, so unplug the rig (or put it in a mode that doesn't transmit) if you practise on VBand with it connected.

If both paddles send dits in PADDLE mode on Linux, a key remapper (such as `keyd`) has grabbed the keyer and is turning Right Ctrl into Left Ctrl. Exclude the keyer from it; for keyd, add `-cafe:4019` under `[ids]` in `/etc/keyd/default.conf` and run `sudo keyd reload`.

### Keyer behaviour (K3NG-compatible)

Paddle element generation follows the [K3NG keyer](https://github.com/k3ng/k3ng_cw_keyer): one memory per paddle; while an element and its gap are timed only the *opposite* paddle is sampled, and both paddles are sampled by level when they end. The next element is the remembered opposite one, else a repeat. Iambic A drops the memory when a squeeze is gone by the end of the element. Ultimatic mode uses K3NG's last-touch closure logic. Weighting changes key-down time without changing the spacing (dit + gap = 2 units, dah + gap = 4 units at a 3:1 ratio, as in K3NG), and autospace adds 2 units so the character gap is 3. Differences: paddle contacts are debounced (2 ms), and bug mode only keys down for a dah that is still held. The behaviour is checked against a literal port of K3NG's logic on random paddle input (all four modes) and against its timing formulas.


## WinKeyer serial port

Open the CDC port (`/dev/ttyACM0`, any baud rate), send the host-open command (`00 02`; the reply is the revision byte, 23), then:

- **Text** (ASCII `0x20`-`0x7F`) is sent as Morse through the same timing as the paddles (speed, weighting, dash ratio, sidetone, key output, USB audio and MIDI). It goes through a 128 character buffer. Touching a paddle cancels whatever is queued (break-in).
- **Status byte** (`11` + `BUSY`/`BREAKIN`/`XOFF`) is sent whenever it changes, and on request (`15`). `XOFF` is set when the buffer is more than two thirds full; the `WAIT` and `KEYED` bits are never set.
- **Echo**: characters are echoed as they start sending when the mode register's serial-echo bit (bit 2) is set, and characters sent on the paddles are decoded and echoed when paddle echo (bit 6) is set.
- **Setup commands implemented**: sidetone (`01`, 4000/n Hz), speed (`02`), weighting (`03`), speed pot read (`07`, always minimum), clear buffer (`0A`), mode register (`0E`: keyer mode, paddle swap, autospace, echo bits), status request (`15`), and admin open/close/reset/echo test.
- **Accepted but ignored** (their parameter bytes are consumed so the stream stays in sync): PTT timing, speed pot setup, pause, pin config, key immediate, HSCW, Farnsworth, load defaults, first extension, key compensation, paddle switchpoint, software paddle, buffer pointer, dah ratio, PTT, and the buffered commands (key, wait, merge letters, speed change, HSCW, NOP).
- **Not implemented**: admin calibrate, paddle and speed A2D, get values and EEPROM commands produce no reply.

### Notes

- All USB runs on core 1, so the display and encoder cannot disturb the audio. Core 0 only passes the key state across.
- Saving settings pauses core 1 for a few tens of milliseconds, so the audio may click once when you leave the setup menu.
- The device uses the TinyUSB test vendor id (`0xCafe`). Replace `idVendor`/`idProduct` in `usb_descriptors.c` with your own allocation if you distribute it.
- USB stdio (`printf` over USB) is no longer available; the USB port belongs to the composite device.

## Controls

- Encoder: WPM on the home screen; the volume on the volume page; current menu value in setup
- Click (home screen): open the volume page; click again to set it and return (a click registers on release, and on the home screen acts after 0.4 s, once it is clear that no second click follows)
- Double click (home screen): clear the sent/decoded text
- Hold 1 s: open the setup menu; each click then advances a page, and the last click saves to flash and returns home

## Volume

Click the encoder on the home screen to open the volume page, turn to change the level, and click again to set it (it is saved to flash if it changed). The levels are OFF, 1 to 11, and MAX, 3 dB apart, so 1 is 33 dB below MAX and each click sounds like the same change. A short beep at each step lets you hear the new level, even with the sidetone switched off in setup. The volume sets the speaker and the headphones together; it does not touch the USB audio sidetone, which is always at full level. OFF silences the local sidetone as the SIDE EN setting does. Paddles and stored messages keep working while the page is open, but the message buttons do not.

## Power-up

The paddle inputs (GPIO 2 and 3) are plain inputs with the internal pull-up and pull-down both off, so each needs an external pull-up resistor to 3.3 V (never 5 V). I use a stiff 680 ohm pull-up, which passes about 5 mA through the key's contacts when they close. That wetting current keeps the contacts clean and reliable, and the low impedance also makes the lines harder for RF to disturb. A weaker pull-up such as 10 kohm also works. Without it the lines float and the keyer sees random paddle contacts. The resistor takes a moment to charge any capacitance on the lines (filter capacitors, a long cable). The keyer waits up to 50 ms at start-up for both lines to go high, and then ignores the paddles until it has seen both released, so contacts that are closed or still settling at power-up never send anything.

## Setup menu

Hold the encoder button for 1 second to open the menu, and click to step to the next page. Each page shows what is being changed on the top line (large type, centred), its value on the line below (large type, inverted), and the page number (for example 3/10) at the bottom. Turn the encoder to change the value.

**EXTEND 1ST ELEMENT** (0-25 ms) lengthens the first dit or dah of a transmission, to make up for the radio's receive-to-transmit switching (semi break-in, or an amplifier relay keyed by the radio) clipping it. A transmission starts after the key has been up for at least 250 ms, so letters and words sent in a normal flow are not affected. Leave it at 0 with full QSK.

## Main screen

The speed (large digits) and the mode are shown at boot. As soon as anything is sent, the screen switches to the text that has been sent, in large type: four lines of 11 characters, word wrapped, scrolling up one line at a time when the bottom line is full. It shows what the paddles sent (decoded with the same Morse table the WinKeyer sender uses; the prosigns BT, AR and SK are shown as `<BT>`, `<AR>` and `<SK>`, and a pattern that is not a character shows `*`), plus stored messages and text sent from the WinKeyer port. The text stays until reboot, or until you double-click the encoder button, which clears it (the speed screen then shows until the next character). Turning the encoder, or a speed change from the WinKeyer host, shows the speed for 3 seconds (each change restarts the timer), then the text returns. In bug and straight-key modes nothing is decoded and the speed screen stays. The TEXT setting in the setup menu (page 9) turns the text display off, which leaves the speed screen on all the time.

## Stored messages

Three messages of up to 32 characters each, on the buttons at GPIO 9, 10 and 11 (to ground).

- Short press: send the message at the current speed. Press again while it is sending to abort. Touching a paddle also aborts. A slot with no message goes straight to edit mode.
- Hold 3 seconds: edit that slot. Button presses are ignored while the setup menu or the volume page is open.
- Editing starts with the cursor just after the stored message (on "done"). The whole message is shown in large type, four lines of 11 characters, with the cursor inverted. The encoder chooses the character at the cursor (done, space, A-Z, 0-9, `. , ? /`), and the encoder button stores it and moves on. Button 1 / button 2 move the cursor back / forward without changing anything (an unstored change is dropped). Choosing "done" and clicking saves the message up to the cursor; "done" at the first position leaves the slot empty. Filling all 32 positions saves and exits automatically.
- The messages live in the settings flash page; saving takes about 50 ms, during which USB audio drops out.

## Hardware

KiCad projects for the main and front boards are in [`hardware/`](hardware/README.md) (draft v0.1: parts placed, not yet routed).
