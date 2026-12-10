# PC test of main.py, the loader: uploads through tools/heater.py's real code, lost and damaged
# lines, crashes and bad starts. Run: python pico/test_main.py
import asyncio, os, sys, tempfile, time, types
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, HERE + '/../tools']
import heater as tool

now = [0]
time.ticks_ms = lambda: now[0]
time.ticks_diff = lambda a, b: a - b


def sleep_ms(ms):
    now[0] += ms


time.sleep_ms = sleep_ms


class Reset(Exception):
    pass


def reset():
    raise Reset


class UART:
    def __init__(self, *a, **k):
        self.rx, self.tx = b'', []

    def any(self):
        return len(self.rx)

    def read(self):
        r, self.rx = self.rx, b''
        return r

    def write(self, s):
        self.tx.append(s)


class Poll:
    def register(self, *a): pass
    def poll(self, t): return []


pins, cause = {}, [1]
machine = types.SimpleNamespace(
    UART=UART, reset=reset, PWRON_RESET=1, WDT_RESET=3, reset_cause=lambda: cause[0],
    WDT=lambda timeout: types.SimpleNamespace(feed=lambda: None), mem32={},
    Pin=type('Pin', (), {'OUT': 1, '__init__': lambda s, n, m=0, value=0: pins.__setitem__(n, value)}))
sys.modules['machine'] = machine
import select, gc
select.poll, select.POLLIN, gc.mem_free = Poll, 1, lambda: 99999
sys.print_exception = lambda e, f: f.write('Traceback\n' + repr(e))
import main
main.print = lambda *a: None
checks = fails = 0


def ok(cond, what):
    global checks, fails
    checks += 1
    if not cond:
        fails += 1
        print('FAIL', what)


class Wire:
    """Connects the PC tool to the loader. drop/garble: which sends go wrong."""
    def __init__(self, link, drop=(), garble=()):
        self.link, self.drop, self.garble, self.n = link, drop, garble, 0

    async def send(self, line):
        self.n += 1
        if self.n in self.garble:
            line = line[:-4] + 'zz'
        self.link.uart.rx = b'' if self.n in self.drop else ('C ' + line + '\n').encode()
        self.link.uart.tx.clear()
        self.app_lines = self.link.lines()
        for s in self.link.uart.tx:
            self.on_line(s.strip())


def connect(link, **k):
    w = Wire(link, **k)
    h = tool.Heater(w, show=lambda s: None)
    w.on_line = h.on_line
    return h


real_wait = asyncio.wait_for
asyncio.wait_for = lambda f, t: real_wait(f, min(t, 0.01))      # do not really wait for lost answers
os.chdir(tempfile.mkdtemp())
for name in ('app.py', 'display_map.py'):
    data = open(HERE + '/' + name, 'rb').read().replace(b'\r\n', b'\n')
    open(name, 'w').write('old')
    ok(asyncio.run(connect(main.Link()).push(name, data)) and open(name, 'rb').read() == data, 'push ' + name)
small = b'x = 1\n' * 100
ok(asyncio.run(connect(main.Link(), drop=(1, 3, 6)).push('app.py', small)), 'push with lost lines')
ok(open('app.py', 'rb').read() == small, 'content after lost lines')
ok(asyncio.run(connect(main.Link(), garble=(3,)).push('app.py', b'y = 2\n' * 100)) is not True, 'a damaged block is refused')
ok(open('app.py', 'rb').read() == small, 'old file survives a failed push')
ok(asyncio.run(connect(main.Link()).push('main.py', small)) is False, 'the loader cannot be replaced')
link = main.Link()
link.uart.rx = b'\x00\xffnoise\nset 9\nC set 72\n'
ok(link.lines() == ['set 72'], 'only prefixed lines count on the NodeMCU side')


def boot(app, why, stop_after=200000):
    """Start the loader as after a reset. Returns the lines it sent."""
    sys.modules.pop('app', None)
    if app is not None:
        sys.modules['app'] = types.SimpleNamespace(main=app)
    cause[0], sent = why, []
    real = main.Link.send
    main.Link.send = lambda self, s: sent.append(s)
    limit = now[0] + stop_after

    def tick(ms):
        now[0] += ms
        if now[0] > limit:
            raise KeyboardInterrupt
    time.sleep_ms = tick
    try:
        main.start()
    except Reset:
        sent.append('RESET')
    except KeyboardInterrupt:
        sent.append('RUNNING')
    main.Link.send = real
    return sent


def bad(link):
    pins[16] = 1
    raise ValueError('oops')


def good(link):
    while True:
        link.lines()
        time.sleep_ms(50)


r = boot(bad, machine.PWRON_RESET)
ok(r[0].startswith('E ValueError') and r[-1] == 'RESET', 'a crash is reported, then it restarts')
ok(pins[16] == 0, 'relays are off after a crash')
ok('oops' in open('crash').read(), 'the crash is saved')
boot(bad, machine.WDT_RESET), boot(bad, machine.WDT_RESET)
ok(boot(good, machine.WDT_RESET) == ['E loader only', 'RUNNING'], 'three bad starts: loader only')
ok(boot(good, machine.PWRON_RESET) == ['RUNNING'] and open('boots').read() == '0', 'a power cycle tries again')
print('%d checks, %d failures' % (checks, fails))
sys.exit(1 if fails else 0)
