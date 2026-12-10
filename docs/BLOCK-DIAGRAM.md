# DR-999 rough block diagram (from teardown photos, 2026-12-09)

Rough functional diagram, not a schematic or board layout. Sources: photos of
this unit (display board PH-896A Rev3.0, 2021-04-28, SMD on the back; power board PH-896B) and
the official parts photos on drheaterusa.com (older revisions). Only
[display_board_back.jpg](reference/display_board_back.jpg) is in the repo. Solid lines/boxes = seen in a photo. Dashed lines or `?` = inferred.

**Display board nets updated 2026-12-09** from a trace of the copper in that photo.
Traced by eye, not metered, except CN1 pin 1 = GND. Solder points: [DESIGN.md](DESIGN.md) §1f.

```mermaid
flowchart LR
  subgraph PWR["Power board PH-896B"]
    direction TB
    AC["J2 AC in (L/N)<br/>F1 fuse, RV1 varistor"]
    DROP["Cap dropper<br/>C1/C2 X2 film caps, R1 bleeder"]
    RECT["1N4007 rectifier + TVS P6KE30CA<br/>220 uF bulk caps"]
    V24["7824 -> +24 V<br/>(relay coils)"]
    V5["5 V regulator U1<br/>470 uF/16 V"]
    Q4["Q4 C945"]
    Q5["Q5 C945"]
    K1["Relay Hi SHORI S3H-24-1C<br/>-> J3 Heater Hi"]
    K2["Relay Lo SHORI 24 V<br/>-> J5 Heater Lo"]
    Q6["Q6 BT131 triac<br/>-> J4 Fan"]
    ALM["LED7 Alarm<br/>(mains-fed via C16 / R36 / 1N4007?)"]
    HDR["5-pin header<br/>(to CN1)"]
    AC --> DROP --> RECT --> V24
    RECT --> V5
    V24 --> K1
    V24 --> K2
    Q4 --> K1
    Q5 --> K2
    AC --> K1
    AC --> K2
    AC --> Q6
    AC -.-> ALM
  end

  subgraph DISP["Display board PH-896A Rev3.0"]
    direction TB
    MCU["U2 20-pin TSSOP, MCU?<br/>(marking unreadable)"]
    SEGR["7 segment resistors<br/>2 leftmost, R23, R21, R8, R5, R6"]
    DSP["YR-5623S-22, 2 digits<br/>DP pad has no trace"]
    Q2["Q2, digit select<br/>base via R14"]
    Q3["Q3, digit select<br/>base via R13"]
    Q1["Q1, LED group select<br/>base via R11"]
    AMB["Amber LED"]
    AUTO["AUTO LED"]
    HI["Hi LED"]
    LO["Lo LED"]
    SW1["SW1 POWER"]
    SW2["SW2 MODE"]
    ENC["EN1 encoder A / B"]
    IR["IR receiver"]
    TH["Thermistor<br/>2-wire lead"]
    P5["+5 V net<br/>(wire link JP2)"]
    G["GND pour"]
    MCU --> SEGR --> DSP
    MCU -->|R14| Q2
    MCU -->|R13| Q3
    MCU -->|R11| Q1
    DSP -->|"common, bottom row"| Q2
    DSP -->|"common, top row"| Q3
    SEGR -->|"R23 line"| AMB --> Q1
    MCU ---|"POWER line"| SW1
    MCU ---|"MODE line"| SW2
    SW1 ---|"R9, same line"| AUTO --> Q1
    SW2 ---|"R22, same line"| HI --> Q1
    MCU -->|"1k marked 102"| LO --> Q1
    P5 ---|R4| SW1
    P5 ---|R17| SW2
    P5 ---|"R15 / R18 pull-ups"| ENC
    ENC --> MCU
    ENC ---|"middle pin"| G
    Q1 --> G
    Q2 --> G
    Q3 --> G
    IR -.-> MCU
    TH -.-> MCU
  end

  HDR ===|"CN1 pin 1 red: GND (confirmed)"| G
  V5 -.-|"CN1 pin 2 black: +5 V?"| P5
  MCU -.->|"CN1 pin 3-5 black: relay Hi?"| Q4
  MCU -.->|"CN1 pin 3-5 black: relay Lo?"| Q5
  MCU -.->|"CN1 pin 3-5 black: fan?"| Q6
```

## Legend

**SAW (in a photo of this unit or the reference board):**
- Power board: AC input J2, fuse F1, varistor RV1, two X2 film caps, 1N4007 diodes,
  P6KE30CA, 220 uF electrolytics, L7824 and a second TO-220 regulator, 470 uF/16 V cap,
  SHORI S3H-24-1C relay(s), Heater Hi / Heater Lo / Fan / Alarm headers, 5-pin header
  with red + 4 black wires. Q4/Q5 C945, Q6 BT131, LED7, C16, R36 are read from the
  reference photo; this unit's board looks the same but was not checked part by part.
- Display board back : U2 20-pin TSSOP; a row of small resistors
  over U2's upper pin row, labelled roughly R30, R28, R7, R3 (empty pads), R23 or R22,
  R21, R8, R5, R6, R14, R13; C12 and a second cap; R35 and R32 (both 000);
  R10, R20, R11, R37 (102), R16; three SOT-23 parts Q1, Q2, Q3; R19 + C10;
  R17, R15, R18, C9 by the encoder; R4, R9, R?2 by the knob LEDs.
- Display footprint: two rows of 5 pads (10 pads total), plus 2 pads for the amber LED
  and 3 pads for the IR receiver. 9 resistors run from U2
  toward the display: 7 for segments, plus R14 and R13 for the digit transistors.
- Knob footprint: 3 LEDs (3 pad pairs), two 4-pin switches, encoder (3 pins + 2 lugs).
- One thermistor on a 2-wire lead, glued near CN1. JP2 wire link on the front.

**INFERRED (from the copper trace, not metered):**
- U2 is the MCU (no separate driver chip seen).
- Common cathode, with Q1-Q3 as NPN low-side switches: their emitters sit on the GND pour.
- The LEDs are scanned as a third "digit" through Q1. Amber shares the R23 segment line.
- AUTO shares the chip line that reads POWER, and Hi shares the one that reads MODE. Pressing
  a button joins that line to +5 V through R4 or R17, not to ground.
- CN1 pin 2 = +5 V; pins 3-5 = relay Hi, relay Lo, fan (order unknown, not needed).
- What LED7 Alarm is driven by (looks mains-fed on the reference, not from CN1).

## Still unknown
- U2 part number and pinout.
- Which segment resistor is which segment letter (`tools/display_map.py` learns it).
- Exact labels of the leftmost segment resistor (R26 or R30) and the 102 resistor (R27 or R37).
- Second thermistor: the reference board has an on-board bead; none found on Rev3.0.
- CN1 pins 2-5, and whether the relay/fan lines are steady or pulsed.
- Function of R7, R10/R20, R19/C10 and R16.
