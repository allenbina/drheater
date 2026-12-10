# PC simulation of app.py: a fake heater on a fake clock, driven through the real command code.
# Run: python pico/test_app.py      No hardware needed.
# The heater's true reactions are unknown, so this tries every combination of plausible ones.
# It assumes the old LED taps 11-13, like display_map.py. A pass says nothing about the real board.
import itertools, json, os, sys, tempfile, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time

now = [0]
time.ticks_ms = lambda: now[0]
time.ticks_diff = lambda a, b: a - b


def sleep_ms(ms):
    now[0] += ms
    sim and sim.tick()


time.sleep_ms = sleep_ms
sim = None
pins = {}


class Pin:
    IN, OUT = 0, 1

    def __init__(self, n, mode=0, value=0):
        self.n = n
        pins[n] = value

    def value(self, v):
        old, pins[self.n] = pins[self.n], v
        if sim and old != v:
            sim.edge(self.n, v)


class Link:
    def __init__(self):
        self.out = []
        self.fed = now[0]

    def send(self, s):
        self.out.append(s)
        history.add(s)

    def feed(self):
        global slowest
        slowest = max(slowest, now[0] - self.fed)
        self.fed = now[0]


history, slowest = set(), 0


class ADC:
    """Plays back made-up voltages, over and over. 30 reads take 1 ms."""
    volts, reads = {}, 0

    def __init__(self, gp):
        self.levels, self.i = ADC.volts[gp], 0

    def read_u16(self):
        ADC.reads += 1
        if ADC.reads % 30 == 0:
            now[0] += 1
        self.i += 1
        return int(self.levels[self.i % len(self.levels)] * 65535 / 3.3)


sys.modules['machine'] = types.SimpleNamespace(Pin=Pin, ADC=ADC)
import display_map as d
import app

SEG = dict(zip('abcdefg', (3, 0, 6, 1, 5, 2, 4)))
CFG = {'tens': 8, 'ones': 7, 'act': 1, 'seg_on': 1, 'seg': SEG}


class Sim:
    """wake: a press on a dark panel only lights it. up_left: knob up = left contact first.
    gain: degrees per full contact cycle. dead: relays that do nothing."""
    def __init__(self, on, wake, up_left, gain, dead=()):
        self.on, self.wake, self.up_left, self.gain, self.dead = on, wake, up_left, gain, dead
        self.blink = False
        self.temp, self.mode, self.last, self.lit, self.order = 70, 'auto', now[0], on, []

    def tick(self):
        if now[0] - self.last > 120000:
            self.lit = False

    def edge(self, n, v):
        if not v or n in self.dead:
            return
        if n in (18, 19):
            self.order.append(n)
            if len(self.order) < 2:
                return
            up = (self.order[0] == 18) == self.up_left
            self.order = []
        if n in (17, 18, 19) and not self.on:
            return
        woke = self.on and not self.lit
        self.lit, self.last = self.on, now[0]
        if woke and self.wake:
            return
        if n == 16:
            self.on = self.lit = not self.on
            self.mode = 'sleep'
        elif n == 17:
            self.mode = {'sleep': 'auto', 'auto': 'high', 'high': 'low', 'low': 'auto'}[self.mode]
        else:
            self.temp = min(86, max(50, self.temp + (self.gain if up else -self.gain)))

    def measure(self, ms=50):
        now[0] += ms + 20
        self.tick()
        if not self.lit:
            return {0: 1000}
        t = '%2d' % self.temp
        seg = lambda ch: sum(1 << SEG[L] for L in d.STD[ch])
        led = 1 << 2 | {'auto': 1 << 10, 'high': 1 << 11, 'low': 1 << 12, 'sleep': 0}[self.mode]
        if self.blink and now[0] // 250 % 2:
            return {1 << 9 | led: 300, 0: 50}
        return {1 << 8 | seg(t[0]): 300, 1 << 7 | seg(t[1]): 300, 1 << 9 | led: 300, 0: 50}


d.measure = lambda ms=50: sim.measure(ms)
os.chdir(tempfile.mkdtemp())
checks = fails = 0


def ok(cond, what):
    global checks, fails
    checks += 1
    if not cond:
        fails += 1
        print('FAIL', what, file=sys.__stdout__)


def start(mapped=True, **k):
    global sim
    if os.path.exists(app.MAP_FILE):
        os.remove(app.MAP_FILE)
    if mapped:
        json.dump({'cfg': CFG, 'reversed': False}, open(app.MAP_FILE, 'w'))
    sim = None
    h = app.Heater(Link())
    sim = Sim(**k)
    return h


def idle(h, ms):
    end = now[0] + ms
    while now[0] < end:
        h.poll()


def cmd(h, line):
    h.link.out.clear()
    h.run(line)
    ok(not any(pins[p] for p in (16, 17, 18, 19)), 'relay left on after ' + line)
    return [s for s in h.link.out if s[0] in 'AN'][0]


for wake, up_left, gain, dark in itertools.product((0, 1), (0, 1), (1, 2), (0, 1)):
    k = dict(wake=wake, up_left=up_left, gain=gain)
    tag = str((k, 'dark' if dark else 'lit'))

    def fresh(on=True, **more):
        h = start(on=on, **k, **more)
        idle(h, 130000 if dark else 1000)
        ok(sim.lit == (on and not dark), 'setup ' + tag)
        return h

    h = fresh()
    ok((h.number, h.mode, h.pwr) == (70, 'auto', 1), 'state kept ' + tag)
    ok(cmd(h, 'check') == 'A check' and sim.on and h.lit, 'check ' + tag)
    ok(sim.temp == 70, 'check puts the setpoint back ' + tag)
    for want in (78, 62, 70):
        ok(cmd(h, 'set %d' % want) == 'A set %d' % want and sim.temp == want == h.number, 'set ' + tag)
    for m in ('low', 'high', 'auto', 'auto'):
        ok(cmd(h, 'mode ' + m) == 'A mode ' + m and sim.mode == m == h.mode, 'mode ' + tag)
    h = fresh()
    ok(cmd(h, 'power off') == 'A power off' and not sim.on and h.pwr == 0, 'off ' + tag)
    ok(cmd(h, 'set 72')[0] == 'N' and not sim.on, 'set while off ' + tag)
    ok(cmd(h, 'power on') == 'A power on' and sim.on and h.pwr == 1, 'on ' + tag)
    # someone turns it off by hand: we must still end up right
    for want in ('on', 'off'):
        h = fresh()
        sim.on = sim.lit = False
        idle(h, 2000)
        ok(h.pwr == 1 and not h.lit, 'dark is not off ' + tag)
        ok(cmd(h, 'power ' + want)[0] == 'A' and sim.on == (want == 'on'), 'by hand ' + want + tag)
    # broken relays must never produce a false "done"
    h = fresh(dead=(16,))
    ok(cmd(h, 'power off')[0] == 'N' and h.pwr == 1, 'dead power relay ' + tag)
    h = fresh(dead=(18, 19))
    ok(cmd(h, 'set 75')[0] == 'N', 'dead knob relays ' + tag)
    h = fresh(dead=(17,))
    ok(cmd(h, 'mode low')[0] == 'N', 'dead mode relay ' + tag)

h = start(mapped=False, on=True, wake=0, up_left=1, gain=1)
idle(h, 1000)
ok(h.number is None and h.mode == 'auto' and h.pwr == 1, 'no map: LEDs still work')
ok(cmd(h, 'set 72') == 'N set 72 no map', 'no map: set refused')
for bad in ('set 5', 'set x', 'set', 'up 99', 'bogus', 'mode sleep', 'power on now'):
    ok(cmd(h, bad).endswith('unknown command'), 'rejects ' + bad)
sim.blink, sim.mode = True, 'low'
idle(h, 1500)
ok(h.mode == 'low', 'LEDs are still read while the digits blink')
sim.blink = False


for _ in range(12):
    if h.mapped:
        break
    sim.temp -= 1
    cmd(h, 'learn %d' % sim.temp)
ok(h.mapped and h.cfg == CFG, 'learn finds the wiring')
ok(cmd(h, 'learn 7') == 'N learn 7 unknown command', 'learn wants two digits')
for n, gp in enumerate((16, 17, 18, 19), 1):
    hits = []
    sim.edge = lambda pin, v: hits.append((pin, v))
    cmd(h, 'relay %d' % n)
    ok(hits == [(gp, 1), (gp, 0)], 'relay %d' % n)
del sim.edge
ok(cmd(h, 'raw') == 'A raw' and any(len(x.split()[1]) == 13 for x in h.link.out if x[0] == 'I'), 'raw')
# adc: a scanned lit LED, a line that never moves, and one that is high but not lit
ADC.volts = {26: [1.3, 0, 0, 0], 27: [0], 28: [3.3, 3.3, 3.3, 0]}
slow, slowest, h.link.fed = slowest, 0, now[0]
ok(cmd(h, 'adc') == 'A adc', 'adc')
ok([x for x in h.link.out if x[:7] == 'I point'] == [
    'I point 20 AUTO GP26: min 0.00 V, max 1.30 V, low 75%, middle 25%, high 0%',
    'I point 21 Hi GP27: min 0.00 V, max 0.00 V, low 100%, middle 0%, high 0%',
    'I point 22 Lo GP28: min 0.00 V, max 3.30 V, low 25%, middle 0%, high 75%'], 'adc numbers')
ok(0 < slowest < 100, 'adc feeds the watchdog all the time')
slowest = max(slow, slowest)
ok(cmd(h, 'adc 3') == 'N adc 3 unknown command', 'adc takes no number')
h2 = app.Heater(Link())
idle(h2, 1000)
ok(h2.mapped and h2.number == sim.temp, 'the map survives a restart')
ok('S d=70 lit=1 mode=auto pwr=1' in history, 'status line')
ok(slowest < 4000, 'watchdog fed in time, slowest %d ms' % slowest)
print('%d checks, %d failures' % (checks, fails))
sys.exit(1 if fails else 0)
