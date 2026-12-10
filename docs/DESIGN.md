# DR-999 → ESPHome / Home Assistant — design notes

Goal: put an ESP inside the Dr Heater DR-999 so Home Assistant can **read the real
state** (power, mode, setpoint) and **command** it, while the IR remote and the front
panel keep working. Interface to the **front control/display board only** — never
touch the relays or mains side.

Status: unit is disassembled and photographed (§1e). Read strategy decided (§4a): the 2 digits
and the LEDs, 13 taps, no bus sniffing. **Where to solder: §1f.** Everything marked *(verify)* needs a
meter on the board.

---

## 1. What the panel shows (from the old camera project + DR-999 manual)

Source: an earlier camera-based reader and the DR-999 owner's manual.

| Element | What it is | Notes |
|---|---|---|
| Left circle | 2-digit red 7-segment display | Setpoint while adjusting (camera project confirmed it doesn't change with mode). Manual calls it "Room Temperature LED Display" — may show room temp at other times *(verify)*. Also shows timer hours while setting the timer. |
| Amber dot | Power LED | Lit whenever powered on, including sleep/standby. |
| Right knob | Rotary **encoder** (manual: "rotate the encoder knob") with push buttons on its face | Temperature up/down. The two half-moon buttons are presumably POWER and MODE *(verify)*. |
| Mode icon strip on knob | 3 indicator LEDs: eco/auto = **green**, high = red, low = red | Only the *position* separates high vs low. |
| Mode cycle | power-on → sleep → eco/auto → high → low → eco… | Manual names: AUTO / HIGH / LOW. |
| Auto-blank | Whole panel (digits, mode LED, amber) goes dark ~2–4 min after the last press, even while running | This is what killed the camera approach — and it matters here too, see §4. |

Total visible outputs: 2 × 7 seg (+dp) + ~4 discrete LEDs.
Inputs: 2 push buttons + 1 quadrature encoder (2 lines) + IR receiver.

---

## 1b. The actual boards (official replacement-part photos, 2026-11-13)

Photos are on drheaterusa.com (circuit-board parts). They are Dr Heater's, so not in this repo.

**Front Controller Board — SP-896-FCB, silkscreen `PH-896A Rev1.1`, $24.99 (in stock):**
- **MCU: ELAN (EMC) `EM78P330NAKJ`, 28-pin DIP** — 8-bit OTP, cannot be reflashed. 4 MHz crystal (Y1).
- **No separate LED driver chip.** The display is multiplexed straight from the MCU → no
  bus to sniff; read the LED/segment lines (at the DIP pins, very convenient to tap).
- Display `YR-5623S-22`: 2-digit 7-seg (with DPs). Amber 3 mm power LED above it.
- **IR receiver U3 (ECM-A) is on this board**, next to the display.
- **EN1 rotary encoder** with **SW1 POWER** and **SW2 MODE** tact switches inside the knob,
  plus 3 LEDs: AUTO (green), Hi (red), Lo (red). All through-hole.
- A thermistor on a white lead (room temp sensor) and a second epoxy-bead thermistor.
- **CN1: 5-wire harness (1 red + 4 black) to the power board.**

**Back Power Board — SP-896-BPB, `PH-896B`:** big X2 film caps C1/C2 = **capacitive-dropper
(non-isolated) supply** → logic GND is mains-referenced (confirms §4c concerns). Two relays
(Heater Hi → J3, Heater Lo → J5) driven by C945 transistors Q4/Q5, triac BT131 Q6 (fan, J4),
regulator U1, alarm LED7. The 5-pin header matches CN1.

**Implication:** CN1 almost certainly carries VCC, GND, and the MCU's relay-Hi / relay-Lo /
fan drive lines. **Those lines don't blank with the display**, so they're the ideal "is it
heating, and which element" signals. Tap them at CN1 with dividers. *(verify with a meter)*

### 1c. Close read of the front board photo + disassembly video (2026-12-09)

Sources: `reference/dr999_front_controller_board_SP-896-FCB.jpg` (the only image on the
product page; it is already the full-res original, 1701×2533) and the video screenshots
not included here.

- **One board, single-sided.** Display, MCU and knob are all on the PH-896A board
  (video confirms: it comes out as one piece, held by 4 screws, the knob cap pulls off
  first). Back side (drheater6.png) is bare copper traces, no parts; top side has wire
  links JP1–JP5. → Every net is reachable from the back; tracing by eye is realistic.
- **Segment resistors:** a row of 7 resistors (R8, R6, R26, R23, R22, R?, R5) directly
  above the MCU = the 7 segment current-limit resistors. Best place to tap segment
  lines (MCU side of each resistor). DP is probably unused.
- **Digit commons:** the 2 commons probably come straight off MCU pins (no driver
  transistors seen except Q7). `YR-5623S-22`: 0.56" 2-digit; common-anode vs cathode
  unknown → check with a meter's diode mode.
- **Q7 = 2SA733 (PNP)** with R27/R28/R29: likely the IR receiver supply or a common-anode
  driver for the discrete LEDs/amber. *(verify by tracing)*
- **Encoder:** R15/R16/R18/R19 with two 102 (1 nF) caps next to CN1 = pull-ups + RC
  debounce for encoder A/B. Emulate the encoder by pulling these nodes low with optos /
  open-drain, timed like the real quadrature.
- **SW1 POWER / SW2 MODE:** 4-pin tact switches inside the knob, through-hole. Check
  whether they go to GND or to a scanned line.
- **Mode LEDs:** AUTO green, Hi red, Lo red, 5 mm, inside the knob; amber 3 mm above the
  display.
- **IR receiver U3 (ECM-A)** sits right beside the display on this board.
- **Thermistors:** one on a long white twisted lead (room sensor, routed elsewhere in the
  case) and a black epoxy bead (on-board, by the MCU).
- **CN1:** 5-pin, 1 red + 4 black, to the power board.
- R3 is marked OPEN (unpopulated option).

### 1d. MCU notes — ELAN EM78P330N
OTP 8-bit, 28-pin DIP, 4 MHz crystal. A pin table was not retrievable online (the
datasheet hosts block automated fetches). Not needed: on a single-sided board the
LED/button nets can be traced to pins directly. If wanted, download the EM78P330N
product spec manually from emc.com.tw.

### 1e. The actual unit, opened up (user photos, 2026-12-09)

Original photos are not in the repo (they carry GPS data); numbers refer to them (`IMG_6475`–`IMG_6484`): 6475–6477 overall,
6478/6479/6481 power board, 6483/6484 back of the display board. Not yet photographed:
the front of the display board, and a legible shot of U2's marking.

- **This unit's display board is not the bare-copper board from the video.** The back has
  SMD parts: one **20-pin TSSOP (U2)** with the segment resistors (R13, R14, R6, R5, R8,
  R21, R23) in a column against its left pins, date code `2206 13`. A column of segment
  resistors next to a chip means U2 is almost certainly the **MCU itself** (a newer SMD
  revision), not a separate display driver. That agrees with §1b: **no display bus**.
  The marking is unreadable in the photos (three faint lines of etch, the last looks like a
  date/lot code). Not needed for this design.
- **No crystal or resonator on either side of this revision** (front: display, IR
  receiver, knob/LEDs/switches, CN1, wire link JP2, thermistor lead; back: U2, 0805
  passives, three SOT-23 parts). The older reference board had a 4 MHz crystal (Y1); this
  one doesn't, so U2 almost certainly runs from an internal RC oscillator. Its clock isn't
  accessible or needed; only the display scan rate matters, and the Pico can measure that.
- **Display is multiplexed (high confidence, from a subagent read of the photos):** the
  YR-5623S-22 has 10 pads for 2 digits, only 7 segment resistors, and two SOT-23 digit
  drivers (Q2/Q3, markings unread) beside it. Rough diagram: [BLOCK-DIAGRAM.md](BLOCK-DIAGRAM.md).
  Nets to read: 7 segments (8 with DP), 2 digit lines, plus the LEDs (about 10 to 13 total).
  The LEDs are scanned too, as a third "digit" (§1f).
- **Decimal point:** none lit in any of the old camera samples (setpoints 68 and 66, all
  modes), and its pad appears to have no trace (§1f). Do not wire it. **Timer display: deferred.** User's guess is
  that it shows `t#` (t plus hours); no sample photo shows it. All 7 segments are already
  wired, so decoding it later is only a lookup-table change (lowercase `t` = segments
  d, e, f, g); `decode()` in `pico/display_map.py` returns `?` for unknown glyphs.
- **Harness:** 5 solder pads along the top edge of the display board (1 red + 4 black),
  to a 5-pin white header on the power board, held with hot glue.
- **Power board** (silkscreen reads PH-896B or 898B, blurry; 2021 date): SHORI S3H-24-1C
  relay (**24 V coil**), two TO-220 regulators (one marked L7824, one 5 V type), two X2
  film caps, 1N4007s, varistor RV1, fuse F1, AC input J2. Capacitor-fed, so logic ground
  is mains-referenced (§4c applies in full). Headers labelled Heater, Fan, Alarm.
- **CN1 pin 1 (red) = GND, confirmed with a meter (2026-12-09).** The 4 black wires are
  therefore +V plus 3 signals. Photo-based guess (unverified): the black wire next to red is
  the 5 V supply (its trace runs through two 0 Ω links to the IR receiver's power filter);
  the other three are relay Hi / relay Lo / fan drive, order unknown.
- **Voltage warning:** the board has a 24 V rail as well as 5 V. Do **not** assume the red
  harness wire is 5 V. Measure every CN1 pin to the board's logic GND before connecting
  anything. 24 V on a Pico or NodeMCU pin kills it.

### 1f. Solder points (2026-12-09)

Pictures: [solder_guide_1_chip.png](reference/solder_guide_1_chip.png) and
[solder_guide_2_knob.png](reference/solder_guide_2_knob.png), drawn by `tools/make_solder_guide.py`.
**Traced by eye from [display_board_back.jpg](reference/display_board_back.jpg). Only CN1 pad 1 = GND is confirmed on the real
board; beep each point before soldering.** Directions are as in that photo: copper side, display
end up. The Pico pins below are what `pico/display_map.py` expects.

| Tap | Solder to | Signal | Pico |
|---|---|---|---|
| 1-7 | chip end of the 7 segment resistors: the two leftmost (R26 or R30, then R28), R23, R21, R8, R5, R6 | segments, letters unknown (the script learns them) | GP2-GP8 |
| 8 | chip end of R14 (base resistor of Q2) | digit select | GP9 |
| 9 | chip end of R13 (base resistor of Q3) | digit select | GP10 |
| 10 | chip end of R11 (base resistor of Q1) | LED group select | GP11 |
| 11 | POWER switch, upper pad pair | AUTO LED, also POWER side A | GP12 |
| 12 | MODE switch, upper pad pair | Hi LED, also MODE side A | GP13 |
| 13 | right end of the 1k resistor marked 102 (R27 or R37) | Lo LED (least certain trace) | GP14 |

- Every tap has its own divider, which turns 5 V into 3.3 V:

  ```
  board point ---- wire ----[10k]----+---- Pico GPIO
                                     |
                                   [20k]
                                     |
                                    GND
  ```

  One wire per point leaves the heater board. Both resistors can sit next to the Pico.
  All 13 share one ground rail: [perfboard_layout.png](reference/perfboard_layout.png).
- It should not dim the LEDs: each tap draws about 0.17 mA (5 V / 30k), and it is on the chip side
  of the LED's own resistor, so the chip supplies it and the LED current stays the same.
- Taps 11 and 12 also load the button lines with 30k to GND. Check that the real POWER and MODE
  buttons still work once they are connected; if not, use 47k + 91k there.
- **Tap the chip end of the resistors, not the display pads.** With Q1-Q3 as low-side
  switches a lit segment's display pad sits near 2 V, about 1.3 V after the divider: too low.
- The amber LED shares R23's line, so tap 3 during the LED group select is amber.
- Taps 11 and 12 are shared: the chip drives the LED and reads the button on one line. A
  held button can disturb those LED readings.
- **POWER and MODE do not switch to ground.** Each joins its upper pair to its lower pair,
  which goes to +5 V through R4 / R17. The relay goes across the two pairs.
- **The knob does switch to ground:** middle pad = GND, outer pads = A and B.
- **One GND wire is enough:** CN1 pad 1 (red) to Pico GND.
- CN1 pad 2 looks like +5 V: it feeds the pull-ups and the IR receiver. The board has run on the
  bench from a 5 V USB charger (2026-12-10).

## 2. Prior art

Nobody has published an ESPHome/HA mod for any Dr Heater / Dr Infrared model, nor
anything on the PH-896A/B boards or the EM78P330 in an appliance (searched again
2026-12-09: GitHub, HA forum, Reddit, Elektroda, Hackaday). The general technique is well trodden though:

- **Sniffing an LED-driver bus** (TM1668 on spa controllers, AIP650 on FlexiSpot
  desks) with an ESP + small custom ESPHome component — closest analogue.
- **ESPHome `remote_receiver` / `remote_transmitter`** wired (no carrier) into an
  appliance's IR receiver line — common for ACs.
- ESPHome has TM1637/TM1638/MAX7219 *drivers* but not *sniffers*; a sniffer is a
  ~100-line custom component.

So: reuse ESPHome + those patterns; the board-specific decoding is new.

---

## 3. Can a NodeMCU do it? Pin budget

ESP8266 NodeMCU truly free GPIOs: **D1, D2, D5, D6, D7** (5). Usable with caveats:
D0 (no interrupts), D3/D4 (must be high at boot), D8 (must be low at boot), RX.
Realistically **5–8 pins**, none 5 V tolerant.

What it costs to read the display *raw* (tapping LED lines):

| Approach | Lines needed |
|---|---|
| Direct-driven LEDs (unlikely) | ~19 |
| Multiplexed (typical): 8 segments + 2 digit commons + 1 common for the discrete LEDs | **~11** |
| Sniffing a driver-chip bus (TM16xx / AIP650 / HT16K33 etc.) | **2–3** |
| Just the mode/power LEDs | 4 |

Verdict: a NodeMCU **only** works if there's a driver chip with a serial bus to sniff,
or if you give up on the digits. For raw multiplexed sampling use an **ESP32**
(ESP32 DevKit / ESP32-S3: ~20+ GPIOs, much faster, RMT peripheral for IR, same
ESPHome). An I/O expander (MCP23017/PCF8574) is a poor fit: I²C is too slow to catch
multiplex timing reliably. If you must stay on ESP8266, two 74HC165 shift registers
latched on a digit-common edge would work, but an ESP32 costs the same and is simpler.

**DECIDED (2026-12-09): Raspberry Pi Pico + NodeMCU, no purchase.** The Pico (RP2040,
26 GPIO, PIO, no Wi-Fi) does all the fast, pin-hungry work: samples the multiplexed
segment/digit lines, reads the mode/amber LEDs and the CN1 relay-drive lines, and drives
the button/encoder optos. The NodeMCU is only the Wi-Fi bridge running ESPHome.

```
 DR-999 front board ──(dividers, ~14 lines)──▶ Pico ──UART 115200──▶ NodeMCU ──Wi-Fi──▶ HA
                    ◀──(G3VM-61A1 ×4: POWER, MODE, ENC A, ENC B)── Pico ◀── commands ──┘
```

- Link: Pico GP0 (TX) → NodeMCU RX on the swapped UART0 pins (`Serial.swap()`: GPIO13 RX,
  GPIO15 TX) so USB serial stays free; Pico GP1 (RX) ← NodeMCU GPIO15 for commands.
  Common GND, both 3.3 V logic. They are printed D7 and D8 on top (O13/O15 underneath).
- The Pico in use is an RP2040 clone. It differs from an official one only at pin 40 (Vout instead of
  VBUS), 39 (Vin instead of VSYS), 37 (GP23) and 35 (GP29); of those we only use pin 39.
- Protocol (line-based ASCII, full list at the top of `pico/app.py`): Pico →
  `S d=72 lit=1 mode=auto pwr=1` on change + every 5 s; NodeMCU → `C power on` / `C mode high` /
  `C set 72`. The Pico presses, reads the panel and repeats until it matches, then answers
  `A <cmd>`, or `N <cmd> <why>` if it never did.
- Power is only reported off after a command makes a lit panel go dark. Off by hand or by the
  remote looks the same as the auto-blank, so it is not detected; `C check` nudges the knob to
  find out.
- Power: the USB cable goes into the **NodeMCU**. Its USB 5 V pin, printed VV (VU or VBUS on other
  boards, measured 5.06 V), feeds Pico Vin (pin 39), and on the bench also CN1 pad 2 (point 19).
  Remove the point 19 wire before the display board goes back on the heater's harness, which has
  its own 5 V. Leave the Pico's USB port empty while the Vin wire is on. Use a 5 V supply of 1 A
  or more.
- Not the other way round: with USB in the clone, its Vout and Vin only reach 4.08 V, and the NodeMCU
  never joined Wi-Fi, neither from that nor from the Pico's 3V3 pin (2026-12-10).
- Full wiring picture: [full_wiring.png](reference/full_wiring.png), drawn by
  `tools/make_full_wiring.py`.
- ESPHome on the NodeMCU: `nodemcu/drheater.yaml`. Power switch, mode select, temperature number,
  check button, and status sensors. No `climate` entity yet.
- The Pico runs a small loader (`pico/main.py`) that starts `pico/app.py`. The loader never replaces
  itself and can always be reached through the NodeMCU, so a broken `app.py` can be replaced over
  Wi-Fi. `tools/heater.py` on a PC sends commands and new programs.
- Code status (2026-12-10): the Pico code is tested on a PC against a simulated heater
  (`pico/test_*.py`). On the real boards, wired together, commands, updates and recovery from a
  crashing or frozen `app.py` work over Wi-Fi. Reading the display and pressing buttons are untested
  on hardware.

The §4 diagram below predates this decision (ESP32 everywhere); read "ESP32" as
"Pico (I/O) + NodeMCU (Wi-Fi)".

---

## 4. Recommended architecture

```
                  ┌───────────── DR-999 control/display board ──────────────┐
 IR remote ──IR──▶│ IR receiver ─┬─▶ heater MCU ──▶ LED/7-seg (driver?) ──┐ │
                  │              │                                         │ │
                  │   ESP32 ◀────┘ (sniff decoded remote codes)            │ │
                  │   ESP32 ─────▶ inject codes into same line (open-drain)│ │
                  │   ESP32 ◀───── sniff driver bus  OR  sample LED lines ◀┘ │
                  │   (optional) ESP32 ─▶ opto across MODE/POWER buttons     │
                  └──────────────────────────────────────────────────────────┘
                        ESP32 ⇄ Wi-Fi ⇄ ESPHome API ⇄ Home Assistant
```

### 4a. Reading state — the display is the source of truth

Order of preference, decided after teardown:

1. **Driver-chip bus sniff** (2–3 GPIO). If the LEDs are driven by a TM1650 /
   TM1640 / TM1628 / AIP650 / HT1621-class chip, the MCU sends it the exact segment
   bitmap. Sniff CLK/DIO, decode the bytes → digits + LED states. Bonus: TM16xx chips
   also scan keys, so button presses may appear on the same bus.
2. **Multiplexed line sampling** (~11 GPIO, ESP32). Interrupt on each digit-common
   going active, read the 8 segment lines, build a frame. Map segment patterns → digits.
3. **Mode LEDs only** (4 GPIO). Gives power + mode, which is what HA actually
   automates today. Setpoint comes from tracking encoder/IR events instead.

**DECISION (2026-12-09): we don't reverse engineer the board and don't sniff a bus.**
Buttons are already solved (§4b), so the only job is reading state. There is no bus to
read (§1e), and the display lines blank after 2–4 min, so they can't be the primary
source. Read, in this order:

| Signal | Where | Lines | Tells us | Blanks? |
|---|---|---|---|---|
| Relay Hi / relay Lo drive | CN1 | 2 | **heating now, and which element**. Alone it does NOT separate "on, idling at setpoint" from "off" (both read low) | no |
| Fan drive | CN1 | 1 | on vs. off (fan presumably runs whenever the heater is on) *(verify)* | no |
| AUTO / Hi / Lo LEDs, amber LED | board LED nets | 4 | mode and power, while the panel is lit | **yes** |
| 7-seg digits (setpoint) | segment resistors + 2 commons | ~10 | setpoint | **yes** |

**SCOPE (2026-12-09, replaces the phases below):** read the 2 digits and the LEDs at the 13
taps in §1f, and drive 4 inputs. The CN1 relay/fan lines are not wired. Accepted cost: while the
panel is dark the last state is kept, and heating vs idling is not visible.

- **Phase 1 (superseded, see SCOPE):** the 3 CN1 lines + 4 LEDs = 7 inputs on the Pico, plain GPIO,
  no decoding. The CN1 lines give true off / idle / heating-Lo / heating-Hi at all times.
  Mode (auto vs fixed) and power come from the LEDs when lit, otherwise latch the last
  value, otherwise infer from the commands we sent.
- **On-and-idle vs off** is the gap the relay lines can't close. In order of preference:
  (1) the fan line, if the fan stays on whenever the heater is on *(verify: set the setpoint
  below room temp so it idles, see if one CN1 pad stays high)*; (2) latch the mode LEDs
  whenever the panel is lit, since every button, knob or remote press wakes it; (3) any
  Hi/Lo activity proves "on" and corrects a stale "off". Not catchable: a change with no
  keypress (timer expiry, thermal cutout) if the panel doesn't light *(verify)*.
- **Reading the digits (in use):** we don't need to know the scan timing: **read through the
  multiplexing and report when it settles** (decided 2026-12-09):
  1. The Pico samples the ~9 display lines continuously (segments a-g, digit 1, digit 2;
     plus the LED lines separately). Sample at least 10x per digit slot (>= 10-20 kHz).
  2. For each sample, when digit k's line is active, OR that sample's segments into digit
     k's accumulator. Close a window every ~30-60 ms (cover several full scans; widen if
     the scan turns out slow) and turn the two accumulators into a 2-digit reading.
  3. A blank window (nothing active) means the display went dark: keep the last value, never
     treat it as "off".
  4. Report a new setpoint only after the reading has stayed unchanged for ~0.4 s. A knob
     being turned just keeps resetting the wait, so only the final value is reported. If the
     display blinks while adjusting, keep the last stable non-blank value *(verify)*.
  5. the `learn` command (`solve()` in `pico/display_map.py`) works out which tap is which segment, the digit
     order and the polarity from a few numbers you type in. Simulated on a PC only so far.
- *(verify with a meter and the front board powered alone, §6)*: that Hi/Lo/fan really
  are on CN1, their idle levels, whether the fan runs while idling at the setpoint, and
  whether the first button press after a blank only wakes the display (matters for
  sending commands).

**Level shifting:** panel logic is almost certainly 5 V. Use resistor dividers
(e.g. 10k/20k) or a 74LVC245 — never feed 5 V into ESP pins. Tap the MCU side of the
LED resistors, not the LED side, so you get clean logic levels.

**The auto-blank problem:** when the panel blanks after 2–4 min, the LED lines go
dark *even though the heater is still running*. Two consequences:
- Decode "blank" as *unknown / unchanged*, never as *off*. Latch the last good frame.
- Better: find a signal that doesn't blank — the MCU pins driving the relay
  transistors (low/high element, fan). They're on the logic side of the board; read
  them through a divider. That gives true "heating now / which element / fan" and
  shows the heater is still on while the panel is dark. *(verify they're reachable
  from the control board side.)*

### 4b. Commanding it — DECIDED: button/encoder emulation at the PCB

Decision (2026-11-13): drive the panel's own inputs from the Pico, with switches across
POWER and MODE and across the encoder's A/B contacts to step the setpoint. No IR hardware.
The display read-back (§4a) is the state source, so sniffing the remote isn't needed.
Characterize the encoder (detent = 1 or 2 or 4 quadrature edges per step?) with the
analyzer before writing the emulation.

**Switch part (2026-12-09): Omron G3VM-61A1 MOSFET relays, on hand.** 4 needed.

| Relay | Output wired across | Pico pin |
|---|---|---|
| K1 | SW1 POWER, upper pair to lower pair | GP16 |
| K2 | SW2 MODE, upper pair to lower pair | GP17 |
| K3 | EN1 left pad ↔ GND | GP18 |
| K4 | EN1 right pad ↔ GND | GP19 |

- Input: Pico GPIO → ~330 Ω → LED anode (pin 1); LED cathode (pin 2) → Pico GND.
  ≈ 6 mA at 3.3 V (LED Vf ≈ 1.2 V). Check IFT on the datasheet; 5–10 mA is the
  comfortable range. Set the GPIO drive strength to 8 or 12 mA.
- K1 and K2 need their own wire to points 11 and 12, separate from the 10k tap wire.
- Output (pins 3–4): isolated, bidirectional, ~1 Ω on. Polarity-free, so it doesn't
  matter whether the button goes to GND, VCC or a scanned line. No ground connection
  needed for the output side.
- Timing: switches in about 1 ms. Button press = hold ~100 ms. Encoder step = drive the
  A/B quadrature sequence with ~5–10 ms per phase (looks like a slow hand turn; the
  on-board 1 nF RC debounce is fine with that).
- The encoder's middle pin is GND in the photo trace (§1f). *(verify with a beep)*
- These are for **outputs only**. Inputs (segments, LEDs, relay drive lines) stay on
  10k/20k dividers with a shared GND — an opto/SSR on an LED line would steal its current.

The IR option below is kept for reference only. Note it never meant an IR LED: it was a
wire on the receiver's data line, which can be tapped where it lands on the PCB.

### 4b-alt. (not chosen) inject IR electrically

Instead of emulating buttons and the encoder, wire the ESP to the **output pin of the
built-in IR receiver module** (the demodulated data line going into the MCU):

- `remote_receiver` on that pin → HA sees **every physical-remote press** (fixes the
  drift problem from the camera project).
- `remote_transmitter` on the same line, open-drain / through a diode, carrier off
  (`carrier_duty_percent: 100%`) → send POWER / MODE / + / − / TIMER as if from the
  remote, **100% reliable** (no optical path; the Broadlink only landed ~75%).
- Covers every function, including setpoint ± and timer, with 1–2 GPIO.
- The physical remote keeps working untouched.

Check: is the receiver output open-collector with a pull-up (inject by pulling low
through a diode — easy), or push-pull (put a ~1k series resistor between receiver
and MCU, inject on the MCU side). Codes can be captured with ESPHome's
`dump: all` from the line itself — likely NEC.

**Fallback:** PC817 optocoupler across each push button (POWER, MODE). The encoder can
be emulated with two optos across A/B to fake quadrature steps, but IR injection is
much less work.

### 4c. Power for the ESP

**Decided:** separate 5 V USB adapter, wired in internally or passed through a hole.
Still join its GND to the panel's logic GND (the signals need a common reference), and
check the supply type anyway: if the panel logic is mains-referenced, the ESP becomes
mains-referenced once joined, so the "no USB/laptop while plugged in" rule still applies.

- If the control board has a real 5 V rail with headroom (transformer or SMPS),
  feed the dev board VIN. ESP32 Wi-Fi peaks ~300–500 mA — check the regulator.
- Many heaters use a **capacitive-dropper or non-isolated buck**: the logic ground is
  then tied to mains and the rail can only supply tens of mA. In that case use a
  separate HLK-PM01 (5 V 600 mA) module, and **never plug USB into the ESP while
  it's wired to the heater and the heater is plugged in** (that destroys laptop USB
  ports). Flash OTA after the first install.

### 4d. Home Assistant side

ESPHome device exposing:

- `climate` entity (custom template / lambda): `hvac_mode` off/heat,
  `preset` sleep/eco/high/low, `target_temperature` from the decoded display,
  `current_temperature` from an existing room temperature sensor (or an onboard
  one), `hvac_action` from the relay-drive lines or a smart plug's watts.
- `sensor` setpoint, `text_sensor` raw display, `binary_sensor` per LED, `binary_sensor`
  "panel lit".
- `button`s for power/mode/up/down/timer.
- Confirm loop on the ESP itself: send MODE, wait for the LED frame, retry if it
  didn't land. Same idea as the camera confirm loop, but milliseconds instead of
  seconds and with a reliable signal.

This replaces the camera-based reader and the IR blaster scripts.

---

## 5. Teardown checklist (do this first, unplugged)

1. Photograph both sides of the control/display board, plus the connector/harness to
   the main board. Note the wire count and any labels (`5V`, `GND`, `IR`, `K1`, `CLK`…).
2. Read the chip markings: the MCU, and whether there's a separate LED-driver chip
   (TM16xx, AIP650, HT16K33, 74HC595, ULN2003…). This decides §4a option 1 vs 2.
3. Find the IR receiver (3-pin, behind the front window) — note which pin goes to
   the MCU.
4. Identify the power supply type (transformer / SMPS / capacitor-dropper) → §4c.
5. Trace the button and encoder lines to the MCU.
6. Then, powered: a **spare Pico as the logic analyzer** — flash `sigrok-pico`
   (pico-coder/sigrok-pico), use PulseView's "RaspberryPI PICO" driver; up to 21
   channels, streams to PulseView. 10k/20k dividers on every probe (RP2040 is NOT 5 V
   tolerant). The Teensy stays reserved for other projects. Probe the harness and the LED lines while you press buttons. Use an
   isolated (battery laptop) setup or an isolation transformer if the logic is
   mains-referenced. PulseView has decoders for TM1637/I²C/SPI/IR-NEC.

Bring photos back here and we pick the read strategy. (Done: §4a.) Next step is soldering,
§1f. [CN1-CHECKLIST.md](CN1-CHECKLIST.md) covers powering the board on the bench.

## 6. Parts (mostly on hand)

- Raspberry Pi Pico ×2 (one analyzer, one permanent) — on hand
- NodeMCU ESP8266 — on hand
- No isolator needed: for capture, unplug the heater, disconnect CN1, and power the
  front board alone from a 5 V USB supply on CN1's VCC/GND (identify those pins first
  with a meter — confirm the board's logic rail is 5 V). The MCU, display, buttons and
  encoder all run; nothing is mains-referenced; the relay-drive pins can still be
  probed at CN1 with no relays attached.
- Resistors for dividers (10k/20k), a few 1N4148 diodes, 1k resistors
- Omron G3VM-61A1 MOSFET relays ×4 (buttons + encoder) — on hand; 330 Ω resistors ×4
- HLK-PM01 5 V module (if the board's supply is weak)
- Thin wire (30 AWG kynar), Dupont/JST connectors so the mod is removable
