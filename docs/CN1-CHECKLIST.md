# CN1 meter checklist

Goal: find out what each of the 5 harness wires does, and whether the relay-Hi, relay-Lo
and fan lines are on it (DESIGN.md §4a). Nothing here needs the Pico or NodeMCU.

Tools: multimeter (continuity and diode mode, DC volts), 5 V USB supply with a cut-open
cable or breakout (not a computer port), clip leads, pen and paper.

**Update 2026-12-09:** CN1 pins 3-5 are no longer needed (DESIGN.md §4a SCOPE). What still matters
here is confirming pin 2 = +5 V before the bench test. Solder points: DESIGN.md §1f.

## Rules
- **Heater unplugged for Parts 1 and 2.** Let it sit a few minutes.
- Do **not** power the power board while it is open. The low-voltage side is mains-referenced.
- Do **not** assume the red wire is 5 V, or even positive. It may be GND (the widest plane on
  the display board's back runs to the red wire's pad, which suggests GND). The power board
  also has a 24 V rail. Reverse polarity or 24 V can kill the MCU.
- Unplug the harness from the power board and leave it unplugged from Part 2 on.

## Part 1: power board, unplugged (continuity only)
Header on the power board where the harness plugs in. Number the pins 1 to 5 from the red wire's pin.

1. Find the power board's logic GND: continuity from the negative leg of the big electrolytic
   cap, or the middle pin of the regulators (TO-220 pin 2), to each header pin.
2. Find the 5 V rail: the regulator that is not marked 7824 (should be a 5 V part, check the
   print). Its right-hand pin (output) is 5 V. Continuity from that pin to each header pin.
3. Find the 24 V rail: output pin of the 7824, same test.
4. Relay transistors Q4 and Q5 (C945) and the fan triac Q6 (BT131): check which header pins
   go through a resistor to Q4/Q5 base and to the triac gate. Diode mode across a pin and GND
   is also fine: a base resistor to a transistor reads a little over 0.6 V one way.

5. Confirm on the display board too: continuity from the red pad (and the widest copper plane)
   to the crystal's metal case, the decoupling cap leg next to the MCU, or the LED common. If
   the power-board result and this one agree, you have GND.

Write down for each header pin: GND / 5 V / 24 V / goes to Q4 base / Q5 base / triac gate / other.

| Pin | Wire | Function | Evidence |
|---|---|---|---|
| 1 | red | **GND (confirmed 2026-12-09)** | beeps to the regulator tab |
| 2 | black | probably +5 V, not metered | photo trace: feeds the pull-ups and IR receiver |
| 3 | black | | |
| 4 | black | | |
| 5 | black | | |

If any pin turns out to be 24 V, stop before Part 2. The display board must not be
powered from it.

## Part 2: display board alone, powered from 5 V
Only if Part 1 shows a 5 V pin and a GND pin.

1. Heater unplugged, harness off the power board. Display board still in its housing or laid
   flat on something non-conductive.
2. Connect the 5 V USB supply to the 5 V pad and GND pad you identified (top edge pads of the
   display board). Check polarity twice, and check with the meter before connecting the board.
3. The display should light. Note how long until it blanks (stopwatch).
4. With the meter's black lead on GND, read DC volts on each of the other 3 pads, panel lit
   and panel off (power button), and in each mode (press MODE).
5. Fill the table.

| Pad | Panel off | Auto | Hi | Lo | Idle level |
|---|---|---|---|---|---|
| (relay Hi?) | | | | | |
| (relay Lo?) | | | | | |
| (fan?) | | | | | |

6. Let the panel blank by itself and read the three pads again. They are the signals we want:
   they must not change when the display blanks. Write down the result.
7. After a blank, press MODE once and watch whether the mode changed or the display only
   woke up. Press it again and note what happens. This decides how the Pico must send commands.

Record: the filled tables, the blank result, and the wake behavior of the first press.

## Not covered
- Whether the fan runs while the heater idles at the setpoint. That needs the whole heater
  running, so it comes later with isolation: either a battery meter on the pads with the
  mains side fully insulated, or an isolation transformer. We can leave it for after Phase 1
  works, because the relay lines alone already give heating, idle and off.
