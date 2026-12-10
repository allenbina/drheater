# Draws docs/reference/solder_guide_1_chip.png, _2_knob.png and _3_leds.png from docs/reference/display_board_back.jpg
# (photos2/IMG_6490.jpeg turned upright, with its metadata removed).
from PIL import Image, ImageOps, ImageDraw, ImageFont
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(ROOT + '/docs/reference/display_board_back.jpg').convert('RGB')
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/arial%s.ttf' % ('bd' if b else ''), s)
SEG, DIG, LED, BTN, GND, PWR, GOLD = '#ffe600', '#ff8c1a', '#ff5fd2', '#39c6ff', '#ffffff', '#ff3b30', '#ffc94d'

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
# Point 13 (right end of the resistor marked 102) is retired. Do not reuse the number.
m1 += [(10, (1048, 1613), (960, 1590), LED, 15)]
cn = [(18, (1930, 1345), (2010, 1318), GND, 25), (19, (1930, 1397), (2045, 1420), PWR, 25)]
rows = [(0, '', 'SOLDER TO', 'SIGNAL', 'RESISTORS AND DESTINATION')]
D = '10k in series to GP%d, and 20k from GP%d to GND'
for i, n in enumerate(names):
    rows.append((i + 1, SEG if i < 7 else DIG, n + ', end nearest the chip', 'digit segment' if i < 7 else 'digit select', D % (i + 2, i + 2)))
rows += [(10, LED, 'R11, end nearest the chip', 'LED group select', D % (11, 11)),
         (18, GND, 'Harness pad 1 (red wire)', 'GROUND (checked with a meter)', 'no resistor: to Pico GND'),
         (19, PWR, 'Harness pad 2 (next to red)', '+5 V (not metered), bench only', 'no resistor: to NodeMCU VV (5 V). NEVER to a Pico GP pin')]
sheet('Solder guide 1 of 3: chip and harness', 'Display board, copper side, display end up. Solder to the circled pads. Traced from a photo, not metered: check each one first.',
      [panel((785, 1070, 1385, 1690), 2.9, m1), panel((1740, 1290, 2085, 1600), 2.0, cn)], rows, ref + 'solder_guide_1_chip.png', 1900)

UP = [(1182, 2980), (1354, 2978), (1526, 2975)]       # upper LED joints, left to right: joined together
LOW = [(1182, 3037), (1354, 3034), (1527, 3031)]      # lower LED joints: one per LED
COMMON = (1150, 2947, 1558, 3007)                     # outline around the upper row
m2 = [(11, (1417, 2808), (1500, 2745), BTN, 30), (14, (1417, 2908), (1660, 2905), BTN, 30),
      (20, LOW[2], (1660, 3000), LED, 24), (21, LOW[1], (1354, 3150), LED, 24), (22, LOW[0], (1080, 3130), LED, 24),
      (12, (1418, 3099), (1660, 3095), BTN, 30), (15, (1417, 3203), (1660, 3215), BTN, 30),
      (16, (1297, 3424), (1190, 3470), BTN, 27), (17, (1405, 3424), (1515, 3470), BTN, 27)]
A = '10k in series to GP%d (pin %d), and 20k from GP%d to GND'
rows = [(0, '', 'SOLDER TO', 'SIGNAL', 'RESISTORS AND DESTINATION'),
        (11, BTN, 'POWER button, upper pad', 'POWER side A', 'no resistor: relay K1, one output leg'),
        (14, BTN, 'POWER button, lower pad', 'POWER side B', 'no resistor: relay K1, other output leg'),
        (20, LED, 'Right LED, lower joint', 'AUTO LED', A % (26, 31, 26)),
        (21, LED, 'Middle LED, lower joint', 'Hi LED', A % (27, 32, 27)),
        (22, LED, 'Left LED, lower joint', 'Lo LED', A % (28, 34, 28)),
        (12, BTN, 'MODE button, upper pad', 'MODE side A', 'no resistor: relay K2, one output leg'),
        (15, BTN, 'MODE button, lower pad', 'MODE side B', 'no resistor: relay K2, other output leg'),
        (16, BTN, 'Knob, left pad', 'knob contact A', 'no resistor: relay K3 output, its other output leg to GND'),
        (17, BTN, 'Knob, right pad', 'knob contact B', 'no resistor: relay K4 output, its other output leg to GND'),
        (0, '', 'Relay inputs (K1-K4)', 'GP16, 17, 18, 19', '330 ohm in series from each GPIO to leg 1. Leg 2 to GND')]

def common(c, box, scale, text, end):
    """Outline the upper LED row. Its label sits at `end` (photo pixels), left of the row."""
    d = ImageDraw.Draw(c)
    T = lambda x, y: ((x - box[0]) * scale, (y - box[1]) * scale)
    for w, col in ((9, 'black'), (4, GND)):
        d.rounded_rectangle([*T(*COMMON[:2]), *T(*COMMON[2:])], 12, outline=col, width=w)
        d.line([T(COMMON[0], 2962), T(end[0], end[1])], fill=col, width=w)
    if text:
        x, y = T(*end)
        half = d.textlength(text, font=F(28)) / 2 + 12
        d.rounded_rectangle([x - half, y - 24, x + half, y + 24], 8, fill='black', outline=GND, width=3)
        d.text((x, y), text, font=F(28), fill='white', anchor='mm')
    return c

box = (900, 2700, 1780, 3540)
sheet('Solder guide 2 of 3: buttons, mode LEDs and knob', 'Same view, knob end. Traced from a photo, not metered. The middle knob pad looks like ground in the photo: check.',
      [common(panel(box, 2.0, m2), box, 2.0, 'COMMON ROW: no wire', (1040, 2890))], rows, ref + 'solder_guide_2_knob.png', 2150)

# guide 3: the six LED joints, large, with every label outside the photo
box, scale, MX, MY = (1060, 2755, 1650, 3160), 3.4, 620, 250
c = common(panel(box, scale, []), box, scale, '', (box[0], 2940))
pw, ph = c.size
s = Image.new('RGB', (pw + 2 * MX, MY + ph + 840), '#15181c')
s.paste(c, (MX, MY)); d = ImageDraw.Draw(s)
T = lambda x, y: (MX + (x - box[0]) * scale, MY + (y - box[1]) * scale)
d.text((40, 28), 'Solder guide 3 of 3: the three mode LEDs', font=F(64), fill='white')
d.text((40, 112), 'Copper side, display end up, enlarged. Solder one wire to each PINK joint: the lower row only.', font=F(42, False), fill='white')
d.text((40, 172), 'The plan, not tried on the board yet. Colors and sides come from photos: check with the meter (M1) first.', font=F(38, False), fill=GOLD)

def call(n, at, badge, col, r, big, small, side):
    """Ring the joint, badge in the margin, name next to the badge."""
    (x, y), (bx, by), R = T(*at), badge, r * scale
    L = ((bx - x) ** 2 + (by - y) ** 2) ** .5
    for w, k in ((12, 'black'), (7, col)):
        d.line([x + (bx - x) / L * R, y + (by - y) / L * R, bx, by], fill=k, width=w)
        d.ellipse([x - R, y - R, x + R, y + R], outline=k, width=w)
    d.ellipse([bx - 42, by - 42, bx + 42, by + 42], fill=col, outline='black', width=4)
    d.text((bx, by), str(n), font=F(48), fill='black', anchor='mm')
    tx, a = (bx + 60, 'l') if side == 'right' else (bx - 60, 'r')
    d.text((tx, by - 20), big, font=F(50), fill=col, anchor=a + 'm')
    d.text((tx, by + 32), small, font=F(34, False), fill='white', anchor=a + 'm')

RX, LX = MX + pw + 70, MX - 70
call(11, (1417, 2808), (RX, T(0, 2808)[1]), BTN, 30, 'button', 'POWER, to relay K1', 'right')
call(14, (1417, 2908), (RX, T(0, 2908)[1]), BTN, 30, 'button', 'POWER, to relay K1', 'right')
call(12, (1418, 3099), (RX, T(0, 3112)[1]), BTN, 30, 'button', 'MODE, to relay K2', 'right')
call(20, LOW[2], (RX, T(0, 3010)[1]), LED, 26, 'AUTO', 'green, right, GP26', 'right')
call(22, LOW[0], (LX, T(0, 3080)[1]), LED, 26, 'Lo', 'red, left, GP28', 'left')
call(21, LOW[1], (T(1354, 0)[0], MY + ph + 65), LED, 26, 'Hi', 'red, middle, GP27', 'right')
x, y = T(box[0], 2940)
d.line([x - 60, y, x, y], fill=GND, width=5)
for k, (t, f) in enumerate((('COMMON ROW', F(50)), ('no wire here', F(44)), ('do not join it to GND', F(34, False)))):
    d.text((x - 80, y - 34 + k * 56), t, font=f, fill='white', anchor='rm')
y = MY + ph + 160
d.text((40, y), 'POINT', font=F(38), fill='white'); d.text((260, y), 'LED', font=F(38), fill='white')
d.text((520, y), 'PICO PIN', font=F(38), fill='white'); d.text((920, y), 'RESISTORS', font=F(38), fill='white')
for n, led, gp, pin in ((20, 'AUTO', 26, 31), (21, 'Hi', 27, 32), (22, 'Lo', 28, 34)):
    y += 64
    d.ellipse([60, y - 4, 112, y + 48], fill=LED); d.text((86, y + 22), str(n), font=F(32), fill='black', anchor='mm')
    d.text((260, y), led, font=F(38), fill=LED); d.text((520, y), 'GP%d, pin %d' % (gp, pin), font=F(38), fill=LED)
    d.text((920, y), '10k in series from the joint to GP%d, and 20k from GP%d to GND' % (gp, gp), font=F(38, False), fill='white')
y += 84
for head, text, col in (('Point 20 is not Pico GP20.', 'Points 20, 21, 22 go to GP26, GP27, GP28, which can measure a voltage.', GOLD),
                        ('The common row may be ground or may be switched.', 'Not settled: check M2. The ground wire is point 18.', GOLD),
                        ('The two rows almost touch.', 'Before any power: check with the meter that no upper and lower joint got bridged.', PWR)):
    d.text((40, y), head, font=F(38), fill=col)
    d.text((40 + d.textlength(head, font=F(38)) + 16, y), text, font=F(38, False), fill='white'); y += 62
s = s.crop((0, 0, s.width, int(y + 30)))
s.save(ref + 'solder_guide_3_leds.png'); print('solder_guide_3_leds.png', s.size)
