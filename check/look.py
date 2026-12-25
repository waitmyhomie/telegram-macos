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
    out += ['   ' + line[:280] for line in log.splitlines() if line.strip()][-14:]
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
jobs = [
    chat('attach-menu', C(332, 768)), chat('emoji-panel', C(1017, 768)), chat('chat-menu', C(1064, 32)), chat('chat-search', C(1024, 32)),
    chat('call-start', C(984, 32, 6)),
    chat('music', C(853, 461, 3)), chat('gif-open', C(920, 186, 4)), chat('message-menu', ['--menu', '1000,722', *W(3)]),
    chat('chat-up1', S(-500)), chat('chat-up2', S(-1500)), chat('chat-up3', S(-4000)), chat('chat-down', S(1500)),
    chat('film-2s', C(871, 180, 2), own), chat('film-6s', C(871, 180, 6), own), chat('saved-up', S(-1500), own),
    chat('group', [], group), chat('group-up1', S(-600), group), chat('group-up2', S(-2000), group), chat('group-down', S(2000), group), chat('channel', [], channel),
    chat('profile-friend', C(340, 32, 4)), chat('profile-group', C(340, 32, 4), group), chat('profile-channel', C(340, 32, 4), channel), chat('profile-friend-down', C(340, 32, 4) + S(-600)),
    ('tab-contacts', 'settings.root', C(55, 758), None), ('tab-calls', 'settings.root', C(117, 758), None), ('new-call', 'calls.recent', C(698, 467, 4), None),
    ('my-profile', 'settings.root', C(690, 291, 4), None), ('add-account', 'settings.root', C(400, 240, 5), None), ('settings-down', 'settings.root', S(-900), None),
    ('stickers-page', 'settings.root', C(690, 690, 4), None), ('folders', 'settings.root', C(690, 731, 4), None), ('wallpapers', 'settings.appearance', C(690, 505, 5), None),
    ('log-out', 'settings.logout', C(550, 557, 6), None), ('hidden-chats', 'settings.privacy', C(690, 172, 4), None), ('lockdown-on', 'settings.lockdown', C(1015, 57, 4), None),
]
os.makedirs('shots', exist_ok=True)
def clip(*files):
    names = ','.join("'" + os.path.abspath('media/' + f) + "'" for f in files)
    subprocess.run(['powershell', '-NoProfile', '-Command', f'Set-Clipboard -Path {names}'], check=True)


paste = ['--key', 'ctrl-v', '--wait', '5']
for name, files, more in (('photo-hover', ['photo.jpg'], ['--hover', '550,392', *W(2)]), ('photo-click', ['photo.jpg'], C(550, 392, 5)), ('photo-actions', ['photo.jpg'], ['--tap', 'actionsButton', *W(3)]),
                          ('send-menu', ['photo.jpg'], ['--menu', '677,533', *W(3)]), ('photos-send', ['photo.jpg', 'photo.png'], ['--key', 'return', *W(6)]),
                          ('film-click', ['video.mp4'], C(550, 392, 5)), ('audio-send', ['audio.m4a'], ['--wait', '4', '--key', 'return', *W(6)]), ('sticker-send', ['sticker.tgs'], ['--wait', '4', '--key', 'return', *W(6)])):
    try:
        clip(*files)
        look(name, 'chat.screen', *paste, *more, peer=friend)
    except Exception as e:
        print('FACT', name, repr(e)[:300], flush=True)
with ThreadPoolExecutor(2) as pool:
    for done in [pool.submit(look, name, screen, *steps, peer=peer) for name, screen, steps, peer in jobs]:
        done.result()
for name, steps in (('sign-in-phone', C(550, 579)), ('sign-in-number', C(550, 579) + ['--type', '4915112345678', *W(2)]), ('sign-in-next', C(550, 579) + ['--type', '4915112345678', '--key', 'return', *W(6)]), ('sign-in-proxy', C(1070, 27))):
    try:
        signed_out(name, *steps)
    except Exception as e:
        print('FACT', name, repr(e)[:300])
