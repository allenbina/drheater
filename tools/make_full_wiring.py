# Draws docs/reference/full_wiring.png: dividers, button relays, mode LEDs, NodeMCU and USB power around the Pico.
from PIL import Image, ImageDraw, ImageFont
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/arial%s.ttf' % ('bd' if b else ''), s)
SIG = ['segment'] * 2 + ['amber LED + segment'] + ['segment'] * 4 + ['digit select'] * 2     # points 1-9. Point 10 is not used
LEFT, gp = {}, 0
for p in range(1, 21):
    if p in (3, 8, 13, 18): LEFT[p] = 'GND'
    else: LEFT[p] = 'GP%d' % gp; gp += 1
# right side, top to bottom = pins 40 down to 21
# The clone in use prints Vout, Vin, GP23 and GP29 where an official Pico has VBUS, VSYS, 3V3_EN and VREF.
RIGHT = ['Vout', 'Vin', 'GND', 'GP23', '3V3', 'GP29', 'GP28', 'GND', 'GP27', 'GP26', 'RUN', 'GP22', 'GND',
         'GP21', 'GP20', 'GP19', 'GP18', 'GND', 'GP17', 'GP16']
USED_R = {39, 38, 34, 33, 32, 31, 25, 24, 23, 22, 21}
# mode LEDs, read as voltages: (pin row, point, label)
MODE = [(7, 22, 'Lo LED, lower left joint'), (9, 21, 'Hi LED, lower middle joint'), (10, 20, 'AUTO LED, lower right joint')]
GOLD, GREY, YEL, ORG, PINK, GRN, BLUE, RED, CYAN, LIME = ('#ffc94d', '#dfe3e8', '#ffe600', '#ff8c1a', '#ff5fd2',
    '#6be36b', '#7fd0ff', '#ff4d4d', '#39e0d0', '#b6ff5c')
P, Y0 = 82, 520
Y = lambda r: Y0 + (r - 1) * P
PIN, A, B, RAIL = 1400, 1310, 1220, 880
RPIN, RRAIL, KX0, KX1, OUT = 1890, 2270, 2560, 2760, 3060
A2, B2, RAIL2 = 1980, 2070, 2410             # mode LED dividers, right of the Pico
W, H = 4720, int(Y(20) + 650)
im = Image.new('RGB', (W, H), '#15181c'); d = ImageDraw.Draw(im)

def wire(pts, col, w=7):
    d.line(pts, fill='black', width=w + 6, joint='curve'); d.line(pts, fill=col, width=w, joint='curve')
def dash(x0, y0, x1, y1, col):
    n = max(1, int((abs(x1 - x0) + abs(y1 - y0)) / 30))
    for i in range(n):
        a, b = i / n, (i + .6) / n
        wire([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], col, 8)
def joint(x, y, r=15): d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD, outline='black', width=2)
def res(x0, x1, y, text, col):
    d.rounded_rectangle([x0, y - 21, x1, y + 21], 12, fill=col, outline='black', width=3)
    d.text(((x0 + x1) / 2, y), text, font=F(27), fill='black', anchor='mm')
def tag(x, y, n, text, col, size=30):
    d.ellipse([x, y - 27, x + 54, y + 27], fill=col); d.text((x + 27, y), str(n), font=F(29), fill='black', anchor='mm')
    d.text((x + 68, y), text, font=F(size, False), fill='white', anchor='lm')

d.text((40, 28), 'Full wiring: Pico, buttons, LEDs, NodeMCU and USB', font=F(62), fill='white')
d.text((40, 112), 'Pico seen from above, USB port at the top. NodeMCU seen from above, USB port at the bottom. Wires that cross are not joined.', font=F(36, False), fill='#c9d1d9')
d.text((40, 162), 'Gold dot = solder joint. Numbers match the solder guides. Nothing has been tried on the display board yet.', font=F(36, False), fill=GOLD)

# boards
d.rectangle([790, Y(1) - 55, 2850, Y(20) + 100], fill='#8a6a3f')
d.rounded_rectangle([PIN - 35, Y(1) - 45, RPIN + 35, Y(20) + 45], 22, fill='#0f6b3c')
d.text(((PIN + RPIN) / 2, Y(10) + P / 2), 'PICO', font=F(70), fill='white', anchor='mm')

# left side: dividers
d.line([RAIL, Y(4), RAIL, Y(17)], fill='black', width=22); d.line([RAIL, Y(4), RAIL, Y(17)], fill=GREY, width=14)
for p in range(1, 21):
    y, n = Y(p), LEFT[p]
    tap = int(n[2:]) - 1 if n != 'GND' else 0
    on = p == 8 or n != 'GND' and tap <= 9
    joint(PIN, y) if on else d.ellipse([PIN - 15, y - 15, PIN + 15, y + 15], fill='#777')
    d.text((PIN + 28, y), '%d  %s' % (p, n), font=F(30), fill='white' if on else '#8fb8a2', anchor='lm')
    if p == 8:
        wire([(RAIL, y), (PIN, y)], GREY, 8); joint(RAIL, y); joint(PIN, y)
    elif 1 <= tap <= 9:
        d.line([B, y, PIN, y], fill=GOLD, width=14)
        d.line([RAIL, y, B, y], fill=GREY, width=5); res(985, 1120, y, '20k', BLUE)
        for x in (RAIL, A, B): joint(x, y)
        c = YEL if tap < 8 else ORG
        wire([(470, y - 34), (A - 30, y - 34), (A, y)], c, 6); res(580, 720, y - 34, '10k', c)
        tag(40, y - 34, tap, SIG[tap - 1], c)
        if tap == 3: d.text((108, y - 2), 'FIRST TEST', font=F(26), fill=GOLD, anchor='lm')
wire([(470, Y(17)), (RAIL, Y(17))], 'white', 8); joint(RAIL, Y(17))
tag(40, Y(17), 18, 'board ground (red wire)', 'white')

# right side pins
for i, n in enumerate(RIGHT):
    p, y, on = 40 - i, Y(i + 1), (40 - i) in USED_R
    joint(RPIN, y) if on else d.ellipse([RPIN - 15, y - 15, RPIN + 15, y + 15], fill='#777')
    d.text((RPIN - 28, y), '%s  %d' % (n, p), font=F(30), fill='white' if on else '#8fb8a2', anchor='rm')

# right side: mode LED dividers
d.line([RAIL2, Y(7), RAIL2, Y(10)], fill='black', width=22); d.line([RAIL2, Y(7), RAIL2, Y(10)], fill=GREY, width=14)
wire([(RPIN, Y(8)), (RAIL2, Y(8))], GREY, 8); joint(RPIN, Y(8)); joint(RAIL2, Y(8))
for row, n, text in MODE:
    y = Y(row)
    d.line([RPIN, y, B2, y], fill=GOLD, width=14)
    d.line([B2, y, RAIL2, y], fill=GREY, width=5); res(2165, 2300, y, '20k', BLUE)
    for x in (RPIN, A2, B2, RAIL2): joint(x, y)
    wire([(OUT, y - 34), (A2 + 30, y - 34), (A2, y)], PINK, 6); res(2590, 2730, y - 34, '10k', PINK)
    tag(OUT + 15, y - 34, n, text, PINK, 33)

# NodeMCU from above, labels as printed on the one in use. VV is the USB's 5 V (VU on some boards).
NODE_L = ['A0', 'GND', 'VV', 'S3', 'S2', 'S1', 'SC', 'SO', 'SK', 'GND', '3V3', 'EN', 'RST', 'GND', 'Vin']
NODE_R = ['D0', 'D1', 'D2', 'D3', 'D4', '3V3', 'GND', 'D5', 'D6', 'D7', 'D8', 'RX', 'TX', 'GND', '3V3']
NL, NR, NY = 4050, 4470, lambda r: Y(r + 1)
TOP1, TOP2 = Y(1) - 110, Y(1) - 190
d.rounded_rectangle([NL - 35, NY(1) - 150, NR + 35, NY(15) + 70], 22, fill='#1b1d22', outline='#7fb2ea', width=4)
d.text(((NL + NR) / 2, NY(1) - 112), 'NodeMCU', font=F(48), fill='white', anchor='mm')
d.text(((NL + NR) / 2, NY(1) - 66), 'SEEN FROM ABOVE', font=F(30), fill=GOLD, anchor='mm')
def usb_empty(x, y):
    d.rectangle([x - 62, y, x + 62, y + 100], fill='#b8bcc2', outline='black', width=3)
    d.text((x, y + 34), 'USB', font=F(34), fill='black', anchor='mm')
    d.text((x, y + 72), 'empty', font=F(30), fill='black', anchor='mm')
mx, uy = (NL + NR) / 2, NY(15) + 70
d.line([mx, uy, mx, uy + 150], fill='black', width=46); d.line([mx, uy, mx, uy + 150], fill='#f2f2f2', width=36)
d.rectangle([mx - 62, uy - 60, mx + 62, uy + 50], fill='#b8bcc2', outline='black', width=3)
d.text((mx, uy - 5), 'USB', font=F(36), fill='black', anchor='mm')
d.rounded_rectangle([mx - 330, uy + 140, mx + 330, uy + 247], 18, fill='#f2f2f2')
d.text((mx, uy + 169), 'USB CABLE GOES HERE', font=F(36), fill='black', anchor='mm')
d.text((mx, uy + 217), 'powers everything. 5 V, 1 A or more', font=F(30, False), fill='black', anchor='mm')
usb_empty((PIN + RPIN) / 2, Y(1) - 75)
wire([(PIN, Y(1)), (1300, Y(1)), (1300, TOP1), (4580, TOP1), (4580, NY(10)), (NR, NY(10))], CYAN)
wire([(PIN, Y(2)), (1220, Y(2)), (1220, TOP2), (4650, TOP2), (4650, NY(11)), (NR, NY(11))], LIME)
wire([(RPIN, Y(2)), (3800, Y(2)), (3800, NY(3)), (NL, NY(3))], RED, 10)
wire([(RPIN, Y(3)), (3730, Y(3)), (3730, NY(14)), (NL, NY(14))], GREY, 10)
for pins, x, side, used in ((NODE_L, NL, 'lm', {3, 14}), (NODE_R, NR, 'rm', {10, 11})):
    for k, n in enumerate(pins, 1):
        on = k in used
        joint(x, NY(k)) if on else d.ellipse([x - 13, NY(k) - 13, x + 13, NY(k) + 13], fill='#777')
        d.text((x + (30 if side == 'lm' else -30), NY(k)), n, font=F(38 if on else 28), fill='white' if on else '#8d939c', anchor=side)
for p in (1, 2): joint(PIN, Y(p))
d.text((2010, TOP1 - 28), 'GP0 to D7: Pico sends the heater state', font=F(31), fill=CYAN, anchor='lm')
d.text((2010, TOP2 - 28), 'GP1 to D8: NodeMCU sends commands', font=F(31), fill=LIME, anchor='lm')
d.text((2320, Y(2) - 30), 'Vin to VV: 5 V for the Pico', font=F(31), fill='white', anchor='lm')
d.text((2320, Y(3) - 30), 'GND to GND', font=F(31), fill='white', anchor='lm')

# bench-only 5 V to the display board
Y19 = Y(4) + 50
dash(2130, Y(2), 2130, Y19, RED); dash(2130, Y19, OUT, Y19, RED)
joint(2130, Y(2)); joint(RPIN, Y(2)); joint(RPIN, Y(3))
tag(OUT + 15, Y19, 19, '+5 V? NOT CONFIRMED', RED, 33)
d.text((OUT + 83, Y19 + 42), 'do not connect yet, see note 3', font=F(30), fill=RED, anchor='lm')

# relays: (name, gpio, pico row, lane x, leg 1 y, leg 4 point, leg 3 point)
REL = [('K4', 'GP19', 16, 1990, Y(11) + 33, (17, 'knob, right pad'), None),
       ('K3', 'GP18', 17, 2070, Y(14) + 16, (16, 'knob, left pad'), None),
       ('K2', 'GP17', 19, 2150, Y(17), (12, 'MODE, upper pads'), (15, 'MODE, lower pads')),
       ('K1', 'GP16', 20, 2205, Y(19) + 24, (11, 'POWER, upper pads'), (14, 'POWER, lower pads'))]
bot = REL[-1][4] + P
wire([(RRAIL, REL[0][4] + P), (RRAIL, bot)], GREY, 14)
for k, g, row, lane, y1, p4, p3 in REL:
    y2 = y1 + P
    wire([(RPIN, Y(row)), (lane, Y(row)), (lane, y1), (KX0, y1)], GRN); res(2345, 2485, y1, '330', GRN)
    wire([(RRAIL, y2), (KX0, y2)], GREY)
    if not p3:
        wire([(KX1, y2), (KX1 + 45, y2), (KX1 + 45, y2 + 62), (RRAIL, y2 + 62)], GREY); joint(RRAIL, y2 + 62)
    wire([(KX1, y1), (OUT, y1)], GRN); tag(OUT + 15, y1, *p4, GRN, 33)
    if p3: wire([(KX1, y2), (OUT, y2)], GRN); tag(OUT + 15, y2, *p3, GRN, 33)
    d.rounded_rectangle([KX0 - 10, y1 - 38, KX1 + 10, y2 + 38], 10, fill='#f4f4f4', outline='black', width=4)
    d.ellipse([KX0 + 38, y1 - 28, KX0 + 54, y1 - 12], fill='black')
    for x, y, t, a in ((KX0, y1, '1', 22), (KX0, y2, '2', 22), (KX1, y1, '4', -22), (KX1, y2, '3', -22)):
        joint(x, y); d.text((x + a, y + 4), t, font=F(27), fill='black', anchor='lm' if a > 0 else 'rm')
    d.text(((KX0 + KX1) / 2, (y1 + y2) / 2), k, font=F(46), fill='black', anchor='mm')
    joint(RRAIL, y2); joint(RPIN, Y(row))
wire([(RPIN, Y(18)), (RRAIL, Y(18))], GREY, 10); joint(RPIN, Y(18)); joint(RRAIL, Y(18))
d.text((2835, Y(10) + 46), 'G3VM-61A1 relays, dot = leg 1', font=F(29), fill='black', anchor='rm')

y = Y(20) + 135
for head, text, col in (
    ('1. Points 20, 21 and 22 go to the analog pins GP26, GP27 and GP28.', 'Not to Pico GP20, GP21 and GP22.', PINK),
    ('2. USB goes into the NodeMCU only.', 'Take the Vin wire off before you ever plug USB into the Pico.', '#7fb2ea'),
    ('3. Wire 19: do not connect until its joint is confirmed.', 'Bench only: remove it before the board goes back on the heater\'s own harness.', RED),
    ('4. NOT approved for use inside the heater yet. Wired to a plugged-in heater: never connect a computer,', 'only a wall charger, closed up inside the case. This ground is live with mains.', RED),
    ('5. Do not use SK, SO, SC, S1, S2 or S3 on the NodeMCU.', 'They belong to its memory chip.', GOLD),
    ('6. Other boards print other names.', 'VV may say VU or VBUS: it should read about 5 V. On an official Pico, Vin is called VSYS.', GOLD),
    ('7. First test: only points 3 and 18, then 5 V last.', 'Point 3 is the amber LED plus one digit segment (from photo). There is no point 10 or 13.', YEL)):
    d.text((40, y), head, font=F(37), fill=col)
    d.text((40 + d.textlength(head, font=F(37)) + 14, y), text, font=F(37, False), fill='white'); y += 62
d.text((40, y + 10), 'The 10k sits inside the wire under heat-shrink. The gray rails are bare wire; everything crossing them must be insulated.',
       font=F(35, False), fill='#c9d1d9')
im.save(ROOT + '/docs/reference/full_wiring.png')
