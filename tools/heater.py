# Talks to the heater from a PC: through the NodeMCU over Wi-Fi, or straight to the Pico over USB.
# Run with the project's Python (.venv), which has ESPHome's and the serial libraries:
#   python tools/heater.py ping                     any Pico command, see pico/app.py and pico/main.py
#   python tools/heater.py "set 72" "mode high"     several in a row
#   python tools/heater.py watch                    print everything the Pico says (over Wi-Fi, not
#                                                   the "S ..." status lines: the NodeMCU keeps those)
#   python tools/heater.py push                     send app.py and display_map.py, then restart the Pico
#   --usb COM5    use the Pico's USB port          --host 192.168.x.x    if drheater.local does not resolve
import argparse, asyncio, hashlib, os, re, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK = 128


class Usb:
    def __init__(self, port):
        import serial
        self.port = serial.Serial(port, 115200, timeout=0)
        self.buf = b''

    async def start(self, on_line):
        async def reader():
            while True:
                self.buf += self.port.read(4096)
                *lines, self.buf = self.buf.split(b'\n')
                for line in lines:
                    on_line(line.decode('utf-8', 'replace').strip())
                await asyncio.sleep(0.01)
        self.task = asyncio.create_task(reader())

    async def send(self, line):
        self.port.write(('C ' + line + '\n').encode())

    async def stop(self):
        self.task.cancel()
        self.port.close()


class Wifi:
    def __init__(self, host):
        from aioesphomeapi import APIClient
        with open(ROOT + '/nodemcu/secrets.yaml', encoding='utf-8') as f:
            key = re.search(r'drheater_api_key: *"([^"]+)"', f.read()).group(1)
        self.api = APIClient(host, 6053, '', noise_psk=key)

    async def start(self, on_line):
        from aioesphomeapi import LogLevel
        await self.api.connect(login=True)
        _, actions = await self.api.list_entities_services()
        self.action = next(a for a in actions if a.name == 'pico')

        def log(msg):
            text = re.sub(r'\x1b\[[0-9;]*m', '', msg.message.decode('utf-8', 'replace'))
            m = re.search(r'\[pico(?::\d+)?\]:? ?(.*)', text)
            if m:
                on_line(m.group(1).strip())
        self.api.subscribe_logs(log, log_level=LogLevel.LOG_LEVEL_INFO)

    async def send(self, line):
        r = self.api.execute_service(self.action, {'line': line})
        if asyncio.iscoroutine(r):
            await r

    async def stop(self):
        await self.api.disconnect()


class Heater:
    def __init__(self, link, show=print):
        self.link, self.show, self.lines = link, show, asyncio.Queue()

    def on_line(self, line):
        self.lines.put_nowait(line)

    async def ask(self, line, timeout=90, quiet=False):
        """Send one command, show what comes back, return True when it was done."""
        short = ' '.join(line.split()[:2])
        while not self.lines.empty():
            self.lines.get_nowait()
        await self.link.send(line)
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                got = await asyncio.wait_for(self.lines.get(), end - time.monotonic())
            except asyncio.TimeoutError:
                break
            if got in ('A ' + line, 'A ' + short):
                quiet or self.show(got)
                return True
            if got.startswith('N ' + short):
                self.show(got)
                return False
            if got[:2] in ('I ', 'E ', 'S ') and not quiet:
                self.show(got)
        quiet or self.show('no answer to: ' + short)
        return None

    async def retry(self, line, tries=4):
        for _ in range(tries):
            r = await self.ask(line, timeout=3, quiet=True)
            if r is not None:
                return r
        return None

    async def push(self, name, data):
        compile(data, name, 'exec')                     # never send a file with a syntax error
        self.show('sending %s, %d bytes' % (name, len(data)))
        if not await self.retry('put %s %d' % (name, len(data))):
            return False
        for at in range(0, len(data), BLOCK):
            if not await self.retry('data %d %s' % (at, data[at:at + BLOCK].hex())):
                self.show('stopped at byte %d; the old file is untouched' % at)
                return False
        return await self.ask('end ' + hashlib.sha256(data).hexdigest(), timeout=10)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('commands', nargs='+')
    ap.add_argument('--usb')
    ap.add_argument('--host', default='drheater.local')
    a = ap.parse_args()
    link = Usb(a.usb) if a.usb else Wifi(a.host)
    h = Heater(link)
    await link.start(h.on_line)
    good = True
    try:
        for c in a.commands:
            if c == 'watch':
                while True:
                    print(time.strftime('%H:%M:%S'), await h.lines.get())
            elif c == 'push':
                for name in ('display_map.py', 'app.py'):
                    with open(ROOT + '/pico/' + name, 'rb') as f:
                        data = f.read().replace(b'\r\n', b'\n')
                    good = good and await h.push(name, data)
                good = good and await h.ask('reboot', timeout=5)
            else:
                good = await h.ask(c) and good
    finally:
        await link.stop()
    return 0 if good else 1


if __name__ == '__main__':
    try:
        sys.exit(asyncio.run(main()))
    except KeyboardInterrupt:
        pass
