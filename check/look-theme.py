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


from concurrent.futures import ThreadPoolExecutor
def tap(*ids): return ['--wait', '4'] + [s for i in ids for s in ('--tap', i, '--wait', '6')]


# --tap не видит окно, открытое со страницы, поэтому окно фона открывается сразу
W, A = 'wallpaper.picker', 'settings.appearance'
SEED = here + '/seed/Telegram'


def plain():
    say('default', look('d1-default', W, *tap('default'), root='plain'))
    say('default restart', look('d2-default-restart', W, root='plain'))
    say('default page', look('d3-default-page', A, root='plain'))


def color():
    say('preview', look('b1-preview', W, *tap('accent'), root='back'))
    say('applied', look('b2-applied', W, *tap('accent', 'apply'), root='back'))
    say('color restart', look('b3-restart', W, root='back'))
    say('color page', look('b4-page', A, root='back'))


def emoji():
    say('seed', look('e1-seed', W, *tap('default'), root='emoji', app=SEED))
    say('emoji restart', look('e2-restart', W, root='emoji'))
    say('emoji page', look('e3-page', A, root='emoji'))
    say('emoji to default', look('e4-default', W, *tap('default'), root='emoji'))
    say('emoji to default restart', look('e5-default-restart', W, root='emoji'))


jobs = [emoji] if os.path.exists(SEED) else [plain, color]
with ThreadPoolExecutor(2) as pool: [f.result() for f in [pool.submit(j) for j in jobs]]
