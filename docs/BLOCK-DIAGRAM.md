# DR-999 rough block diagram (from teardown photos, 2026-12-09)

Rough functional diagram, not a schematic or board layout. Sources: photos of
this unit (display board PH-896A Rev3.0, 2021-04-28, SMD on the back; power board PH-896B) and
the official parts photos on drheaterusa.com (older revisions). Of the photos, only
[display_board_back.jpg](reference/display_board_back.jpg) is in the repo.

- **Solid line or box** = traced from a photo, **not metered**.
- **Dotted line or `?`** = inferred, or an open question.
- **The only metered connection is CN1 pin 1 = ground.**

P1 to P22 are the solder points in [DESIGN.md](DESIGN.md) section 2. There is no P10 or P13.
K1 and K2 in this diagram are the heater's own relays, not the button relays K1 to K4 that we add.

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
    Q1["Q1, LED group select?<br/>base via R11, no wire here"]
    ROW["Upper row of 3 LED joints<br/>common, no wire here"]
    AMB["Amber power LED<br/>read at P3, first test"]
    AUTO["AUTO LED, green<br/>right, lower joint = P20"]
    HI["Hi LED, red<br/>middle, lower joint = P21"]
    LO["Lo LED, red<br/>left, lower joint = P22"]
    SW1["SW1 POWER<br/>P11, P14"]
    SW2["SW2 MODE<br/>P12, P15"]
    ENC["EN1 encoder A / B<br/>P16, P17"]
    IR["IR receiver"]
    TH["Thermistor<br/>2-wire lead"]
    P5["+5 V net<br/>(wire link JP2)"]
    G["GND pour"]
    MCU -->|"P1 to P7"| SEGR --> DSP
    MCU -->|"P8, R14"| Q2
    MCU -->|"P9, R13"| Q3
    MCU -->|"R11"| Q1
    DSP -->|"common, bottom row"| Q2
    DSP -->|"common, top row"| Q3
    SEGR -->|"P3, R23 line, through<br/>a display pin"| AMB
    AMB -->|"cathode"| ROW
    MCU ---|"POWER line"| SW1
    MCU ---|"MODE line"| SW2
    SW1 -.-|"R9, same line? check M5"| AUTO
    SW2 -.-|"R22, same line? check M5"| HI
    MCU -.->|"resistor marked 102"| LO
    AUTO --> ROW
    HI --> ROW
    LO --> ROW
    ROW -.->|"switched? check M2"| Q1
    ROW -.-|"or plain ground? check M2"| G
    P5 ---|R4| SW1
    P5 ---|R17| SW2
    P5 ---|"R15 / R18 pull-ups"| ENC
    ENC --> MCU
    ENC ---|"middle pin"| G
    Q1 -.-> G
    Q2 -.-> G
    Q3 -.-> G
    IR -.-> MCU
    TH -.-> MCU
  end

  HDR ===|"CN1 pin 1 red: GND (metered), P18"| G
  V5 -.-|"CN1 pin 2 black: +5 V? P19"| P5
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
  over U2's upper pin row, labelled roughly R30, R28, R7, R3 (R3 is empty pads, R7 is fitted), R23,
  R21, R8, R5, R6, R14, R13; C12 and a second cap; R35 and R32 (both 000);
  R10, R20, R11, R27 (marked 102), R16; three SOT-23 parts Q1, Q2, Q3; R19 + C10;
  R17, R15, R18, C9 by the encoder; R4, R9, R22 by the knob LEDs.
- Display footprint: two rows of 5 pads (10 pads total), plus 2 pads for the amber LED
  and 3 pads for the IR receiver. 9 resistors run from U2
  toward the display: 7 for segments, plus R14 and R13 for the digit transistors.
- Knob footprint: 3 LEDs (3 joint pairs), two 4-pin switches, encoder (3 pins + 2 lugs).
  The six LED joints sit in two rows between points 14 and 12. One copper strip joins the upper three (the
  common side). The lower three each have their own trace: points 20, 21 and 22.
- One thermistor on a 2-wire lead, glued near CN1. JP2 wire link on the front.

**INFERRED (from the photo, not metered):**
- U2 is the MCU (no separate driver chip seen).
- Common cathode, with Q1-Q3 as NPN switches to ground. Their markings are unread, and Q1's path to
  ground is hidden under the chip.
- The LEDs are scanned as a third "digit" through Q1. Each of the three mode LEDs has its own leg.
- The amber LED's right joint goes to the middle pin of the display's upper row, and from there to R23 (P3). So P3
  should carry the amber LED and one digit segment. Its left joint (cathode) runs to the common LED row, past Q1:
  the board's owner says the same.
- Which LED is which comes from the printing in photos of the front.
- AUTO looks joined to the POWER button through R9, and Hi to the MODE button through R22. The board's
  owner states that points 11 and 14 are only the button. Open: check M5.
- The common LED row looks switched by Q1. The board's owner states that it is the ground plane. Open:
  check M2.
- Pressing a button joins its line to +5 V through R4 or R17, not to ground.
- CN1 pin 2 = +5 V; pins 3-5 = relay Hi, relay Lo, fan (order unknown, not needed).
- What LED7 Alarm is driven by (looks mains-fed on the reference, not from CN1).

## Still unknown
- U2 part number and pinout.
- Which segment resistor is which segment letter (`pico/display_map.py` learns it).
- Exact label of the leftmost segment resistor (R26 or R30). The 102 resistor reads most like R27.
- Second thermistor: the reference board has an on-board bead; none found on Rev3.0.
- CN1 pins 2-5. Pins 3-5 are not used in this project.
- What R7 does, and R10/R20, R19/C10 and R16.
