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


jobs = [
    ('chat', 'chat.screen', [], friend), ('chat-up', 'chat.screen', ['--scroll', '700,400,0,900', '--wait', '3'], friend),
    ('group', 'chat.screen', [], group), ('group-up', 'chat.screen', ['--scroll', '700,400,0,700', '--wait', '3'], group),
    ('channel', 'chat.screen', [], channel), ('saved', 'chat.screen', [], own),
    ('send-text', 'chat.screen', ['--type', 'Hello from Windows', '--key', 'return', '--wait', '3'], friend),
    ('send-photo', 'chat.screen', drop('photo.jpg'), friend),
    *[(f'profile-{n}', 'peerinfo.root', [], p) for n, p in (('friend', friend), ('group', group), ('channel', channel), ('own', own))],
    *[(p, p, [], None) for p in """settings.root settings.general settings.notifications settings.privacy settings.privacy.messages settings.blocked settings.sessions settings.twostep
        settings.data_storage settings.auto_download settings.network_usage storage.usage storage.chats proxy.list proxy.edit settings.language settings.appearance settings.skins
        settings.lockdown settings.archive settings.shortcuts settings.litemode settings.username settings.editAccountInfo settings.logout settings.about stickers.installed
        calls.recent calls.settings calls.groupsettings calls.rating""".split()],
]
os.makedirs('shots', exist_ok=True)
def clip(*files):
    names = ','.join("'" + os.path.abspath('media/' + f) + "'" for f in files)
    subprocess.run(['powershell', '-NoProfile', '-Command', f'Set-Clipboard -Path {names}'], check=True)


paste = ['--key', 'ctrl-v', '--wait', '5']
for name, files, more in (('paste-photo', ['photo.jpg'], []), ('paste-photo-send', ['photo.jpg'], ['--key', 'return', '--wait', '5']), ('paste-photos', ['photo.jpg', 'photo.png'], []),
                          ('paste-video', ['video.mp4'], []), ('paste-video-send', ['video.mp4'], ['--key', 'return', '--wait', '8']), ('paste-file', ['notes.txt'], []),
                          ('paste-file-send', ['notes.txt'], ['--key', 'return', '--wait', '5']), ('paste-audio', ['audio.m4a'], []), ('paste-sticker', ['sticker.tgs'], [])):
    try:
        clip(*files)
        look(name, 'chat.screen', *paste, *more, peer=friend)
    except Exception as e:
        print('FACT', name, repr(e)[:300], flush=True)
with ThreadPoolExecutor(2) as pool:
    for done in [pool.submit(look, name, screen, *steps, peer=peer) for name, screen, steps, peer in jobs]:
        done.result()
for name, steps in (('sign-in', []), ('sign-in-qr', ['--key', 'tab', '--wait', '1'])):
    try:
        signed_out(name, *steps)
    except Exception as e:
        print('FACT', name, repr(e)[:300])
