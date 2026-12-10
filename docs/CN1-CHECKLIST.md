# Bench power checklist

CN1 is the 5-wire harness of the display board. Goal: run the display board alone on the bench from 5 V,
safely, for checks M6 and the one-LED test in [DESIGN.md](DESIGN.md) section 4.

Tools: a multimeter (beep, resistance, diode mode, DC volts), clip leads, and a 5 V USB **wall charger** with
a cut-open cable or a breakout. Not a computer port.

## Rules
- **Heater unplugged, harness off the power board, the whole time.** Let it sit a few minutes first.
- Never power the power board while it is open. Its low-voltage side is live with mains.
- The power board also has 24 V. Reverse polarity or 24 V can kill the display board.

## What we know about the pads

| Pad | Wire | What it is | How we know |
|---|---|---|---|
| 1 (point 18) | red | **ground** | confirmed with a meter: beeps to the regulator tab |
| 2 (point 19) | black, next to red | probably +5 V | traced from a photo, not metered |
| 3, 4, 5 | black | not needed, leave them alone | |

**Red is ground here, not plus.**
Picture of the power board end: [ground points](reference/power_board_probe_points.png).

The board has already run on the bench from a 5 V charger (2026-12-10). Which joints were used was not
written down. If you still know, note it here: ______

## Steps
1. Unpowered: do checks **M1 to M5** in [DESIGN.md](DESIGN.md) section 4. M3 (no solder bridges) and M4 (is
   point 19 the 5 V pad) must be right before any power.
2. Lay the display board flat on something that does not conduct.
3. Meter the charger: it must read about 5 V. Find its plus and minus.
4. Minus to point 18, plus to point 19. Check twice, then plug the charger in.
5. The display should light. If it does not, or anything gets warm, unplug at once.
6. Do check **M6**: the voltage at a lit LED.
7. Note how long until the panel goes dark. Then press MODE once: does the mode change, or does the panel only
   wake up?
8. Unplug the charger, then do check **M7** before the relay wires go on.

Never connect the charger to the display board and the heater's harness at the same time.
