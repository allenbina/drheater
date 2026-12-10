# drheater

Home Assistant mod for the Dr Heater DR-999 infrared space heater. A Raspberry Pi Pico reads the
front panel (2-digit display and LEDs) and presses its buttons through MOSFET relays. A NodeMCU
(ESP8266) connects it to Wi-Fi.

**Status: work in progress. Nothing has been read from or pressed on the display board yet.** The Pico
and NodeMCU work together on the bench, without the heater. Most solder points were traced from a photo
of one unit (display board PH-896A Rev3.0) and not metered, except the ground point. Other
revisions differ. Do the [meter checks](docs/DESIGN.md#4-meter-checks) before soldering.

**Danger: the heater's low-voltage electronics are not isolated from mains.** Work with it unplugged.
Never connect a computer to the Pico or NodeMCU while they are wired to a plugged-in heater.
Once they are wired together, USB goes into the NodeMCU only.

- [Design notes](docs/DESIGN.md) (solder points, wiring, meter checks, open questions)
- [Block diagram](docs/BLOCK-DIAGRAM.md)
- [Bench power checklist](docs/CN1-CHECKLIST.md)
- Pico: [loader](pico/main.py), [heater program](pico/app.py), [display reader](pico/display_map.py)
- NodeMCU: [ESPHome config](nodemcu/drheater.yaml)
- PC: [heater.py](tools/heater.py) drives the heater and updates the Pico over Wi-Fi
- Other pictures: [bare board photo](docs/reference/display_board_back.jpg),
  [power board ground points](docs/reference/power_board_probe_points.png)
- [Archive](docs/ARCHIVE.md): old board and dropped ideas, not needed

## First test
One signal wire from point 3 (the amber power LED) and one ground wire. **No 5 V until its joint is confirmed.** Steps:
[design notes](docs/DESIGN.md#first-test-point-3).

![First test: point 3 through 10k to GP4, 20k to ground, point 18 to Pico GND](docs/reference/first_test.png)

## Solder points: chip and harness
There is no point 10 or 13.

![Numbered solder points around the chip](docs/reference/solder_guide_1_chip.png)

## Solder points: the three mode LEDs
Points 20, 21 and 22 are the three mode LEDs: AUTO, Hi and Lo. They go to the Pico's GP26, GP27 and GP28,
**not** to GP20, GP21 and GP22. Solder only to the lower row.

![The six LED joints enlarged, points 20 to 22 marked](docs/reference/solder_guide_3_leds.png)

## Solder points: buttons, mode LEDs and knob
![Numbered solder points at the buttons, mode LEDs and knob](docs/reference/solder_guide_2_knob.png)

## Full wiring
![Pico, resistors, button relays, mode LEDs, NodeMCU and USB power](docs/reference/full_wiring.png)

## Resistors at the Pico
12 pairs of 10k and 20k: points 1 to 9 and 20 to 22. The relays use 4x 330 ohm.

![Perfboard layout: 9 pairs left of the Pico, 3 pairs right](docs/reference/perfboard_layout.png)

## Installing
Needs Python 3.12 or newer with `pip install esphome mpremote`. Do both boards **before** wiring them together.

1. Pico: hold BOOTSEL while plugging it in, copy the [MicroPython](https://micropython.org/download/RPI_PICO/)
   `.uf2` onto the drive that appears, then run
   `mpremote cp pico/display_map.py pico/app.py pico/main.py : + reset`
2. NodeMCU: copy `nodemcu/secrets.example.yaml` to `secrets.yaml`, fill it in, then run
   `esphome run nodemcu/drheater.yaml`.
3. Wire them together, USB in the NodeMCU only, and try `python tools/heater.py ping`. From here on both update over Wi-Fi:
   `esphome run` for the NodeMCU, `tools/heater.py push` for the Pico.

Tests, no hardware needed: run the three `pico/test_*.py` files.

Not affiliated with Dr Heater / Dr Infrared.
