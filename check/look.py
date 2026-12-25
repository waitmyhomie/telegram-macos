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
jobs = [
    chat('chat-menu', C(1064, 32)), chat('chat-search', C(1024, 32) + ['--type', 'report', *W(3)]), chat('call-start', C(984, 32, 7)),
    chat('music-2s', C(851, 461, 2)), chat('music-later', C(851, 461, 6)), chat('gif-open', C(920, 186, 6)), chat('message-menu', M(1000, 722, 4)), chat('photo-message-menu', M(900, 250, 4)),
    chat('chat-up1', S(500)), chat('chat-up2', S(1500)), chat('chat-up3', S(5000)),
    chat('film-3s', C(871, 180, 3), own), chat('film-8s', C(871, 180, 8), own), chat('saved-up', S(2000), own),
    chat('group', [], group), chat('group-up', S(700), group), chat('group-top', S(5000), group), chat('attach-group', C(332, 768), group), chat('group-menu', C(1064, 32), group),
    chat('attach-location', C(332, 768) + C(395, 733, 6)), chat('attach-article', C(332, 768) + C(395, 761, 6)), chat('send-hold-menu', C(650, 768, 1) + ['--type', 'Later', *W(2)] + M(1070, 768)),
    chat('profile-friend', C(420, 32, 5)), chat('profile-group', C(420, 32, 5), group), chat('profile-channel', C(420, 32, 5), channel), chat('profile-friend-down', C(420, 32, 5) + S(-600)), chat('profile-avatar', C(332, 32, 6)),
    ('wallpapers', 'settings.appearance', C(690, 567, 6), None), ('add-account-menu', 'settings.root', M(138 * 2 - 32, 758, 4), None),
    ('log-out', 'settings.logout', C(550, 601, 8), None), ('lockdown-on', 'settings.lockdown', C(985, 90, 5), None), ('stickers-slow', 'settings.root', C(690, 690, 12), None), ('appearance-slow', 'settings.appearance', W(10), None),
    ('calls-tab', 'settings.root', C(117, 758, 8), None), ('compose', 'settings.root', C(271, 24, 4), None),
]
os.makedirs('shots', exist_ok=True)
def clip(*files):
    names = ','.join("'" + os.path.abspath('media/' + f) + "'" for f in files)
    subprocess.run(['powershell', '-NoProfile', '-Command', f'Set-Clipboard -Path {names}'], check=True)


paste = ['--key', 'ctrl-v', '--wait', '5']
L = W(10)
for name, files, more in (('photo-hover', ['photo.jpg'], [*L, '--hover', '550,392', *W(3)]), ('photo-click', ['photo.jpg'], L + C(550, 392, 9)), ('photo-actions', ['photo.jpg'], [*L, '--tap', 'actionsButton', *W(4)]),
                          ('photo-menu', ['photo.jpg'], L + M(550, 392, 4)), ('send-menu', ['photo.jpg'], L + M(677, 533, 4)),
                          ('film-click', ['video.mp4'], L + C(550, 392, 9)), ('audio-send', ['audio.m4a'], [*L, *K('return', 12)]), ('sticker-send', ['sticker.tgs'], [*L, *K('return', 12)]), ('photo-caption', ['photo.jpg'], [*L, '--type', 'With a caption', *W(2), *K('return', 10)])):
    try:
        clip(*files)
        look(name, 'chat.screen', *paste, *more, peer=friend)
    except Exception as e:
        print('FACT', name, repr(e)[:300], flush=True)
with ThreadPoolExecutor(2) as pool:
    for done in [pool.submit(look, name, screen, *steps, peer=peer) for name, screen, steps, peer in jobs]:
        done.result()
look('emoji-panel', 'chat.screen', *C(1017, 768), peer=friend)
look('emoji-stickers', 'chat.screen', *C(921, 763), peer=friend)
