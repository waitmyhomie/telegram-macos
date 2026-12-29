# Тема, фон и фон с эмодзи в полном приложении. Лежит в check/, рядом app/ и, если собрано, seed/
import json, os, subprocess, sys
here, app = os.getcwd(), sys.argv[1]
os.makedirs('shots', exist_ok=True)


def look(name, screen, *steps, root, size='1100x1500', app=app):
    cmd = ['xvfb-run', '-a', '-s', '-screen 0 1400x1700x24', app, '--root', f'{here}/roots/{root}', '--sample', here + '/media', '--day', '--size', size, '--open', screen, '--wait', '6', *steps, '--wait', '3', '--shot', f'{here}/shots/{name}.png', '--tree', f'{here}/shots/{name}.json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors='replace', timeout=150)
        code, log = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        code, log = 'timeout', str(e.stderr)[-1500:]
    print('FACT', name, 'exit', code, flush=True)
    open(f'shots/{name}.log', 'w').write(log)
    if code != 0:
        L = [l for l in log.splitlines() if 'no views' not in l and 'SQL error' not in l]
        k = next((n for n, l in enumerate(L) if 'rash' in l or 'Fatal' in l or 'rogram' in l), 0)
        print('\n'.join('FACT    ' + name + ' ' + l[:260] for l in L[max(0, k - 2):k + 45]), flush=True)
    try:
        return json.load(open(f'shots/{name}.json', encoding='utf8'))
    except Exception:
        return []


def say(what, tree):
    keep = ('selection', 'default', 'accent', 'apply', 'dismiss', 'modal.container', 'chat-preview')
    print('FACT   ', what, len(tree), [(e['id'], e.get('label') or e.get('text'), e.get('value'), e.get('frame')) for e in tree if str(e.get('id')) in keep], flush=True)


from concurrent.futures import ThreadPoolExecutor
def tap(*ids): return ['--wait', '4'] + [s for i in ids for s in ('--tap', i, '--wait', '6')]


# --tap не видит окно, открытое со страницы, поэтому окно фона открывается сразу
W, A = 'wallpaper.picker', 'settings.appearance'
SEED = here + '/seed/Telegram'


def one(root):
    seed = tap('default') if root.startswith('emoji') else []
    say(root + ' seed', look(root + '-0', W, *seed, root=root, app=SEED))
    for n in range(1, 5):
        say(f'{root} start {n}', look(f'{root}-{n}', W, root=root))


with ThreadPoolExecutor(2) as pool: [f.result() for f in [pool.submit(one, r) for r in ('emoji1', 'plain1', 'emoji2', 'plain2')]]
