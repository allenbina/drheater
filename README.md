# drheater

Home Assistant mod for the Dr Heater DR-999 infrared space heater. A Raspberry Pi Pico reads the
front panel (2-digit display and LEDs) and presses its buttons through MOSFET relays. A NodeMCU
(ESP8266) connects it to Wi-Fi.

**Status: work in progress. The Pico and NodeMCU work together on the bench, but nothing has been
soldered to or run on a heater yet.** The solder points
were traced from a photo of one unit (display board PH-896A Rev3.0). Other revisions differ. Check
every point with a meter.

**Danger: the heater's low-voltage electronics are not isolated from mains.** Work with it unplugged.
Never connect a computer to the Pico or NodeMCU while they are wired to a plugged-in heater.

- [Design notes](docs/DESIGN.md) (solder points in section 1f)
- [Block diagram](docs/BLOCK-DIAGRAM.md)
- [Bench power checklist](docs/CN1-CHECKLIST.md)
- Pico: [loader](pico/main.py), [heater program](pico/app.py), [display reader](pico/display_map.py)
- NodeMCU: [ESPHome config](nodemcu/drheater.yaml)
- PC: [heater.py](tools/heater.py) drives the heater and updates the Pico over Wi-Fi
- Other pictures: [bare board photo](docs/reference/display_board_back.jpg),
  [power board ground points](docs/reference/power_board_probe_points.png)

## Solder points: chip and harness
![Numbered solder points around the chip](docs/reference/solder_guide_1_chip.png)

## Solder points: buttons and knob
![Numbered solder points at the buttons and knob](docs/reference/solder_guide_2_knob.png)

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

## Full wiring
![Pico, resistors, button relays, NodeMCU and USB power](docs/reference/full_wiring.png)

## Resistors at the Pico
![Perfboard layout with one shared ground rail](docs/reference/perfboard_layout.png)

Not affiliated with Dr Heater / Dr Infrared.
