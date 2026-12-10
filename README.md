# drheater

Home Assistant mod for the Dr Heater DR-999 infrared space heater. A Raspberry Pi Pico reads the
front panel (2-digit display and LEDs) and presses its buttons through MOSFET relays. A NodeMCU
(ESP8266) connects it to Wi-Fi.

**Status: work in progress, nothing has been soldered or run on a heater yet.** The solder points
were traced from a photo of one unit (display board PH-896A Rev3.0). Other revisions differ. Check
every point with a meter.

**Danger: the heater's low-voltage electronics are not isolated from mains.** Work with it unplugged.
Never connect a computer to the Pico or NodeMCU while they are wired to a plugged-in heater.

- [Design notes](docs/DESIGN.md) (solder points in section 1f)
- [Block diagram](docs/BLOCK-DIAGRAM.md)
- [Bench power checklist](docs/CN1-CHECKLIST.md)
- [Pico script that reads the display](pico/display_map.py) and its
  [PC simulation](pico/test_display_map.py)
- [Pico program](pico/main.py): reads the panel, presses the buttons. Copy it and `display_map.py`
  to the Pico. [PC simulation](pico/test_main.py)
- [NodeMCU config](nodemcu/drheater.yaml): ESPHome, not compiled yet
- Other pictures: [bare board photo](docs/reference/display_board_back.jpg),
  [power board ground points](docs/reference/power_board_probe_points.png)

## Solder points: chip and harness
![Numbered solder points around the chip](docs/reference/solder_guide_1_chip.png)

## Solder points: buttons and knob
![Numbered solder points at the buttons and knob](docs/reference/solder_guide_2_knob.png)

## Full wiring
![Pico, resistors, button relays, NodeMCU and USB power](docs/reference/full_wiring.png)

## Resistors at the Pico
![Perfboard layout with one shared ground rail](docs/reference/perfboard_layout.png)

Not affiliated with Dr Heater / Dr Infrared.
