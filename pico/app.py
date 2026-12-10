# app.py -- the heater program for the Raspberry Pi Pico (MicroPython). main.py starts it.
#
# Reads the panel and presses the buttons through the relays.
# Wiring: docs/reference/full_wiring.png. Can be replaced over Wi-Fi: tools/heater.py push
#
# COMMANDS, from the NodeMCU with "C " in front, or typed over USB:
#   learn 68                the display shows 68 right now. Repeat with other numbers until it says
#                           "learned". Saved for good.
#   power / mode            press once
#   up 3 / down 3           turn the knob
#   power on / power off    press until the panel proves it
#   mode auto|high|low      press until that LED is lit
#   set 72                  turn the knob until the display shows 72
#   check                   panel dark: nudge the knob to see if the heater is on
#   scan / raw / relay 2    wiring checks: activity per tap, raw patterns, pulse one relay (1-4)
#   adc                     wiring check for the mode LEDs, points 20-22: voltages seen at GP26, GP27, GP28
#
# SENT TO THE NodeMCU (and printed), on change and every 5 s:
#   S d=72 lit=1 mode=auto pwr=1        "?" = not known yet
#   A set 72        done                N set 72 stuck        failed, and why
#
# A dark panel does NOT mean off: it blanks by itself after a few minutes. So pwr only becomes 0
# after a command from here makes a lit panel go dark. Turning the heater off by hand is not seen:
# lit goes to 0 and the rest keeps its last value.
#
# NOT DONE YET: the mode in "S ..." still comes from the old taps 11-13 (GP12-GP14), which are no
# longer wired. Only "adc" looks at the new points 20-22. Until display_map.py is changed, after the
# bench test, do not trust mode, lit or pwr: open pins pick up noise, and a lit panel with no known
# mode LED is reported as "sleep".

import json
import time
import machine
import display_map as d

MAP_FILE = 'map.json'
SETTLE_MS = 400             # a reading counts once it has not changed for this long
REACT_MS = 800              # least time to give the heater to react to a press
PRESS_MS = 150
PHASE_MS = 10               # knob: time between contact changes
HEARTBEAT_MS = 5000
ADC_MS = 400                # adc: how long to look
ADC_PINS = ((20, 'AUTO', 26), (21, 'Hi', 27), (22, 'Lo', 28))      # point, LED, GPIO
# PROVISIONAL: volts at the Pico pin, after the 10k/20k. Worked out on paper, not measured on the
# board. A lit LED should be in the middle band part of the time; low or high should mean not lit.
ADC_BAND = (0.9, 2.4)
DARK = ('  ', ())
MODES = ('auto', 'high', 'low')
# Used until "learn" is done: LEDs and buttons work, digits are ignored.
GUESS = {'tens': 7, 'ones': 8, 'act': 1, 'seg_on': 1, 'seg': dict((L, i) for i, L in enumerate('abcdefg'))}


class Heater:
    def __init__(self, link):
        self.link = link
        self.readings = []
        out = lambda gp: machine.Pin(gp, machine.Pin.OUT, value=0)
        self.k_power, self.k_mode, self.k_left, self.k_right = [out(gp) for gp in (16, 17, 18, 19)]
        self.cfg, self.mapped, self.reversed = GUESS, False, False
        try:
            with open(MAP_FILE) as f:
                saved = json.load(f)
            self.cfg, self.reversed = saved['cfg'], saved['reversed']
            self.mapped = True
        except (OSError, ValueError, KeyError):
            self.link.send('I no display map yet: use learn')
        self.number = self.mode = self.pwr = None       # None = not known yet
        self.lit = False
        self.seen = self.value = None
        self.since = self.sent_at = time.ticks_ms()
        self.sent = None

    def save(self):
        if self.mapped:
            with open(MAP_FILE, 'w') as f:
                json.dump({'cfg': self.cfg, 'reversed': self.reversed}, f)

    # ------------------------------------------------------------ reading
    def poll(self):
        """One reading. Updates the state once readings stop changing."""
        self.link.feed()
        v = d.decode(self.cfg, d.measure())
        if v[0] == '  ' and v[1] and self.seen:
            v = (self.seen[0], v[1])                    # digits blinking: keep the last number
        now = time.ticks_ms()
        if v != self.seen:
            self.seen, self.since = v, now
        elif v != self.value and time.ticks_diff(now, self.since) >= SETTLE_MS:
            self.value = v
            self.lit = v != DARK
            if self.lit:
                self.pwr = 1
                self.mode = ([m for m in MODES if m in v[1]] + ['sleep'])[0]
                if self.mapped and v[0].strip().isdigit():
                    self.number = int(v[0])
        self.report()

    def settled(self):
        """After a press: wait for a stable reading. Returns True if the panel is lit."""
        t0 = time.ticks_ms()
        self.seen = None
        while True:
            self.poll()
            now = time.ticks_ms()
            waited = time.ticks_diff(now, t0)
            if waited > 4000 or (waited >= REACT_MS and time.ticks_diff(now, self.since) >= SETTLE_MS
                                 and self.value == self.seen):
                return self.lit

    # ------------------------------------------------------------ pressing
    def press(self, relay):
        try:
            relay.value(1)
            time.sleep_ms(PRESS_MS)
        finally:
            relay.value(0)
        return self.settled()

    def turn(self, steps):
        """Turn the knob. Positive = up. One step closes and opens both contacts in order."""
        first, second = self.k_left, self.k_right
        if (steps > 0) == self.reversed:
            first, second = second, first
        try:
            for _ in range(abs(steps)):
                for relay, level in ((first, 1), (second, 1), (first, 0), (second, 0)):
                    relay.value(level)
                    time.sleep_ms(PHASE_MS)
        finally:
            first.value(0)
            second.value(0)
        return self.settled()

    def wake(self):
        """Panel dark: nudge the knob. It lights if the heater is on."""
        if self.lit:
            return True
        before = self.number
        if self.turn(1) and before is not None and self.number != before:
            self.turn(-1)                               # the nudge changed the setpoint: undo it
        return self.lit

    # ------------------------------------------------------------ commands. Return '' or why it failed
    def power_to(self, on):
        if on:
            if self.lit or (self.pwr != 0 and self.wake()):
                return ''
            for _ in range(3):
                if self.press(self.k_power):
                    return ''
            return 'stays dark'
        if self.pwr == 0:
            return ''
        # Only lit-then-dark proves it is off. A dark panel may wake, or turn off then on, first.
        for _ in range(4):
            was = self.lit
            if not self.press(self.k_power) and was:
                self.pwr = 0
                return ''
        return 'not confirmed'

    def mode_to(self, want):
        if self.pwr == 0 or not self.wake():
            return 'off or dark'
        for _ in range(5):
            if self.mode == want:
                return ''
            self.press(self.k_mode)
        return '' if self.mode == want else 'stuck'

    def set_to(self, want):
        if not self.mapped:
            return 'no map'
        if self.pwr == 0 or not self.turn(1):           # the first step also makes it show the setpoint
            return 'off or dark'
        stuck = 0
        for _ in range(25):
            now = self.number
            if now is None:
                return 'no number'
            if now == want:
                return ''
            way = 1 if want > now else -1
            self.turn(way * max(1, abs(want - now) // 2))
            moved = (self.number - now) * way
            if moved < 0:                               # knob wires are the other way round
                self.reversed = not self.reversed
                self.save()
            stuck = 0 if moved else stuck + 1
            if stuck == 2:
                return 'stuck'
        return 'stuck'

    def run(self, line):
        """Run one command line and answer A (done) or N (failed)."""
        w = line.split()
        arg = w[1] if len(w) == 2 else None
        num = int(arg) if arg and arg.isdigit() else 0
        err = 'unknown command'
        if len(w) > 2:
            pass
        elif w[0] == 'power' and arg in (None, 'on', 'off'):
            err = self.power_to(arg == 'on') if arg else self.press(self.k_power) and ''
        elif w[0] == 'mode' and (arg is None or arg in MODES):
            err = self.mode_to(arg) if arg else self.press(self.k_mode) and ''
        elif w[0] in ('up', 'down') and (arg is None or 1 <= num <= 30):
            self.turn((num or 1) * (1 if w[0] == 'up' else -1))
            err = ''
        elif w[0] == 'set' and 10 <= num <= 99:
            err = self.set_to(num)
        elif w[0] == 'check' and arg is None:
            err = '' if self.wake() else 'dark'
        elif w[0] == 'learn' and len(arg or '') == 2 and arg.isdigit():
            err = self.learn(arg)
        elif w[0] == 'scan' and (arg is None or arg.isdigit()):
            for text in d.scan_lines(gap=num if arg else 12):
                self.send('I ' + text)
            err = ''
        elif w[0] == 'raw' and arg is None:
            hist = d.measure()
            for m in sorted(hist, key=lambda m: -hist[m])[:16]:
                self.send('I ' + ''.join(str(m >> b & 1) for b in range(d.NPINS)) + ' %d' % hist[m])
            err = ''
        elif w[0] == 'relay' and 1 <= num <= 4:
            self.press((self.k_power, self.k_mode, self.k_left, self.k_right)[num - 1])
            err = ''
        elif w[0] == 'adc' and arg is None:
            for text in self.adc_lines():
                self.send('I ' + text)
            err = ''
        self.send('N %s %s' % (line, err) if err else 'A ' + line)
        self.report(True)

    # ------------------------------------------------------------ talking
    def send(self, line):
        self.link.send(line)

    def report(self, force=False):
        q = lambda v: '?' if v is None else v
        s = 'S d=%s lit=%d mode=%s pwr=%s' % (q(self.number), self.lit, q(self.mode), q(self.pwr))
        now = time.ticks_ms()
        if force or s != self.sent or time.ticks_diff(now, self.sent_at) >= HEARTBEAT_MS:
            self.sent, self.sent_at = s, now
            self.send(s)

    def adc_lines(self):
        """Watch the three mode LED points for a moment, as lines of text."""
        pins = [machine.ADC(gp) for _, _, gp in ADC_PINS]
        low, high = [int(v * 65535 / 3.3) for v in ADC_BAND]
        seen = [[65535, 0, 0, 0, 0] for _ in pins]      # min, max, samples low / middle / high
        t0 = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), t0) < ADC_MS:
            self.link.feed()
            for _ in range(50):
                for pin, s in zip(pins, seen):
                    v = pin.read_u16()
                    s[0], s[1] = min(s[0], v), max(s[1], v)
                    s[2 if v < low else 4 if v > high else 3] += 1
        out = []
        for (point, led, gp), s in zip(ADC_PINS, seen):
            n = sum(s[2:])
            volts = tuple(v * 3.3 / 65535 for v in s[:2])
            share = tuple(round(c * 100 / n) for c in s[2:])
            out.append('point %d %s GP%d: min %.2f V, max %.2f V, low %d%%, middle %d%%, high %d%%' % (
                (point, led, gp) + volts + share))
        return out

    def learn(self, shown):
        """Add one reading of a known number and see if the wiring can be worked out yet."""
        self.readings = self.readings[-11:] + [(shown, d.measure())]
        cfg, note = d.solve(self.readings)
        if not cfg:
            self.send('I %d readings. %s' % (len(self.readings), note))
            return ''
        self.cfg, self.mapped, self.value, self.readings = cfg, True, None, []
        self.save()
        for text in d.describe(cfg).split('\n') + ['learned']:
            self.send('I ' + text)
        return ''


def main(link):
    h = Heater(link)
    while True:
        h.poll()
        for line in link.lines():
            h.run(line)
