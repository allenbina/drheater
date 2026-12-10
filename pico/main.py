# main.py -- loader for the Raspberry Pi Pico (MicroPython). Starts app.py, the heater program.
#
# Copy it to the Pico over USB once, together with app.py and display_map.py. It never replaces
# itself, so however broken app.py is, a new one can still be sent through the NodeMCU:
#   - app.py crashes: the error is saved and sent, and only the commands below keep working. With
#     no commands for a minute, it restarts and tries again.
#   - app.py hangs: the watchdog restarts the Pico after 8 s.
#   - three bad starts in a row: app.py is left alone until "reboot" or a power cycle.
#
# Commands, from the NodeMCU with "C " in front, or typed over USB:
#   ping | ls | crash (show the last error) | reboot | safe (restart without app.py)
#   put NAME SIZE, then data OFFSET HEX ..., then end SHA256   (tools/heater.py does this)
# Answers: "A ..." done, "N ..." failed, "I ..." information, "E ..." crash.

import binascii
import gc
import hashlib
import io
import os
import select
import sys
import time
import machine

FILES = ('app.py', 'display_map.py', 'map.json')    # what may be replaced
RELAYS = (16, 17, 18, 19)
HEALTHY_MS = 60000
MAX_BAD = 3


def read(name, default=''):
    try:
        with open(name) as f:
            return f.read()
    except OSError:
        return default


def write(name, text):
    with open(name, 'w') as f:
        f.write(text)


def relays_off():
    for gp in RELAYS:
        machine.Pin(gp, machine.Pin.OUT, value=0)


class Link:
    def __init__(self, safe=False):
        self.uart = machine.UART(0, 115200, tx=machine.Pin(0), rx=machine.Pin(1), rxbuf=2048)
        self.keys = select.poll()
        self.keys.register(sys.stdin, select.POLLIN)
        self.buf = {'uart': '', 'usb': ''}
        self.wdt = None
        self.safe = safe
        self.healthy = False
        self.upload = None
        self.started = self.active = time.ticks_ms()

    def feed(self):
        if self.wdt:
            self.wdt.feed()
        if not self.healthy and not self.safe and time.ticks_diff(time.ticks_ms(), self.started) > HEALTHY_MS:
            self.healthy = True
            write('boots', '0')

    def send(self, line):
        print(line)
        self.uart.write(line + '\n')

    def split(self, source, text):
        """Add characters, return the complete lines."""
        out = []
        for ch in text:
            if ch in '\r\n':
                line = self.buf[source].strip()
                self.buf[source] = ''
                if line[:2] == 'C ':
                    out.append(line[2:].strip())
                elif source == 'usb' and line:          # the NodeMCU must use the prefix
                    out.append(line)
            elif len(self.buf[source]) < 400:
                self.buf[source] += ch
        return [line for line in out if line]

    def lines(self):
        """Commands meant for the app. The loader's own ones are handled here."""
        self.feed()
        got = []
        if self.uart.any():
            got += self.split('uart', ''.join(chr(b) for b in self.uart.read() if b < 128))
        while self.keys.poll(0):
            got += self.split('usb', sys.stdin.read(1))
        if got:
            self.active = time.ticks_ms()
        return [line for line in got if not self.own(line)]

    def own(self, line):
        w = line.split()
        f = getattr(self, 'do_' + w[0], None)
        if not f:
            return False
        short = ' '.join(w[:2])                         # do not echo a whole block of data
        try:
            err = f(*w[1:])
        except Exception as e:
            err = repr(e)
        self.send('N %s %s' % (short, err) if err else 'A ' + short)
        return True

    def do_ping(self):
        gc.collect()
        self.send('I %s, %d bytes free' % ('loader only' if self.safe else 'app running', gc.mem_free()))

    def do_ls(self):
        for name in os.listdir():
            self.send('I %s %d' % (name, os.stat(name)[6]))

    def do_crash(self):
        for line in read('crash', 'none').split('\n'):
            self.send('I ' + line)

    def do_reboot(self, boots='0'):
        relays_off()
        write('boots', boots)
        self.send('A reboot')
        time.sleep_ms(200)
        machine.reset()

    def do_safe(self):
        self.do_reboot(str(MAX_BAD))

    def do_put(self, name, size):
        if name not in FILES:
            return 'not allowed'
        self.upload = [name, int(size), 0]
        write('new', '')

    def do_data(self, offset, text):
        if not self.upload:
            return 'no put'
        data = binascii.unhexlify(text)
        at = int(offset)
        if at + len(data) == self.upload[2]:
            return None                                 # a repeat: the answer got lost
        if at != self.upload[2]:
            return 'expected %d' % self.upload[2]
        with open('new', 'ab') as f:
            f.write(data)
        self.upload[2] += len(data)

    def do_end(self, digest):
        if not self.upload:
            return 'no put'
        name, size, got = self.upload
        h = hashlib.sha256()
        with open('new', 'rb') as f:
            while True:
                part = f.read(512)
                if not part:
                    break
                h.update(part)
        if got != size or binascii.hexlify(h.digest()).decode() != digest:
            return 'damaged'
        self.upload = None
        try:
            os.remove(name)
        except OSError:
            pass
        os.rename('new', name)


def stop_watchdog():
    machine.mem32[0x40058000 + 0x3000] = 1 << 30        # RP2040 WATCHDOG_CTRL, clear ENABLE


def start():
    relays_off()
    boots = 0 if machine.reset_cause() == machine.PWRON_RESET else int(read('boots', '0') or 0)
    safe = boots >= MAX_BAD
    link = Link(safe)
    link.wdt = machine.WDT(timeout=8000)
    crashed = False
    try:
        if safe:
            link.send('E loader only')
        else:
            write('boots', str(boots + 1))
            try:
                import app
                app.main(link)
            except Exception as e:
                relays_off()
                crashed = True
                link.safe = True
                s = io.StringIO()
                sys.print_exception(e, s)
                write('crash', s.getvalue())
                link.send('E ' + repr(e))
        while True:
            for line in link.lines():
                link.send('N %s loader only' % line)
            if crashed and time.ticks_diff(time.ticks_ms(), link.active) > 60000:
                machine.reset()
            time.sleep_ms(10)
    except KeyboardInterrupt:                           # Thonny or mpremote over USB
        relays_off()
        stop_watchdog()
        raise


if __name__ == '__main__':
    start()
