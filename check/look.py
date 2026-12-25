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
    cmd += ['--wait', '6', *steps, '--shot', f'{here}/shots/{name}.png', '--tree', f'{here}/shots/{name}.json']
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
jobs = [
    chat('name-friend', P_(420, 32, 12)), chat('name-friend-free', S(5000) + P_(420, 32, 12)), chat('name-group', P_(420, 32, 12), group), chat('name-channel', P_(420, 32, 12), channel),
    chat('info-friend', P_(1064, 32) + P_(903, 80, 12)), chat('info-group', P_(1064, 32) + P_(945, 80, 12), group),
    chat('call-mouse', P_(984, 32, 8)), chat('film-mouse', P_(871, 180, 8), own), chat('gif-mouse', P_(920, 186, 8)),
    chat('schedule-text', C(650, 768, 1) + T('Later') + M(1070, 768) + P_(876, 655, 20)),
    chat('poll-sent', clipmenu + C(381, 676, 8) + T('Which day?') + P_(545, 282, 1) + T('Friday') + P_(545, 334, 1) + T('Sunday') + P_(550, 721, 10), group),
]
os.makedirs('shots', exist_ok=True)
def clip(*files):
    names = ','.join("'" + os.path.abspath('media/' + f) + "'" for f in files)
    subprocess.run(['powershell', '-NoProfile', '-Command', f'Set-Clipboard -Path {names}'], check=True)


paste = ['--key', 'ctrl-v', '--wait', '5']
L = W(10)
H = lambda y: [*L, '--hover', f'550,{y - 60}', *W(2)]
draw = H(479) + P_(662, 479, 10) + ['--mouse-down', '450,350', '--mouse-drag', '520,400', '--mouse-drag', '600,380', '--mouse-up', '600,380', *W(3)]
for name, files, more in (('draw-done', ['photo.jpg'], draw + P_(750, 723, 12)), ('draw-sent', ['photo.jpg'], draw + P_(750, 723, 12) + K('return', 10)),
                          ('crop-done', ['photo.jpg'], H(479) + P_(635, 479, 10) + ['--mouse-down', '168,86', '--mouse-drag', '260,150', '--mouse-drag', '340,210', '--mouse-up', '340,210', *W(3)] + P_(692, 698, 12)),
                          ('film-cut', ['video.mp4'], H(463) + P_(663, 463, 12) + ['--mouse-down', '907,662', '--mouse-drag', '800,662', '--mouse-drag', '700,662', '--mouse-up', '700,662', *W(4)]),
                          ('film-cut-done', ['video.mp4'], H(463) + P_(663, 463, 12) + ['--mouse-down', '907,662', '--mouse-drag', '800,662', '--mouse-drag', '700,662', '--mouse-up', '700,662', *W(4)] + P_(750, 722, 15)),
                          ('delete-late', ['photo.jpg'], H(479) + P_(690, 479, 15)), ('schedule-photo', ['photo.jpg'], L + M(677, 533, 4) + P_(770, 486, 20))):
    try:
        clip(*files)
        look(name, 'chat.screen', *paste, *more, peer=friend)
    except Exception as e:
        print('FACT', name, repr(e)[:300], flush=True)
with ThreadPoolExecutor(2) as pool:
    for done in [pool.submit(look, name, screen, *steps, peer=peer) for name, screen, steps, peer in jobs]:
        done.result()
