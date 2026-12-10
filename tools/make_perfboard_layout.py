# Draws docs/reference/perfboard_layout.png: 13 dividers sharing one ground rail.
from PIL import Image, ImageDraw, ImageFont
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/arial%s.ttf' % ('bd' if b else ''), s)
SIG = ['segment'] * 7 + ['digit select'] * 2 + ['LED group select', 'AUTO LED', 'Hi LED', 'Lo LED']
PINS = {3: 'GND', 8: 'GND', 13: 'GND', 18: 'GND'}
gp = 0
for p in range(1, 21):
    if p not in PINS: PINS[p] = 'GP%d' % gp; gp += 1
P, Y0 = 82, 290                              # hole pitch, first pin
Y = lambda p: Y0 + (p - 1) * P
PIN, A, B, RAIL = 1400, 1310, 1220, 880      # x of Pico pin, wire hole, 20k hole, rail
im = Image.new('RGB', (1900, Y(20) + 250), '#15181c'); d = ImageDraw.Draw(im)
d.text((40, 28), '13 resistor pairs, one ground rail', font=F(50), fill='white')
d.text((40, 98), 'Seen from above, Pico USB port at the top. Everything is on the left side of the Pico.', font=F(31, False), fill='#c9d1d9')
d.text((40, 142), 'Gold = joined with solder on the underside.', font=F(31, False), fill='#ffc94d')
d.rectangle([790, Y(1) - 55, 1860, Y(20) + 55], fill='#8a6a3f')
for y in range(1, 21):
    for x in range(RAIL - 85, PIN + 1, 85): d.ellipse([x - 6, Y(y) - 6, x + 6, Y(y) + 6], fill='#5d4526')
d.rounded_rectangle([PIN - 35, Y(1) - 45, 1820, Y(20) + 45], 22, fill='#0f6b3c')
d.rectangle([1540, Y(1) - 62, 1690, Y(1) + 25], fill='#b8bcc2'); d.text((1615, Y(1) - 18), 'USB', font=F(30), fill='black', anchor='mm')
d.text((1690, Y(10)), 'PICO', font=F(62), fill='white', anchor='mm')
d.line([RAIL, Y(3), RAIL, Y(19)], fill='black', width=22); d.line([RAIL, Y(3), RAIL, Y(19)], fill='#dfe3e8', width=14)

def res(x0, x1, y, text, col):
    d.rounded_rectangle([x0, y - 19, x1, y + 19], 12, fill=col, outline='black', width=3)
    d.text(((x0 + x1) / 2, y), text, font=F(25), fill='black', anchor='mm')

for p in range(1, 21):
    y, n = Y(p), PINS[p]
    tap = int(n[2:]) - 1 if n != 'GND' else 0
    used = 1 <= tap <= 13
    d.ellipse([PIN - 15, y - 15, PIN + 15, y + 15], fill='#ffc94d' if used or n == 'GND' else '#777')
    d.text((PIN + 30, y), '%d  %s' % (p, n), font=F(29), fill='white' if used or n == 'GND' else '#8fb8a2', anchor='lm')
    if n == 'GND':
        if p == 8:
            d.line([RAIL, y, PIN, y], fill='black', width=14); d.line([RAIL, y, PIN, y], fill='#dfe3e8', width=8)
            d.text((1120, y - 26), 'rail to one GND pin', font=F(25), fill='black', anchor='mm')
            d.ellipse([RAIL - 15, y - 15, RAIL + 15, y + 15], fill='#ffc94d')
    elif used:
        d.line([B, y, PIN, y], fill='#ffc94d', width=14)
        d.line([RAIL, y, B, y], fill='#dfe3e8', width=5); res(985, 1120, y, '20k', '#7fd0ff')
        for x in (RAIL, A, B): d.ellipse([x - 15, y - 15, x + 15, y + 15], fill='#ffc94d', outline='black', width=2)
        c = '#ffe600' if tap < 8 else '#ff8c1a' if tap < 10 else '#ff5fd2'
        w = [(430, y - 34), (A - 30, y - 34), (A, y)]
        d.line(w, fill='black', width=11, joint='curve'); d.line(w, fill=c, width=6, joint='curve')
        res(560, 700, y - 34, '10k', c)
        d.ellipse([40, y - 60, 90, y - 10], fill=c); d.text((65, y - 35), str(tap), font=F(27), fill='black', anchor='mm')
        d.text((105, y - 35), 'point %d, %s' % (tap, SIG[tap - 1]), font=F(26, False), fill='white', anchor='lm')
y = Y(19) + 40
w = [(430, y), (RAIL, y), (RAIL, Y(19))]
d.line(w, fill='black', width=14, joint='curve'); d.line(w, fill='white', width=8, joint='curve')
d.ellipse([40, y - 25, 90, y + 25], fill='white'); d.text((65, y), '18', font=F(27), fill='black', anchor='mm')
d.text((105, y), 'point 18, board ground', font=F(26, False), fill='white', anchor='lm')
d.text((40, Y(20) + 90), 'The 10k sits inside the wire, under heat-shrink. The colored wires are insulated and only cross over the rail.', font=F(30, False), fill='white')
d.text((40, Y(20) + 135), 'GP0 and GP1 are for the NodeMCU. Point numbers match the solder guide.', font=F(30, False), fill='white')
im.save(ROOT + '/docs/reference/perfboard_layout.png')
