# DR-999 to Home Assistant: design notes

**Nothing has been read from or pressed on the display board yet.** The Pico and NodeMCU work together
on the bench. The wiring to the display board is a plan.

How sure each fact is:
- **Confirmed**: metered, tested, or stated by the board's owner with the board in hand.
- **Traced from a photo, not metered**: read by eye from
  [display_board_back.jpg](reference/display_board_back.jpg). Check it before soldering.
- **Guess**: worked out from the two above.

Directions are always as in that photo: copper side towards you, display end up. Old-board notes and
dropped ideas are in [ARCHIVE.md](ARCHIVE.md). You do not need them to build this.

## 1. What we are building

A Raspberry Pi Pico and a NodeMCU inside the heater, so Home Assistant can read the panel (number,
mode, power) and press the buttons. The remote and the front panel are meant to keep working.

```
 display board --(12 wires, each with 10k + 20k)--> Pico --serial--> NodeMCU --Wi-Fi--> Home Assistant
               <--(4 relays: POWER, MODE, knob)---- Pico <--serial-- NodeMCU <--Wi-Fi--
```

We only touch the **display board**. Never the relays or the mains side of the power board.

**What the panel shows** (seen on the heater while running, plus the manual):

| Part | What it does |
|---|---|
| 2-digit red display | The setpoint while adjusting. It may show the room temperature or timer hours at other times: not checked |
| Amber LED, above the digits | The power LED. Lit whenever the heater is on, including sleep |
| 3 mode LEDs in the knob | AUTO green, Hi red, Lo red. Each has its own leg |
| POWER and MODE buttons, knob | MODE goes auto, high, low, auto. After power-on it is in sleep |
| Auto-blank | The whole panel goes dark 2 to 4 minutes after the last press, **even while heating** |

**The boards in this heater**
- Display board PH-896A Rev3.0 (2021-04-28), a 20-pin chip (U2) and small parts on the copper side.
  Other revisions differ. U2 is almost certainly the main chip. Its marking is unreadable and not needed.
- Power board PH-896B. It has 24 V as well as 5 V, and a supply without a transformer, so its ground
  must be treated as live with mains.
- A 5-wire harness joins them. **The red wire is ground: confirmed with a meter (it beeps to the
  regulator tab).** The other four are black. The one next to red looks like +5 V: traced from a photo,
  not metered. The last three are not used here.
- The display board **has run on the bench from a 5 V USB charger** (2026-12-10). Which two joints got
  the 5 V was not written down, so this does not prove that point 19 is +5 V.

**Parts**: Pico, NodeMCU, 12x 10k, 12x 20k, 4x 330 ohm, 4 Omron G3VM-61A1 relays, thin wire (30 AWG),
heat-shrink, a 5 V USB wall charger of 1 A or more.

## 2. Where to solder

Pictures:
1. [Chip and harness](reference/solder_guide_1_chip.png): points 1 to 9, 18, 19
2. [Buttons, mode LEDs and knob](reference/solder_guide_2_knob.png): points 11, 12, 14 to 17, 20 to 22
3. [The three mode LEDs, enlarged](reference/solder_guide_3_leds.png): points 20 to 22
4. [First test](reference/first_test.png): points 3 and 18. The 5 V joint is still to be confirmed

Only point 18 is metered. That 11 and 14 are the POWER button, and that the six joints between 14 and
12 are the three LEDs, is stated by the board's owner. Everything else in this table is traced from a
photo, not metered.

| Point | Solder to | Signal | Goes to |
|---|---|---|---|
| 1-7 | chip end of the 7 segment resistors: the two leftmost, then R23, R21, R8, R5, R6 | digit segments. Which is which letter is unknown: `learn` finds out. **Point 3 (R23) is also the amber power LED** | GP2-GP8 (pins 4-7, 9-11), 10k + 20k |
| 8 | chip end of R14 | digit select | GP9 (pin 12), 10k + 20k |
| 9 | chip end of R13 | digit select | GP10 (pin 14), 10k + 20k |
| 10 | **not used: no wire. Do not reuse the number** (see below) | | |
| 11 | POWER button, upper pads | POWER side A | relay K1 only |
| 12 | MODE button, upper pads | MODE side A | relay K2 only |
| 13 | **retired. Do not reuse the number** | | |
| 14 | POWER button, lower pads | POWER side B | relay K1 |
| 15 | MODE button, lower pads | MODE side B | relay K2 |
| 16 | knob, left pad | knob contact A | relay K3 |
| 17 | knob, right pad | knob contact B | relay K4 |
| 18 | harness pad 1, red wire | **ground (confirmed)** | Pico GND. One ground wire is enough |
| 19 | harness pad 2, next to red | +5 V? **Not confirmed: do not connect yet** | NodeMCU VV once confirmed, **bench only** |
| 20 | right LED, lower joint | AUTO LED (green) | GP26 (pin 31), 10k + 20k |
| 21 | middle LED, lower joint | Hi LED (red) | GP27 (pin 32), 10k + 20k |
| 22 | left LED, lower joint | Lo LED (red) | GP28 (pin 34), 10k + 20k |

**Points 20, 21 and 22 are not Pico GP20, GP21 and GP22.** They go to GP26, GP27 and GP28.

That makes 19 wires to the display board: 9 + 3 to read, 6 to press, 1 ground. Point 19 is one more
on the bench. No point gets two wires.

**Ground** may also be any other spot that beeps to point 18 with the power off.

**The amber power LED** has two joints at the very top of the board, above the display pins.
- Left joint (cathode): runs down the left side, past Q1, to the common row of the mode LEDs. Stated by the
  board's owner, and the photo agrees.
- Right joint: goes to the middle pin of the display's upper row of five pins, and from that pin to R23, which
  is point 3. Traced from the photo, not metered (M8). So point 3 should also carry one digit segment (a guess).
- Solder to point 3, not to the LED. The chip end of R23 should swing the full 0 to 5 V.

**Why point 10 is not used.** It was the chip end of R11, to see when the chip lights the LEDs. It should not be
needed:
- Each mode LED has its own leg, read at points 20 to 22.
- Points 8 and 9 show which digit is being lit.
- Point 3 active while 8 and 9 are both idle should mean the amber LED. This is a guess until it is tested.

Add it only if testing shows a need.

**The six LED joints.** They sit in two rows of three, between points 14 and 12.
- Upper row: one wide copper strip joins all three. This is the common side. **Solder nothing here and
  do not connect it to ground**, unless M2 shows that it beeps to point 18 (see section 7).
- Lower row: each joint has its own trace. These are points 20, 21 and 22.
- The order AUTO, Hi, Lo from right to left comes from the printing in photos of the front. M1 checks it.
- The two rows almost touch. Look for solder bridges before any power.

**Look at the copper near Q2 first.** The photo shows a thin copper-colored line across several traces,
just above and to the left of Q2. It may be a scratch with bare copper showing, or a loose strand. Brush
it off if it moves, and keep solder away from it.

## 3. How each point is wired

Pictures: [resistors at the Pico](reference/perfboard_layout.png), [full wiring](reference/full_wiring.png).

### Points 1 to 9 and 20 to 22: reading

All 12 get the same two resistors. This is the plan, untested on the board.

```
 board point ---- wire ----[10k]----+---- Pico pin
                                    |
                                  [20k]
                                    |
                                   GND
```

The 10k can sit inside the wire under heat-shrink. Pin voltage = board voltage x 20 / 30, so 5 V becomes
3.3 V, which the Pico can take. Never connect a board point straight to a Pico pin.

**Points 1 to 9 are read as on or off.** Solder to the **chip end** of the resistors, not to the display
pads. A lit display pad should sit near 2 V (a guess), which is 1.3 V after the resistors: too low for an
on/off pin. Each wire takes about 0.17 mA (5 V / 30k) from the chip side, so it should not dim the display.

**Points 20 to 22 are read as a voltage (analog).** GP26, GP27 and GP28 can measure a voltage, so 2 V at an
LED leg is no problem there. The "too low" rule above is only about on/off pins.

| At the LED joint | At the Pico pin | Meaning |
|---|---|---|
| 0 V | 0 V | not lit |
| about 2 V, up to 3 V for some green LEDs | 1.3 to 2.0 V | **lit** |
| 5 V | 3.3 V | not lit |
| 5.25 V, the most USB gives | 3.5 V | still under the 3.6 V limit of these pins |

- So "lit" is the middle band, about 0.9 to 2.4 V at the pin. These limits are provisional.
- The panel is probably scanned: each LED is switched on and off many times a second. So a lit LED is in the
  middle band only part of the time, and the Pico has to take many samples.
- The wire takes about 0.07 mA (2 V / 30k). A red LED should get about 3 mA (5 V minus 2 V, over the 1k
  seen in the photo). That is about 2 %, which should not be visible.
- The three 20k resistors go to the GND pin between them, pin 33.
- If the board has power and the Pico does not, a little current (at most about 0.4 mA per wire) can leak into
  the Pico through these pins. Power both together.

### Points 11, 12 and 14 to 17: pressing

Four Omron G3VM-61A1 relays do the pressing. The relay output is just a switch, so its direction does
not matter.

| Relay | Closes | Pico |
|---|---|---|
| K1 | point 11 to point 14 (POWER) | GP16, pin 21 |
| K2 | point 12 to point 15 (MODE) | GP17, pin 22 |
| K3 | point 16 to GND (knob left) | GP18, pin 24 |
| K4 | point 17 to GND (knob right) | GP19, pin 25 |

- Relay input: Pico pin, 330 ohm, leg 1. Leg 2 to Pico GND. About 6 mA.
- Relay output: legs 3 and 4. No resistor.
- In the photo the buttons switch to +5 V through R4 and R17, not to ground. Not metered. The relays work
  either way.
- In the photo the middle knob pad is ground, so it needs no wire. Not metered: M7 checks it.
- The heater's own power board also has relays marked K1 and K2. They are not these. Do not touch them.

### Between the Pico and the NodeMCU

| Pico | NodeMCU | |
|---|---|---|
| GP0, pin 1 | D7 (GPIO13) | Pico sends |
| GP1, pin 2 | D8 (GPIO15) | NodeMCU sends |
| Vin, pin 39 | VV | 5 V for the Pico |
| GND, pin 38 | GND | |

- **USB goes into the NodeMCU.** Its VV pin (VU or VBUS on other boards) measured 5.06 V and feeds the Pico.
- Not the other way round: with USB in the Pico, its Vout and Vin only reach 4.08 V, and the NodeMCU never
  joined Wi-Fi, neither from that nor from the Pico's 3V3 pin (2026-12-10).
- The Pico in use is a clone. It differs from an official one at pins 40 (Vout, not VBUS), 39 (Vin, not
  VSYS), 37 (GP23) and 35 (GP29). Of those we only use pin 39. Do not use GP29.
- Free Pico pins: GP11 to GP15, GP20 to GP22.

## 4. Meter checks

**Heater unplugged, harness off, nothing else connected**, except for M6. The first test only needs M2 (if you
want to use the LED row as ground) and M4, and the 5 V joint must be known from the earlier bench run. M8 is a good extra.

**M1. Which LED is which?** Diode mode. Red probe on a **lower** joint, black probe on the **upper** joint of
the same pair.
- Expected: that LED glows faintly, or the meter reads about 1.6 to 2.2. Right = AUTO (green), middle = Hi,
  left = Lo.
- If it only works with the probes swapped: write that down, the LED is the other way round.
- If nothing happens either way: the meter's test voltage may be too low. Go on to M6.

**M2. Is the common row ground?** Beep, or resistance mode. Any **upper** LED joint to **point 18**.
- Beeps, near 0: it is plain ground and can be used as ground.
- No beep, clearly higher, or open: it is switched. Never use it as ground.

**M3. Any solder bridges?** Beep each upper joint to the lower joint below it, and the three lower joints to
each other. Expected: no beep. **Repeat this after soldering.**

**M4. Is point 19 the 5 V pad?** Beep point 19 to the right end of the wire link JP2 (joint at about
x 1310, y 2280 in the full-size photo). A beep only shows that the trace was read correctly. **It does not prove that this is +5 V**, because JP2
was also identified from the photo. Point 18 to point 19 must **not** beep.

**M5. Does point 11 reach an LED?** Optional. Resistance mode, not beep: a beeper stays silent through a
resistor. Point 11 to point 20, and point 12 to point 21.
- About 200 ohm to 1k: the button and the LED share a line.
- Open or very high: they do not.

**M6. Voltage at a lit LED.** Bench power only, **never the heater**: see [CN1-CHECKLIST.md](CN1-CHECKLIST.md).
DC volts, black on point 18, red on the lower joint of the lit LED. Expected: between about 0.5 and 3 V. The
meter averages the flicker, so the exact value means little. Above 3 V: write it down and look into it before
going on.

**M7. Before the relay wires.** Power off again. Point 11 to 14: silent, beeps while POWER is held. Point 12
to 15: the same with MODE. Middle knob pad to point 18: should beep.

**M8. Is point 3 the amber LED?** Optional. Amber right joint to the middle pin of the display's upper row of
five: should beep. Amber right joint to point 3, resistance mode: should be about 1k, which is R23.
- If not: the photo was misread. Stop and look again before soldering point 3.

### First test: point 3

Picture: [first_test.png](reference/first_test.png). One signal wire and one ground wire.

1. USB out, heater unplugged, harness off the power board. The Pico and NodeMCU stay wired together.
2. Signal: point 3 (R23, the end nearest the chip) through 10k to **GP4 (pin 6)**, and 20k from GP4 to GND.
3. Ground: point 18 to Pico GND (another spot only if it beeps to point 18). The display board, Pico and NodeMCU then
   share one ground. Connect it before the 5 V.
4. 5 V for the display board, last: NodeMCU VV to the joint that worked in the earlier bench run. **If it is not known
   for certain which joint that was, stop here.** Point 19 is only a reading of the photo, and M4 does not prove it.
5. Before power: no beep between point 3 and the resistor next to it, and none between ground and +5 V.
6. Lay the board on something that does not conduct or burn. Stay with it while it has power. If anything gets warm or
   smells, pull the USB at once.
7. USB into the NodeMCU. Turn the panel on and run `python tools/heater.py scan`. Turn it off and run it again.

Look only at the line **`tap 3 GP4`**. The other pins are not wired, so their numbers mean nothing.
- Lit (expected): high part of the time, many changes per second.
- Off (expected): clearly different.
- The same both times: check the solder joint and the ground first.

This tests the joint, the resistors, the Pico and the Wi-Fi link together. It cannot tell the amber LED from the
digit segment on the same line. No `push` is needed: the program already on the Pico has `scan`.

### Later: one mode LED

Needed before the program can read the mode LEDs. Do M1 and M3 first. Point 20 through its 10k and 20k to GP26.
Send the Pico the current program once with `python tools/heater.py push`, because the one on it has no `adc`
command. Light the AUTO LED and run `python tools/heater.py adc`. Press MODE: the middle percentage should change.

## 5. Safety

**Hold: nothing here is approved for use inside the heater.** Only bench work at 5 V with the heater unplugged. Not
worked out yet, and needed before any install:
- Heat: the Pico, NodeMCU, charger and thin wires would sit in the case of a heater. No temperature has been measured.
- Power: the charger inside the case, its fuse and its mains wiring are only an idea.
- Insulation: all low-voltage parts would be live with mains.
- Remote use: Home Assistant could turn the heater on with nobody in the room. Whether to allow that is not decided.
- The heater's own overheat and tip-over protection must stay untouched and working.

- **The heater's low-voltage side is not isolated from mains.** Unplug the heater before touching anything
  inside, and let it sit a few minutes.
- **Never connect a computer to the Pico or NodeMCU while they are wired to a plugged-in heater.** Only a
  wall charger, closed up inside the case. Once the grounds are joined, the Pico and NodeMCU are live too.
  Update over Wi-Fi.
- Never power the power board while it is open.
- USB in the NodeMCU only. Leave the Pico's USB port empty while the Vin wire is on.
- Wire 19 is for the bench only. Remove it before the display board goes back on the heater's harness, which
  has its own 5 V.
- The power board also has 24 V. That kills a Pico or NodeMCU. Meter a harness pad before connecting to it.
- Do not connect the common LED row to ground unless it beeps to point 18, and check for bridges between the two LED rows before power.
- Do not use SK, SO, SC, S1, S2 or S3 on the NodeMCU. They belong to its memory chip.

## 6. Firmware

**Pico.** A small loader (`pico/main.py`) starts the heater program (`pico/app.py`). The loader never
replaces itself and can always be reached through the NodeMCU, so a broken `app.py` can be replaced over
Wi-Fi. The commands are listed at the top of both files.

**NodeMCU.** `nodemcu/drheater.yaml` (ESPHome): power switch, mode select, temperature number, check button
and status sensors. `tools/heater.py` on a PC sends commands and new programs.

**Serial line.** Text at 115200. The Pico sends `S d=72 lit=1 mode=auto pwr=1` on every change and every 5 s.
A command such as `C set 72` is answered with `A` (done) or `N` and why not. The Pico presses, reads the panel
and repeats until it matches.

**Reading the digits.** `pico/display_map.py` watches all the lines for 50 ms, sorts the samples by which digit
was selected, and takes a number once it has not changed for 0.4 s. `learn` works out which wire is which
segment from a few numbers you type in. There is no need to know the scan timing.

**A dark panel does not mean off**, because the panel blanks by itself. The last state is kept. Power is only
reported off after a command makes a lit panel go dark. Off by hand or by the remote looks like the
auto-blank, so it is not detected: `check` nudges the knob to find out. Heating or idling is not visible.

**Pressing.** A button press is 150 ms. The knob changes a contact every 10 ms. Whether the first press on a
dark panel only wakes it is not known. The program handles both.

**The mode LEDs: not finished.** The decoder still expects the old taps 11 to 13 on GP12 to GP14, which are
not wired. So do not trust `mode`, `lit` and `pwr` yet. The `adc` command helps with that: it watches GP26,
GP27 and GP28 for 0.4 s and prints the lowest and highest voltage, and how much of the time each was low,
middle or high. The decoder changes after the mode LED test has given real numbers.

**What is tested**
- On the real Pico and NodeMCU, wired together: commands, updates, and recovery from a crashing or frozen
  `app.py`, all over Wi-Fi (2026-12-10).
- On a PC against a made-up heater: everything in `pico/test_*.py`, including `adc`. This proves nothing about
  the real board.
- Not tested at all: reading the display, reading an LED, pressing a button.

**Known to-dos**
- Read the mode LEDs from GP26 to GP28, and drop the old taps 11 to 13.
- Stop using GP11 (old tap 10) **before the digits are read**. The program still expects point 10 there. The pin is
  not wired, so it floats and can spoil the digit readings.
- Work out the amber LED from points 3, 8 and 9: point 3 active while 8 and 9 are idle.
- A lit panel with no known mode LED is reported as `sleep`. It should say "not known" until the LEDs work.
- Pins that are not wired yet float and can look like a lit panel. Turn on the Pico's pull-downs, or ignore
  the state until everything is wired.
- Set the drive strength of GP16 to GP19 to 8 or 12 mA. The relays need about 6.4 mA and the default is 4 mA.

## 7. Open questions

**Seen differently in hand and in the photo**

| Question | Stated by the board's owner | Traced from the photo, not metered | Settled by |
|---|---|---|---|
| Is the common LED row ground? | Yes, it is the ground plane | The strip has a gap around it and runs to transistor Q1, so it may be switched | M2 |
| Is point 11 only the button? | Yes, 11 and 14 are only the button | Pad 11 also reaches the right LED through resistor R9, and pad 12 the middle LED through R22 | M5 |

The wiring above works either way.

**To decide**
1. Are the numbers 20, 21, 22 and the pins GP26, GP27, GP28 fine? They are a proposal.
2. Which two joints or wires got the 5 V in the bench run? **No 5 V goes on until this is known.**

**Decided** (2026-12-10)
- The power LED, "the on / off one", is the amber LED. The first test reads it at point 3.
- Point 10 is left out of the build.

**Not known yet**
- The real voltage at every point, and which way round the LEDs sit.
- Whether the AUTO, Hi, Lo order is right (M1).
- Whether amber can really be told apart with points 3, 8 and 9 alone.
- What the timer display looks like, probably `t` and the hours. All 7 segments are wired, so this only needs a
  table entry later. No decimal point has ever been seen lit, and its pad seems to have no trace.
