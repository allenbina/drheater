# Draws docs/reference/full_wiring.png: dividers, button relays, NodeMCU and USB power around the Pico.
from PIL import Image, ImageDraw, ImageFont
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/arial%s.ttf' % ('bd' if b else ''), s)
SIG = ['segment'] * 7 + ['digit select'] * 2 + ['LED group select', 'AUTO LED', 'Hi LED', 'Lo LED']
LEFT, gp = {}, 0
for p in range(1, 21):
    if p in (3, 8, 13, 18): LEFT[p] = 'GND'
    else: LEFT[p] = 'GP%d' % gp; gp += 1
# right side, top to bottom = pins 40 down to 21
RIGHT = ['VBUS', 'VSYS', 'GND', '3V3_EN', '3V3', 'VREF', 'GP28', 'GND', 'GP27', 'GP26', 'RUN', 'GP22', 'GND',
         'GP21', 'GP20', 'GP19', 'GP18', 'GND', 'GP17', 'GP16']
USED_R = {40, 38, 25, 24, 23, 22, 21}
GOLD, GREY, YEL, ORG, PINK, GRN, BLUE, RED, CYAN, LIME = ('#ffc94d', '#dfe3e8', '#ffe600', '#ff8c1a', '#ff5fd2',
    '#6be36b', '#7fd0ff', '#ff4d4d', '#39e0d0', '#b6ff5c')
P, Y0 = 82, 520
Y = lambda r: Y0 + (r - 1) * P
PIN, A, B, RAIL = 1400, 1310, 1220, 880
RPIN, RRAIL, KX0, KX1, OUT = 1890, 2270, 2560, 2760, 3060
W, H = 4660, int(Y(20) + 590)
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

d.text((40, 28), 'Full wiring: Pico, buttons, NodeMCU and USB', font=F(62), fill='white')
d.text((40, 112), 'Pico seen from above, USB port at the top. NodeMCU seen from underneath, USB port at the bottom. Wires that cross are not joined.', font=F(36, False), fill='#c9d1d9')
d.text((40, 162), 'Gold dot = solder joint. Numbers match the solder guide.', font=F(36, False), fill=GOLD)

# boards
d.rectangle([790, Y(1) - 55, 2850, Y(20) + 100], fill='#8a6a3f')
d.rounded_rectangle([PIN - 35, Y(1) - 45, RPIN + 35, Y(20) + 45], 22, fill='#0f6b3c')
d.text(((PIN + RPIN) / 2, Y(10) + P / 2), 'PICO', font=F(70), fill='white', anchor='mm')

# left side: dividers
d.line([RAIL, Y(3), RAIL, Y(19)], fill='black', width=22); d.line([RAIL, Y(3), RAIL, Y(19)], fill=GREY, width=14)
for p in range(1, 21):
    y, n = Y(p), LEFT[p]
    tap = int(n[2:]) - 1 if n != 'GND' else 0
    on = p == 8 or n != 'GND' and tap <= 13
    joint(PIN, y) if on else d.ellipse([PIN - 15, y - 15, PIN + 15, y + 15], fill='#777')
    d.text((PIN + 28, y), '%d  %s' % (p, n), font=F(30), fill='white' if on else '#8fb8a2', anchor='lm')
    if p == 8:
        wire([(RAIL, y), (PIN, y)], GREY, 8); joint(RAIL, y); joint(PIN, y)
    elif 1 <= tap <= 13:
        d.line([B, y, PIN, y], fill=GOLD, width=14)
        d.line([RAIL, y, B, y], fill=GREY, width=5); res(985, 1120, y, '20k', BLUE)
        for x in (RAIL, A, B): joint(x, y)
        c = YEL if tap < 8 else ORG if tap < 10 else PINK
        wire([(470, y - 34), (A - 30, y - 34), (A, y)], c, 6); res(580, 720, y - 34, '10k', c)
        tag(40, y - 34, tap, SIG[tap - 1], c)
wire([(470, Y(19) + 50), (RAIL, Y(19) + 50), (RAIL, Y(19))], 'white', 8); joint(RAIL, Y(19))
tag(40, Y(19) + 50, 18, 'board ground (red wire)', 'white')

# right side pins
for i, n in enumerate(RIGHT):
    p, y, on = 40 - i, Y(i + 1), (40 - i) in USED_R
    joint(RPIN, y) if on else d.ellipse([RPIN - 15, y - 15, RPIN + 15, y + 15], fill='#777')
    d.text((RPIN - 28, y), '%s  %d' % (n, p), font=F(30), fill='white' if on else '#8fb8a2', anchor='rm')

# NodeMCU, underside view: that is where this one's labels are. Pin order read from photos.
NODE_L = ['O16', 'O5', 'O4', 'O0', 'O2', '3V3', 'GND', 'O14', 'O12', 'O13', 'O15', 'RX', 'TX', 'GND', '3V3']
NODE_R = ['ADC', 'GND', 'VBUS', 'NC/IO10', 'NC/IO9', 'NC', 'NC', 'NC', 'NC', 'GND', '3V3', 'EN', 'RST', 'GND', 'VIN']
NL, NR, NY = 4050, 4470, lambda r: Y(r + 1)
TOP1, TOP2, UNDER = Y(1) - 110, Y(1) - 190, NY(15) + 175
d.rounded_rectangle([NL - 35, NY(1) - 150, NR + 35, NY(15) + 70], 22, fill='#1b1d22', outline='#7fb2ea', width=4)
d.text(((NL + NR) / 2, NY(1) - 112), 'NodeMCU', font=F(48), fill='white', anchor='mm')
d.text(((NL + NR) / 2, NY(1) - 66), 'SEEN FROM UNDERNEATH', font=F(30), fill=GOLD, anchor='mm')
mx = (NL + NR) / 2
d.rectangle([mx - 62, NY(15) + 5, mx + 62, NY(15) + 105], fill='#b8bcc2', outline='black', width=3)
d.text((mx, NY(15) + 40), 'USB', font=F(34), fill='black', anchor='mm')
d.text((mx, NY(15) + 78), 'empty', font=F(30), fill='black', anchor='mm')
wire([(PIN, Y(2)), (1300, Y(2)), (1300, TOP1), (3870, TOP1), (3870, NY(11)), (NL, NY(11))], LIME)
wire([(PIN, Y(1)), (1220, Y(1)), (1220, TOP2), (3940, TOP2), (3940, NY(10)), (NL, NY(10))], CYAN)
wire([(RPIN, Y(1)), (3800, Y(1)), (3800, UNDER), (4590, UNDER), (4590, NY(15)), (NR, NY(15))], RED, 10)
wire([(RPIN, Y(3)), (3730, Y(3)), (3730, NY(14)), (NL, NY(14))], GREY, 10)
for pins, x, side, used in ((NODE_L, NL, 'lm', {10, 11, 14}), (NODE_R, NR, 'rm', {15})):
    for k, n in enumerate(pins, 1):
        on = k in used
        joint(x, NY(k)) if on else d.ellipse([x - 13, NY(k) - 13, x + 13, NY(k) + 13], fill='#777')
        d.text((x + (30 if side == 'lm' else -30), NY(k)), n, font=F(38 if on else 28), fill='white' if on else '#8d939c', anchor=side)
for p in (1, 2): joint(PIN, Y(p))
d.text((2010, TOP2 - 28), 'GP0 to O13: Pico sends the heater state', font=F(31), fill=CYAN, anchor='lm')
d.text((2010, TOP1 - 28), 'GP1 to O15: NodeMCU sends commands', font=F(31), fill=LIME, anchor='lm')
d.text((2320, Y(1) - 30), 'VBUS to VIN: 5 V for the NodeMCU', font=F(31), fill='white', anchor='lm')
d.text((2320, Y(3) - 30), 'GND to GND', font=F(31), fill='white', anchor='lm')

# bench-only 5 V to the display board
dash(2130, Y(1), 2130, Y(6), RED); dash(2130, Y(6), OUT, Y(6), RED)
joint(2130, Y(1)); joint(RPIN, Y(1)); joint(RPIN, Y(3))
tag(OUT + 15, Y(6), 19, 'display board +5 V', RED, 33)
d.text((OUT + 83, Y(6) + 42), 'BENCH ONLY, see note 3', font=F(30), fill=RED, anchor='lm')

# USB
ux = (PIN + RPIN) / 2
d.line([ux, 295, ux, Y(1) - 90], fill='black', width=46); d.line([ux, 295, ux, Y(1) - 90], fill='#f2f2f2', width=36)
d.rectangle([ux - 62, Y(1) - 120, ux + 62, Y(1) + 25], fill='#b8bcc2', outline='black', width=3)
d.text((ux, Y(1) - 45), 'USB', font=F(36), fill='black', anchor='mm')
d.rounded_rectangle([ux - 330, 190, ux + 330, 297], 18, fill='#f2f2f2')
d.text((ux, 219), 'USB CABLE GOES HERE', font=F(36), fill='black', anchor='mm')
d.text((ux, 267), 'powers everything. 5 V, 1 A or more', font=F(30, False), fill='black', anchor='mm')

# relays: (name, gpio, pico row, lane x, leg 1 y, leg 4 point, leg 3 point)
REL = [('K4', 'GP19', 16, 1990, Y(8) + 41, (17, 'knob, right pad'), None),
       ('K3', 'GP18', 17, 2070, Y(11) + 41, (16, 'knob, left pad'), None),
       ('K2', 'GP17', 19, 2150, Y(14) + 82, (12, 'MODE, upper pads'), (15, 'MODE, lower pads')),
       ('K1', 'GP16', 20, 2205, Y(18) + 41, (11, 'POWER, upper pads'), (14, 'POWER, lower pads'))]
bot = REL[-1][4] + P
wire([(RRAIL, REL[0][4] + P), (RRAIL, bot)], GREY, 14)
for k, g, row, lane, y1, p4, p3 in REL:
    y2 = y1 + P
    wire([(RPIN, Y(row)), (lane, Y(row)), (lane, y1), (KX0, y1)], GRN); res(2345, 2485, y1, '330', GRN)
    wire([(RRAIL, y2), (KX0, y2)], GREY)
    if not p3:
        wire([(KX1, y2), (KX1 + 45, y2), (KX1 + 45, y2 + 62), (RRAIL, y2 + 62)], GREY); joint(RRAIL, y2 + 62)
    wire([(KX1, y1), (OUT, y1)], GRN); tag(OUT + 15, y1, *p4, PINK if p4[0] < 13 else GRN, 33)
    if p3: wire([(KX1, y2), (OUT, y2)], GRN); tag(OUT + 15, y2, *p3, GRN, 33)
    d.rounded_rectangle([KX0 - 10, y1 - 38, KX1 + 10, y2 + 38], 10, fill='#f4f4f4', outline='black', width=4)
    d.ellipse([KX0 + 38, y1 - 28, KX0 + 54, y1 - 12], fill='black')
    for x, y, t, a in ((KX0, y1, '1', 22), (KX0, y2, '2', 22), (KX1, y1, '4', -22), (KX1, y2, '3', -22)):
        joint(x, y); d.text((x + a, y + 4), t, font=F(27), fill='black', anchor='lm' if a > 0 else 'rm')
    d.text(((KX0 + KX1) / 2, (y1 + y2) / 2), k, font=F(46), fill='black', anchor='mm')
    joint(RRAIL, y2); joint(RPIN, Y(row))
wire([(RPIN, Y(18)), (RRAIL, Y(18))], GREY, 10); joint(RPIN, Y(18)); joint(RRAIL, Y(18))
d.text((2560, Y(7) + 25), 'G3VM-61A1 relays, dot = leg 1', font=F(30), fill='black', anchor='mm')

y = Y(20) + 135
for head, text, col in (
    ('1. Points 11 and 12 each get two wires.', 'One through the 10k on the left, one straight to the relay with no resistor.', PINK),
    ('2. Leave the NodeMCU\'s own USB port empty', 'once it is wired in. Flash it over USB before that, then update it over Wi-Fi.', '#7fb2ea'),
    ('3. Wire 19 is for the bench only.', 'Remove it before the display board goes back on the heater\'s own harness.', RED),
    ('4. Wired to a plugged-in heater: never connect a computer,', 'only a wall charger, closed up inside the case. This ground is live with mains.', RED),
    ('5. Check that the NodeMCU corner pin says VIN.', 'That corner was not in the photos. Do not use its VBUS pin instead.', GOLD),
    ('6. Using the knockoff Pico?', 'Pin 40 is called Vout there. Check it reads 5 V first. Every other pin used here is the same.', GOLD)):
    d.text((40, y), head, font=F(37), fill=col)
    d.text((40 + d.textlength(head, font=F(37)) + 14, y), text, font=F(37, False), fill='white'); y += 62
d.text((40, y + 10), 'The 10k sits inside the wire under heat-shrink. The gray rails are bare wire; everything crossing them must be insulated.',
       font=F(35, False), fill='#c9d1d9')
im.save(ROOT + '/docs/reference/full_wiring.png')
