# Draws docs/reference/solder_guide_1_chip.png and _2_knob.png from docs/reference/display_board_back.jpg
# (photos2/IMG_6490.jpeg turned upright, with its metadata removed).
from PIL import Image, ImageOps, ImageDraw, ImageFont
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(ROOT + '/docs/reference/display_board_back.jpg').convert('RGB')
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/arial%s.ttf' % ('bd' if b else ''), s)
SEG, DIG, LED, BTN, GND, PWR = '#ffe600', '#ff8c1a', '#ff5fd2', '#39c6ff', '#ffffff', '#ff3b30'

def panel(box, scale, marks):
    """marks: (number, (x, y) target, (x, y) badge, colour, ring radius in photo pixels)"""
    c = ImageOps.autocontrast(im.crop(box), cutoff=0.3)
    c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    T = lambda p: ((p[0] - box[0]) * scale, (p[1] - box[1]) * scale)
    for n, t, b, col, r in marks:
        (tx, ty), (bx, by), R = T(t), T(b), r * scale
        L = max(1, ((bx - tx) ** 2 + (by - ty) ** 2) ** .5)
        sx, sy = tx + (bx - tx) / L * R, ty + (by - ty) / L * R
        d.line([sx, sy, bx, by], fill='black', width=9); d.line([sx, sy, bx, by], fill=col, width=5)
        d.ellipse([tx - R - 2, ty - R - 2, tx + R + 2, ty + R + 2], outline='black', width=9)
        d.ellipse([tx - R, ty - R, tx + R, ty + R], outline=col, width=5)
    for n, t, b, col, r in marks:
        bx, by = T(b)
        d.ellipse([bx - 30, by - 30, bx + 30, by + 30], fill=col, outline='black', width=4)
        d.text((bx, by), str(n), font=F(34), fill='black', anchor='mm')
    return c

def sheet(title, sub, panels, rows, out, W):
    h = max(p.height for p in panels); pw = sum(p.width for p in panels) + 30 * (len(panels) - 1)
    rh = 52
    s = Image.new('RGB', (max(W, pw + 60), 150 + h + 40 + rh * len(rows) + 30), '#15181c')
    d = ImageDraw.Draw(s)
    d.text((30, 22), title, font=F(48), fill='white'); d.text((30, 88), sub, font=F(30, False), fill='#c9d1d9')
    x = 30
    for p in panels: s.paste(p, (x, 150)); x += p.width + 30
    y = 150 + h + 30
    for n, col, where, what, how in rows:
        if n:
            d.ellipse([34, y + 2, 78, y + 46], fill=col); d.text((56, y + 24), str(n), font=F(26), fill='black', anchor='mm')
        f = F(29, bool(not n))
        d.text((100, y + 8), where, font=f, fill='white'); d.text((640, y + 8), what, font=f, fill='white')
        d.text((1180, y + 8), how, font=f, fill=col if n else 'white'); y += rh
    s.save(out); print(out, s.size)

ref = ROOT + '/docs/reference/'
low = [(830, 1236), (870, 1236), (1002, 1239), (1042, 1241), (1083, 1243), (1124, 1244), (1163, 1245), (1203, 1246), (1244, 1248)]
names = ['Leftmost resistor', '2nd from left', 'R23', 'R21', 'R8', 'R5', 'R6', 'R14', 'R13']
m1 = [(i + 1, p, (p[0] + (-8 if i == 0 else 0), 1108), SEG if i < 7 else DIG, 15) for i, p in enumerate(low)]
m1 += [(10, (1048, 1613), (960, 1590), LED, 15), (13, (1283, 1643), (1330, 1600), LED, 18)]
cn = [(18, (1930, 1345), (2010, 1318), GND, 25), (19, (1930, 1397), (2045, 1420), PWR, 25)]
rows = [(0, '', 'SOLDER TO', 'SIGNAL', 'RESISTORS AND DESTINATION')]
D = '10k in series to GP%d, and 20k from GP%d to GND'
for i, n in enumerate(names):
    rows.append((i + 1, SEG if i < 7 else DIG, n + ', end nearest the chip', 'digit segment' if i < 7 else 'digit select', D % (i + 2, i + 2)))
rows += [(10, LED, 'R11, end nearest the chip', 'LED group select', D % (11, 11)),
         (13, LED, 'Resistor marked 102, right end', 'Lo LED', D % (14, 14)),
         (18, GND, 'Harness pad 1 (red wire)', 'GROUND, the only one needed', 'no resistor: to Pico GND and 5 V supply minus'),
         (19, PWR, 'Harness pad 2 (next to red)', '+5 V in, bench test only', 'no resistor: to 5 V supply plus. NOT to the Pico')]
sheet('Solder guide 1 of 2: chip and harness', 'Display board, copper side, display end up. Solder to the circled pads. Traced from a photo: beep-check before soldering.',
      [panel((785, 1070, 1385, 1690), 2.9, m1), panel((1740, 1290, 2085, 1600), 2.0, cn)], rows, ref + 'solder_guide_1_chip.png', 1900)

m2 = [(11, (1417, 2808), (1500, 2745), LED, 30), (14, (1417, 2908), (1660, 2905), BTN, 30),
      (12, (1418, 3099), (1660, 3095), LED, 30), (15, (1417, 3203), (1660, 3215), BTN, 30),
      (16, (1297, 3424), (1190, 3470), BTN, 27), (17, (1405, 3424), (1515, 3470), BTN, 27)]
K = '%s, output. Other output leg to %s'
rows = [(0, '', 'SOLDER TO', 'SIGNAL', 'RESISTORS AND DESTINATION'),
        (11, LED, 'POWER button, upper pad', 'AUTO LED + POWER side A', D % (12, 12) + '. Also to relay K1'),
        (14, BTN, 'POWER button, lower pad', 'POWER side B', 'no resistor: relay K1, other output leg'),
        (12, LED, 'MODE button, upper pad', 'Hi LED + MODE side A', D % (13, 13) + '. Also to relay K2'),
        (15, BTN, 'MODE button, lower pad', 'MODE side B', 'no resistor: relay K2, other output leg'),
        (16, BTN, 'Knob, left pad', 'knob contact A', 'no resistor: relay K3 output, its other output leg to GND'),
        (17, BTN, 'Knob, right pad', 'knob contact B', 'no resistor: relay K4 output, its other output leg to GND'),
        (0, '', 'Relay inputs (K1-K4)', 'GP16, 17, 18, 19', '330 ohm in series from each GPIO to leg 1. Leg 2 to GND')]
sheet('Solder guide 2 of 2: buttons and knob', 'Same view, knob end. The middle knob pad is ground already, so it needs no wire. Beep-check first.',
      [panel((900, 2700, 1780, 3540), 2.0, m2)], rows, ref + 'solder_guide_2_knob.png', 2150)
