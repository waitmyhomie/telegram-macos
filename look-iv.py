import ctypes, os, subprocess, sys, time
from ctypes import wintypes
from PIL import ImageGrab
app, here = sys.argv[1], os.getcwd().replace('\\', '/')
u = ctypes.windll.user32
u.SetProcessDPIAware()
u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]


class Mode(ctypes.Structure):
    _fields_ = [('name', wintypes.WCHAR * 32), ('a', wintypes.WORD * 4), ('fields', wintypes.DWORD), ('b', wintypes.LONG * 4), ('c', wintypes.SHORT * 5), ('form', wintypes.WCHAR * 32), ('log', wintypes.WORD), ('bits', wintypes.DWORD), ('width', wintypes.DWORD), ('height', wintypes.DWORD), ('d', wintypes.DWORD * 10)]


m = Mode(); m.a[2] = ctypes.sizeof(Mode); m.fields = 0x180000; m.width, m.height = 1600, 1200
print('FACT resolution', u.ChangeDisplaySettingsW(ctypes.byref(m), 0), u.GetSystemMetrics(0), u.GetSystemMetrics(1), flush=True)
K = dict(esc=0x1B, enter=0x0D, space=0x20, down=0x28, up=0x26, end=0x23, home=0x24, shift=0x10, ctrl=0x11, alt=0x12, left=0x25)
FAR = {0x28, 0x26, 0x23, 0x24, 0x25}


def key(*names):
    codes = [K.get(n) or ord(n.upper()) for n in names]
    for c in codes: u.keybd_event(c, u.MapVirtualKeyW(c, 0), 1 if c in FAR else 0, 0); time.sleep(.05)
    for c in reversed(codes): u.keybd_event(c, u.MapVirtualKeyW(c, 0), 3 if c in FAR else 2, 0); time.sleep(.05)


class Run:
    def __init__(self, name):
        self.name, self.folder = name, f'{here}/shots/{name}'
        os.makedirs(self.folder)
        self.log = open(self.folder + '/app.log', 'w')
        self.p = subprocess.Popen([app, '--root', f'{here}/roots/{name}', '--sample', here + '/fixtures', '--day', '--size', '1100x760', '--open', 'chat.screen', '--peer', '7770002'], stdout=self.log, stderr=self.log)

    def windows(self):
        found = []
        def each(h, _):
            pid = wintypes.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if pid.value == self.p.pid and u.IsWindowVisible(h):
                t = ctypes.create_unicode_buffer(300); u.GetWindowTextW(h, t, 300)
                r = wintypes.RECT(); u.GetClientRect(h, ctypes.byref(r)); q = wintypes.POINT(0, 0); u.ClientToScreen(h, ctypes.byref(q))
                found.append((h, t.value, q.x, q.y, r.right, r.bottom))
            return True
        u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)(each), 0)
        return found

    def wait(self, test, seconds):
        for _ in range(int(seconds * 2)):
            f = [w for w in self.windows() if test(w)]
            if f: return f[0]
            if self.p.poll() is not None: raise Exception(f'app ended {self.p.poll():#x}')
            time.sleep(.5)

    def shot(self, name, pause=1.0):
        time.sleep(pause)
        ImageGrab.grab().save(f'{self.folder}/{name}.png')
        print('FACT  ', self.name, name, [w[1:] for w in self.windows() if w[4] > 60], flush=True)

    def hit(self, x, y, w=None):
        h, _, ox, oy, _, _ = w or self.page()
        u.SetCursorPos(ox + x, oy + y); time.sleep(.6)
        u.mouse_event(2, 0, 0, 0, 0); time.sleep(.15); u.mouse_event(4, 0, 0, 0, 0)

    def page(self):
        return next(w for w in self.windows() if w[0] == self.article)

    def wheel(self, clicks):
        _, _, x, y, w, h = self.page()
        u.SetCursorPos(x + w // 2, y + h // 2); time.sleep(.3)
        for _ in range(abs(clicks)):
            u.mouse_event(0x800, 0, 0, 120 if clicks > 0 else -120 & 0xffffffff, 0); time.sleep(.025)

    def open(self):
        main = self.wait(lambda w: w[4] > 900, 90)
        time.sleep(14)
        self.shot('chat')
        for n in range(1, 5):
            main = self.wait(lambda w: w[0] == main[0], 5)
            self.hit(489, 637, main)
            w = self.wait(lambda w: 'Field Notes' in w[1], 6)
            if w:
                self.article = w[0]
                time.sleep(3)
                self.shot('open')
                print('FACT', self.name, 'opened on click', n, 'active', u.GetForegroundWindow() == w[0], flush=True)
                return
        self.shot('failed')
        raise Exception('the article did not open')


def links(r):
    r.hit(93, 159); r.shot('shelter')
    r.hit(90, 161); r.shot('after')
    key('esc'); r.shot('back')
    r.wheel(160); r.shot('top')
    r.hit(100, 206); r.shot('tide')
    r.wheel(160); r.shot('top2')


def find(r):
    key('ctrl', 'f'); r.shot('ctrlF')
    for c in 'needle': key(c)
    r.shot('typed', 1.5)
    for n in ('next2', 'next3', 'next1'): key('enter'); r.shot(n)
    key('shift', 'enter'); r.shot('prev3')
    key('esc'); r.shot('esc1')
    key('ctrl', 'g'); r.shot('ctrlG')
    key('esc'); r.shot('esc2'); key('esc'); r.shot('esc3', 2)


def keys(r):
    for name, k in (('space', ['space']), ('shiftspace', ['shift', 'space']), ('down', ['down']), ('up', ['up']), ('end', ['end']), ('home', ['home'])):
        key(*k); r.shot(name)
        if name == 'home': r.shot('home2', 2)
    key('esc'); r.shot('esc', 2)


def story(r):
    r.wheel(-150); r.shot('end')
    r.wheel(17); r.shot('before')
    r.hit(79, 249); r.shot('opened', 1.5)
    r.hit(99, 373); r.shot('story', 2)
    r.hit(70, 35); r.shot('firsttab', 1.5)
    key('esc'); r.shot('esc', 2)


for name, x, y, settle in (('first', 495, 624, 14), ('late', 495, 624, 35), ('low', 489, 637, 14)):
    r = Run(name)
    try:
        main = r.wait(lambda w: w[4] > 900, 90)
        time.sleep(settle)
        r.shot('chat')
        for n in (1, 2, 3):
            began = time.time()
            r.hit(x, y, next(w for w in r.windows() if w[0] == main[0]))
            r.shot(f'click{n}', .2)
            w = r.wait(lambda w: 'Field Notes' in w[1], 25)
            print('FACT', name, 'click', n, 'opened' if w else 'NOTHING', round(time.time() - began, 1), flush=True)
            r.shot(f'after{n}', 2)
            if w:
                key('esc'); time.sleep(2)
    except Exception as e:
        print('FACT', name, 'STOPPED', repr(e)[:300], flush=True)
    r.p.kill(); r.p.wait(); r.log.close()
