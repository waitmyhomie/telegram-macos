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
    if code != 0:
        print('\n'.join('FACT    ' + l[:300] for l in log.splitlines() if 'no views' not in l and 'SQL error' not in l)[-3500:], flush=True)
    try:
        return json.load(open(f'shots/{name}.json', encoding='utf8'))
    except Exception:
        return []


def say(what, tree):
    keep = ('selection', 'default', 'accent', 'apply', 'dismiss', 'modal.container', 'chat-preview')
    print('FACT   ', what, len(tree), [(e['id'], e.get('label') or e.get('text'), e.get('value'), e.get('frame')) for e in tree if str(e.get('id')) in keep], flush=True)


A = 'settings.appearance'
T = ['--tap', 'theme_wallpaper', '--wait', '10']
C = ['--click', '433,748', '--wait', '6']
from concurrent.futures import ThreadPoolExecutor
def key(k): return ['--key', k, '--wait', '1']
tries = {
    'p1-click': (A, T + C),
    'p2-hover': (A, T + ['--hover', '433,748', '--wait', '1'] + C),
    'p3-double-space': (A, T + ['--click', '866,1496', '--wait', '6']),
    'p4-accent': (A, T + ['--click', '549,748', '--wait', '8']),
    'p5-open': ('wallpaper.picker', []),
    'p6-open-tap': ('wallpaper.picker', ['--wait', '4', '--tap', 'default', '--wait', '6']),
    'p7-keys': (A, T + key('tab') + key('tab') + key('enter') + ['--wait', '5']),
    'p8-press': (A, T + ['--mouse-down', '433,748', '--wait', '0.3', '--mouse-up', '433,748', '--wait', '6']),
}
def one(item):
    n, (page, steps) = item
    say(n, look(n, page, *steps, root=n))
    if n[:2] != 'p5': say(n + ' restart', look(n + '-r', A, *T, root=n))
with ThreadPoolExecutor(3) as pool: list(pool.map(one, tries.items()))
