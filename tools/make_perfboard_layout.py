# Draws docs/reference/perfboard_layout.png: the 12 dividers. Points 1-9 on the left of the Pico,
# points 20-22 (mode LEDs, read as voltages) on the right.
from PIL import Image, ImageDraw, ImageFont
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/arial%s.ttf' % ('bd' if b else ''), s)
SIG = ['segment'] * 2 + ['amber + segment'] + ['segment'] * 4 + ['digit select'] * 2     # points 1-9. Point 10 is not used
MODE = {7: (22, 'Lo LED', 34, 'GP28'), 9: (21, 'Hi LED', 32, 'GP27'), 10: (20, 'AUTO LED', 31, 'GP26')}   # by row
PINS = {3: 'GND', 8: 'GND', 13: 'GND', 18: 'GND'}
gp = 0
for p in range(1, 21):
    if p not in PINS: PINS[p] = 'GP%d' % gp; gp += 1
P, Y0 = 82, 290                              # hole pitch, first pin
Y = lambda p: Y0 + (p - 1) * P
PIN, A, B, RAIL = 1400, 1310, 1220, 880      # x of Pico pin, wire hole, 20k hole, rail
PIN2, A2, B2, RAIL2 = 1830, 1915, 2000, 2340  # the same on the right side
im = Image.new('RGB', (3200, Y(20) + 295), '#15181c'); d = ImageDraw.Draw(im)
d.text((40, 28), '12 resistor pairs: 9 on the left, 3 on the right', font=F(50), fill='white')
d.text((40, 98), 'Seen from above, Pico USB port at the top. Planned, not tried on the board yet.', font=F(31, False), fill='#c9d1d9')
d.text((40, 142), 'Gold = joined with solder on the underside.', font=F(31, False), fill='#ffc94d')
d.rectangle([755, Y(1) - 55, 2465, Y(20) + 55], fill='#8a6a3f')
for y in range(1, 21):
    for x in [*range(RAIL - 85, PIN + 1, 85), *range(A2, RAIL2 + 86, 85)]: d.ellipse([x - 6, Y(y) - 6, x + 6, Y(y) + 6], fill='#5d4526')
d.rounded_rectangle([PIN - 35, Y(1) - 45, PIN2 + 35, Y(20) + 45], 22, fill='#0f6b3c')
d.rectangle([1540, Y(1) - 62, 1690, Y(1) + 25], fill='#b8bcc2'); d.text((1615, Y(1) - 18), 'USB', font=F(30), fill='black', anchor='mm')
d.text((1700, Y(15) + 41), 'PICO', font=F(62), fill='white', anchor='mm')
for x, a, b in ((RAIL, 4, 17), (RAIL2, 7, 10)):
    d.line([x, Y(a), x, Y(b)], fill='black', width=22); d.line([x, Y(a), x, Y(b)], fill='#dfe3e8', width=14)

def res(x0, x1, y, text, col):
    d.rounded_rectangle([x0, y - 19, x1, y + 19], 12, fill=col, outline='black', width=3)
    d.text(((x0 + x1) / 2, y), text, font=F(25), fill='black', anchor='mm')

for p in range(1, 21):
    y, n = Y(p), PINS[p]
    tap = int(n[2:]) - 1 if n != 'GND' else 0
    used, on = 1 <= tap <= 9, 1 <= tap <= 9 or p == 8
    d.ellipse([PIN - 15, y - 15, PIN + 15, y + 15], fill='#ffc94d' if on else '#777')
    d.text((PIN + 30, y), '%d  %s' % (p, n), font=F(29), fill='white' if on else '#8fb8a2', anchor='lm')
    if n == 'GND':
        if p == 8:
            d.line([RAIL, y, PIN, y], fill='black', width=14); d.line([RAIL, y, PIN, y], fill='#dfe3e8', width=8)
            d.text((1120, y - 26), 'rail to GND, pin 8', font=F(25), fill='black', anchor='mm')
            for x in (RAIL, PIN): d.ellipse([x - 15, y - 15, x + 15, y + 15], fill='#ffc94d')
    elif used:
        d.line([B, y, PIN, y], fill='#ffc94d', width=14)
        d.line([RAIL, y, B, y], fill='#dfe3e8', width=5); res(985, 1120, y, '20k', '#7fd0ff')
        for x in (RAIL, A, B): d.ellipse([x - 15, y - 15, x + 15, y + 15], fill='#ffc94d', outline='black', width=2)
        c = '#ffe600' if tap < 8 else '#ff8c1a'
        w = [(430, y - 34), (A - 30, y - 34), (A, y)]
        d.line(w, fill='black', width=11, joint='curve'); d.line(w, fill=c, width=6, joint='curve')
        res(560, 700, y - 34, '10k', c)
        d.ellipse([40, y - 60, 90, y - 10], fill=c); d.text((65, y - 35), str(tap), font=F(27), fill='black', anchor='mm')
        d.text((105, y - 35), 'point %d, %s' % (tap, SIG[tap - 1]), font=F(26, False), fill='white', anchor='lm')
        if tap == 3: d.text((105, y - 5), 'FIRST TEST', font=F(23), fill='#ffc94d', anchor='lm')
for row in range(7, 11):                     # right side: pins 34 down to 31
    y = Y(row)
    if row == 8:
        d.line([PIN2, y, RAIL2, y], fill='black', width=14); d.line([PIN2, y, RAIL2, y], fill='#dfe3e8', width=8)
        d.text((2125, y - 26), 'rail to GND, pin 33', font=F(25), fill='black', anchor='mm')
        d.ellipse([RAIL2 - 15, y - 15, RAIL2 + 15, y + 15], fill='#ffc94d')
        num, name = 33, 'GND'
    else:
        tap, sig, num, name = MODE[row]
        c = '#ff5fd2'
        d.line([PIN2, y, B2, y], fill='#ffc94d', width=14)
        d.line([B2, y, RAIL2, y], fill='#dfe3e8', width=5); res(2100, 2235, y, '20k', '#7fd0ff')
        for x in (RAIL2, A2, B2): d.ellipse([x - 15, y - 15, x + 15, y + 15], fill='#ffc94d', outline='black', width=2)
        w = [(2770, y - 34), (A2 + 30, y - 34), (A2, y)]
        d.line(w, fill='black', width=11, joint='curve'); d.line(w, fill=c, width=6, joint='curve')
        res(2520, 2660, y - 34, '10k', c)
        d.ellipse([2790, y - 60, 2840, y - 10], fill=c); d.text((2815, y - 35), str(tap), font=F(27), fill='black', anchor='mm')
        d.text((2855, y - 35), 'point %d, %s' % (tap, sig), font=F(26, False), fill='white', anchor='lm')
    d.ellipse([PIN2 - 15, y - 15, PIN2 + 15, y + 15], fill='#ffc94d')
    d.text((PIN2 - 30, y), '%s  %d' % (name, num), font=F(29), fill='white', anchor='rm')
y = Y(17)
d.line([430, y, RAIL, y], fill='black', width=14); d.line([430, y, RAIL, y], fill='white', width=8)
d.ellipse([RAIL - 15, y - 15, RAIL + 15, y + 15], fill='#ffc94d', outline='black', width=2)
d.ellipse([40, y - 25, 90, y + 25], fill='white'); d.text((65, y), '18', font=F(27), fill='black', anchor='mm')
d.text((105, y), 'point 18, board ground', font=F(26, False), fill='white', anchor='lm')
d.text((40, Y(20) + 90), 'The 10k sits inside the wire, under heat-shrink. The colored wires are insulated and only cross over the rail.', font=F(30, False), fill='white')
d.text((40, Y(20) + 135), 'Points 20, 21 and 22 go to GP26, GP27 and GP28, not to Pico GP20, GP21 and GP22.', font=F(30), fill='#ff5fd2')
d.text((40, Y(20) + 180), 'GP0 and GP1 are for the NodeMCU. Only the four right-hand pins used here are shown. Point numbers match the solder guides.', font=F(30, False), fill='white')
d.text((40, Y(20) + 225), 'First test: only points 3 and 18. There is no point 10 or 13.', font=F(30), fill='#ffc94d')
im.save(ROOT + '/docs/reference/perfboard_layout.png')
