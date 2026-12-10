# display_map.py -- MicroPython for a Raspberry Pi Pico (RP2040)
#
# Reads the DR-999 display board's 13 tapped signals, works out which wire is which segment,
# and prototypes the "read through the flicker, report when it settles" logic (docs/DESIGN.md 4a).
#
# WIRING: see docs/reference/solder_guide_1_chip.png and solder_guide_2_knob.png.
#   tap N (1-13) -> 10k -> GP(N+1), and 20k from that GPIO to GND. Board GND = red wire = Pico GND.
#   Taps 1-7 segments, 8-9 digit selects, 10 LED group select, 11 AUTO, 12 Hi, 13 Lo.
#   All taps are on the CHIP side of the board's resistors. The display side only reaches about
#   2 V when lit, which is too low for the Pico after a divider.
# Power the board from a 5 V charger only with the harness off the power board and the heater unplugged.
#
# main.py uses this file: normally just run that and type "learn" (see its header).
# To check the wiring by hand in Thonny, display lit:
#   >>> import display_map as d
#   >>> d.scan()            # how fast each tap changes
#   >>> cfg = d.learn()     # type each number the display shows until it is solved
#   >>> d.watch(cfg)        # prints the number and LEDs once they settle
#   If scan() says the display scans slower than 100 Hz, raise WINDOW_MS.

import time
from array import array

try:
    import machine
    import micropython
    _MP = True
except ImportError:          # lets the logic be tested on a PC
    _MP = False

BASE_GPIO = 2                # index 0 (tap 1) -> GP2 ... index 12 (tap 13) -> GP14
NPINS = 13
SEGS = range(7)              # taps 1-7
DIGITS = (7, 8)              # taps 8, 9
LED_SEL = 9                  # tap 10
LEDS = (('auto', 10), ('high', 11), ('low', 12), ('amber', 2))   # amber shares tap 3's line
MASK = (1 << NPINS) - 1
N_SAMPLES = 20000            # for scan(): 40 KB of RAM, doubled briefly while it is built
WINDOW_MS = 50               # one reading. Must cover several full display scans.

# Which segments are lit for each digit (a=top, b=top right, c=bottom right, d=bottom,
# e=bottom left, f=top left, g=middle).
STD = {'0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg',
       '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
STD_REV = {}
for _k, _v in STD.items():
    STD_REV[''.join(sorted(_v))] = _k


# ---------------------------------------------------------------- capture (Pico only)
if _MP:
    @micropython.viper
    def _grab(buf: ptr16, n: int, shift: int, mask: int, gap: int):
        gpio_in = ptr32(0xD0000004)          # SIO GPIO_IN
        for i in range(n):
            buf[i] = (gpio_in[0] >> shift) & mask
            for j in range(gap):
                pass

    @micropython.viper
    def _count(counts: ptr32, n: int, shift: int, mask: int):
        gpio_in = ptr32(0xD0000004)
        for i in range(n):
            v = (gpio_in[0] >> shift) & mask
            counts[v] = counts[v] + 1

    @micropython.viper
    def _clear(counts: ptr32, n: int):
        for i in range(n):
            counts[i] = 0


_counts = None


def measure(ms=WINDOW_MS):
    """Watch all taps for ms. Returns {pattern: how many samples had it}."""
    global _counts
    if _counts is None:
        _counts = array('I', bytes(4 << NPINS))          # 32 KB, kept for good
        for i in range(NPINS):
            machine.Pin(BASE_GPIO + i, machine.Pin.IN)   # no pulls: the dividers do the work
    _clear(_counts, 1 << NPINS)
    t0 = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), t0) < ms:
        _count(_counts, 2000, BASE_GPIO, MASK)
    return dict((m, c) for m, c in enumerate(_counts) if c)


def capture(n=N_SAMPLES, gap=0):
    """Read all pads as fast as possible (gap>0 slows it). Returns (samples, microseconds)."""
    for i in range(NPINS):
        machine.Pin(BASE_GPIO + i, machine.Pin.IN)       # no pulls: the dividers do the work
    buf = array('H', bytes(2 * n))
    t0 = time.ticks_us()
    _grab(buf, n, BASE_GPIO, MASK, gap)
    dt = time.ticks_diff(time.ticks_us(), t0)
    return buf, dt


# ---------------------------------------------------------------- analysis (pure Python)
def histogram(buf):
    """hist[value] = how many samples had that pad pattern; th[xor] = how many changes."""
    hist = {}
    th = {}
    prev = buf[0]
    for s in buf:
        hist[s] = hist.get(s, 0) + 1
        x = s ^ prev
        if x:
            th[x] = th.get(x, 0) + 1
        prev = s
    return hist, th


def pin_stats(hist, th):
    total = float(sum(hist.values()))
    out = []
    for b in range(NPINS):
        high = 0
        for m, c in hist.items():
            if (m >> b) & 1:
                high += c
        edges = 0
        for m, c in th.items():
            if (m >> b) & 1:
                edges += c
        out.append((high / total, edges))
    return out


def on_while(hist, select, act, seg_on, pins):
    """Of the samples where `select` is at level act (and the other selects are not),
    which pins were at level seg_on more than half the time?"""
    others = [p for p in DIGITS + (LED_SEL,) if p != select]
    mass = 0
    on = dict((p, 0) for p in pins)
    for m, c in hist.items():
        if ((m >> select) & 1) != act or any(((m >> o) & 1) == act for o in others):
            continue
        mass += c
        for p in pins:
            if ((m >> p) & 1) == seg_on:
                on[p] += c
    return dict((p, mass > 0 and on[p] * 2 > mass) for p in pins)


def solve(readings):
    """readings = [(typed, hist), ...]. Returns (cfg or None, note)."""
    want = {}
    for L in 'abcdefg':
        want[L] = [L in STD[ch] for typed, _ in readings for ch in typed]
    full = []
    best = 0
    for act in (1, 0):
        for seg_on in (1, 0):
            for tens, ones in (DIGITS, DIGITS[::-1]):
                sig = dict((p, []) for p in SEGS)
                for typed, hist in readings:
                    for d in (tens, ones):
                        pat = on_while(hist, d, act, seg_on, SEGS)
                        for p in SEGS:
                            sig[p].append(pat[p])
                seg = {}
                for L in 'abcdefg':
                    m = [p for p in SEGS if sig[p] == want[L]]
                    if len(m) == 1:
                        seg[L] = m[0]
                n = len(set(seg.values()))
                best = max(best, n)
                if n == 7:
                    full.append({'tens': tens, 'ones': ones, 'act': act, 'seg_on': seg_on, 'seg': seg})
    if len(full) == 1:
        return full[0], "solved"
    if full:
        return None, "two maps still fit: show another number"
    return None, "%d of 7 segments so far: show a number with different digits" % best


def describe(cfg):
    g = lambda p: "tap %d (GP%d)" % (p + 1, BASE_GPIO + p)
    out = ["tens select: " + g(cfg['tens']), "ones select: " + g(cfg['ones']),
           "select active level %d, segment lit level %d" % (cfg['act'], cfg['seg_on'])]
    for L in 'abcdefg':
        out.append("segment %s: %s" % (L, g(cfg['seg'][L])))
    return "\n".join(out)


# ---------------------------------------------------------------- user-facing helpers
def scan(n=N_SAMPLES, gap=0):
    """Lit display. Prints the sample rate and how fast each tap changes."""
    buf, dt = capture(n, gap)
    hist, th = histogram(buf)
    st = pin_stats(hist, th)
    print("%d samples in %d us = %.2f MHz, window %.1f ms" % (n, dt, n / dt, dt / 1000.0))
    busiest = 0
    for b in range(NPINS):
        duty, edges = st[b]
        per_s = edges * 1e6 / dt
        busiest = max(busiest, edges)
        print("tap %d (GP%d): high %3d%%, %5d changes (%.0f /s)" % (b + 1, BASE_GPIO + b, duty * 100, edges, per_s))
    if busiest < 4:
        print("nothing is changing: the display is dark or not multiplexed, or the wiring is off")
        return
    f = busiest * 1e6 / dt / 2.0
    print("busiest tap ~%.0f full cycles/s. If that tap is a digit select, the display scan rate is" % f)
    print("about %.0f Hz (%.1f ms per scan). Aim for a window of at least 5 scans = %.0f ms." % (f, 1000.0 / f, 5000.0 / f))
    if dt < 5e6 / f:
        print("window is SHORT: use gap=%d or more, e.g. d.scan(gap=%d)" % (max(1, int(gap + 5e6 / f / (dt / n) / 30)), max(1, int(gap + 5e6 / f / (dt / n) / 30))))


def learn():
    """Interactive. Light the display, type the two digits you see, Enter. Repeat with
    different numbers (turn the knob) until it prints the map."""
    readings = []
    while True:
        typed = input("two digits showing now (or q): ").strip()
        if typed == 'q':
            return None
        if len(typed) != 2 or typed[0] not in STD or typed[1] not in STD:
            print("type exactly two digits, e.g. 72")
            continue
        readings.append((typed, measure()))
        cfg, note = solve(readings)
        if cfg:
            print(describe(cfg))
            return cfg
        print(note)


def decode(cfg, hist):
    """(two characters, tuple of lit LED names). ' ' = blank digit, '?' = not a digit."""
    txt = ''
    for d in (cfg['tens'], cfg['ones']):
        pat = on_while(hist, d, cfg['act'], cfg['seg_on'], SEGS)
        on = ''.join(L for L in 'abcdefg' if pat[cfg['seg'][L]])
        txt += STD_REV.get(on, '?') if on else ' '
    pat = on_while(hist, LED_SEL, cfg['act'], cfg['seg_on'], [p for _, p in LEDS])
    return txt, tuple(n for n, p in LEDS if pat[p])


def watch(cfg, settle_ms=400):
    """Print number and LEDs only after they stay unchanged for settle_ms. Ctrl-C to stop.
    A dark panel keeps the last value: dark does not mean off."""
    seen = published = None
    since = time.ticks_ms()
    while True:
        v = decode(cfg, measure())
        if v == ('  ', ()):
            seen = None
            continue
        if v != seen:
            seen = v
            since = time.ticks_ms()
        elif v != published and time.ticks_diff(time.ticks_ms(), since) >= settle_ms:
            published = v
            print("display:", v[0], " LEDs:", v[1])
