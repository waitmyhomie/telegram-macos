import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.getcwd().replace('\\', '/')
app = sys.argv[1]
only = set(sys.argv[2:])
friend, group, channel, own = 7770002, 7770100, 7770200, 7770001


def look(name, screen, *steps, peer=None, size='1100x800', env=None):
    if only and name not in only:
        return []
    root = f'{here}/roots/{name}'
    cmd = [app, '--root', root, '--sample', here + '/media', '--day', '--size', size, '--open', screen]
    if peer:
        cmd += ['--peer', str(peer)]
    cmd += ['--wait', '6', *steps, '--wait', '2', '--wait', '2', '--shot', f'{here}/shots/{name}.png', '--tree', f'{here}/shots/{name}.json']
    out = []
    try:
        r = subprocess.run(cmd, env=dict(os.environ, **(env or {})), capture_output=True, text=True, errors='replace', timeout=180)
        code, log = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        code, log = 'timeout', str(e.stderr)[-1500:]
    out.append(f'{name} exit {code if isinstance(code, str) else hex(code & 0xffffffff)}')
    out += ['   ' + line[:280] for line in log.splitlines() if line.strip() and 'SQL error 1: no such table' not in line][-14:]
    try:
        tree = json.load(open(f'shots/{name}.json', encoding='utf8'))
        out.append(f'   {len(tree)} elements; ids {sorted({str(e["id"])[-60:] for e in tree if e.get("id")})[:90]}')
        out.append(f'   texts {[str(e["text"])[:40] for e in tree if e.get("text")][:60]}')
    except Exception as e:
        tree = []
        out.append(f'   no tree {e!r}')
    print('\n'.join('FACT ' + line for line in out), flush=True)
    return tree


def signed_out(name, *steps):
    root = f'{here}/roots/{name}'
    r = subprocess.run([app, '--root', root, '--day', '--size', '1100x800', '--wait', '8', *steps, '--shot', f'{here}/shots/{name}.png', '--tree', f'{here}/shots/{name}.json'], capture_output=True, text=True, errors='replace', timeout=120)
    print(f'FACT {name} exit {hex(r.returncode & 0xffffffff)}', *('FACT    ' + l[:280] for l in (r.stdout + r.stderr).splitlines()[-10:]), sep='\n', flush=True)


def drop(*files):
    return ['--drop', '700,400,' + ','.join(f'{here}/media/{f}' for f in files), '--wait', '5']


group, channel = (1 << 32) + 7770100, (2 << 32) + 7770200
W = lambda n: ['--wait', str(n)]
C = lambda x, y, n=3: ['--click', f'{x},{y}', *W(n)]
S = lambda dy, x=700, n=3: ['--scroll', f'{x},400,0,{dy}', *W(n)]
chat = lambda name, steps, p=friend: (name, 'chat.screen', steps, p)
K = lambda k, n=3: ['--key', k, *W(n)]
M = lambda x, y, n=3: ['--menu', f'{x},{y}', *W(n)]
P_ = lambda x, y, n=4: ['--hover', f'{x},{y}', *W(1), '--mouse-down', f'{x},{y}', *W(1), '--mouse-up', f'{x},{y}', *W(n)]
T = lambda t, n=2: ['--type', t, *W(n)]
clipmenu = C(332, 768)
R = lambda x, y, n=4: ['--hover', f'{x},{y}', *W(1), '--click', f'{x},{y}', *W(n)]
poll = clipmenu + R(381, 676, 8) + T('Which day?') + R(545, 282, 1) + T('Friday') + R(545, 334, 1) + T('Sunday')
jobs = [
    chat('name-friend', R(420, 32, 10)), chat('name-group', R(420, 32, 10), group), chat('name-channel', R(420, 32, 10), channel), chat('avatar-channel', R(332, 32, 10), channel),
    *[chat(f'schedule-{n}', C(650, 768, 1) + T('Later') + M(1070, 768) + R(876, 655, n)) for n in (2, 10)],
    *[chat(f'poll-{n}', poll + R(550, 721, n), group) for n in (2, 10)],
    chat('schedule-moved', C(650, 768, 1) + T('Later') + M(1070, 768) + R(876, 655, 10) + ['--hover', '700,300', *W(1), '--hover', '720,320', *W(5)]),
]
os.makedirs('shots', exist_ok=True)
def clip(*files):
    names = ','.join("'" + os.path.abspath('media/' + f) + "'" for f in files)
    subprocess.run(['powershell', '-NoProfile', '-Command', f'Set-Clipboard -Path {names}'], check=True)


paste = ['--key', 'ctrl-v', '--wait', '5']
L = W(10)
H = lambda y: [*L, '--hover', f'550,{y - 60}', *W(2)]
draw = H(479) + P_(662, 479, 10) + ['--mouse-down', '450,350', '--mouse-drag', '520,400', '--mouse-drag', '600,380', '--mouse-up', '600,380', *W(3)]
for name, files, more in (*[(f'delete-{n}', ['photo.jpg'], H(479) + R(690, 479, n)) for n in (2, 10)],):
    try:
        clip(*files)
        look(name, 'chat.screen', *paste, *more, peer=friend)
    except Exception as e:
        print('FACT', name, repr(e)[:300], flush=True)
with ThreadPoolExecutor(2) as pool:
    for done in [pool.submit(look, name, screen, *steps, peer=peer) for name, screen, steps, peer in jobs]:
        done.result()
