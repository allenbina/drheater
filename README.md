# drheater

Home Assistant mod for the Dr Heater DR-999 infrared space heater. A Raspberry Pi Pico reads the
front panel (2-digit display and LEDs) and presses its buttons through MOSFET relays. A NodeMCU
(ESP8266) connects it to Wi-Fi.

**Status: work in progress, nothing has been soldered or run on a heater yet.** The solder points
were traced from a photo of one unit (display board PH-896A Rev3.0). Other revisions differ. Check
every point with a meter.

**Danger: the heater's low-voltage electronics are not isolated from mains.** Work with it unplugged.
Never connect a computer to the Pico or NodeMCU while they are wired to a plugged-in heater.

- Solder guide: [chip and harness](docs/reference/solder_guide_1_chip.png),
  [buttons and knob](docs/reference/solder_guide_2_knob.png)
- [Design notes](docs/DESIGN.md) (solder points in section 1f)
- [Block diagram](docs/BLOCK-DIAGRAM.md)
- [Bench power checklist](docs/CN1-CHECKLIST.md)
- [Pico script that reads the display](tools/display_map.py)

Not affiliated with Dr Heater / Dr Infrared.
