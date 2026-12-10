**Old notes. Not needed to build this, and not kept up to date.** Sections 1b to 1d are about an older board
(Rev1.1), not the display board in this heater (Rev3.0). The rest are ideas that were dropped or replaced.
The text is unchanged, so section numbers and tap numbers in it mean an older version of the notes.
**Do not solder or wire from this page.** Use [DESIGN.md](DESIGN.md).

# Archive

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

---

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

---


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

---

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

---

# The old harness checklist

Dropped: harness pins 3 to 5 are not needed, and several of the parts it asks for cannot be reached.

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
