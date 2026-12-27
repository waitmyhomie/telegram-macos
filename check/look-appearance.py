import json, os, shutil, subprocess, sys
here, app = os.getcwd(), sys.argv[1]
os.makedirs('shots', exist_ok=True)


def look(name, screen, *steps, root=None, size='1100x1500', app=app):
    folder = f'{here}/roots/{root or name}'
    cmd = ['xvfb-run', '-a', '-s', '-screen 0 1400x1700x24', app, '--root', folder, '--sample', here + '/media', '--day', '--size', size, '--open', screen, '--wait', '6', *steps, '--wait', '2', '--wait', '2', '--shot', f'{here}/shots/{name}.png', '--tree', f'{here}/shots/{name}.json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors='replace', timeout=150)
        code, log = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        code, log = 'timeout', str(e.stderr)[-1500:]
    print('FACT', name, 'exit', code, flush=True)
    if code != 0:
        print('\n'.join('FACT    ' + l[:260] for l in log.splitlines()[-10:]), flush=True)
    try:
        return json.load(open(f'shots/{name}.json', encoding='utf8'))
    except Exception as e:
        print('FACT    no tree', repr(e))
        return []


def find(tree, end):
    ids = [str(e['id']) for e in tree if e.get('id')]
    return next((i for i in ids if i == end), None) or next((i for i in ids if i.endswith('.' + end) or i.endswith('/' + end)), None)


def state(tree):
    return [{k: v for k, v in e.items() if k in ('id', 'text', 'label', 'value', 'on', 'enabled', 'selected', 'accessibility', 'traits')} for e in tree]


A = 'settings.appearance'
picker = ['--tap', 'theme_wallpaper', '--wait', '3']
def picked(tree):
    keep = ('selection', 'default', 'accent', 'builtin', 'apply', 'theme_wallpaper')
    return [(e['id'], e.get('label') or e.get('text'), e.get('value')) for e in tree if str(e.get('id')) in keep]
def themes(tree):
    return [(e['id'], e.get('value')) for e in tree if str(e.get('id')).startswith('theme.') and e.get('value') not in (None, '', False)]
def say(what, tree): print('FACT   ', what, len(tree), picked(tree), themes(tree), flush=True)
say('opened', look('t1-opened', A))
say('theme', look('t2-theme', A, '--tap', 'monochrome', '--wait', '2', root='theme'))
say('theme restart', look('t3-theme-restart', A, root='theme'))
say('background', look('b1-preview', A, *picker, '--tap', 'accent', '--wait', '3', root='back'))
say('applied', look('b2-applied', A, *picker, '--tap', 'accent', '--wait', '3', '--tap', 'apply', '--wait', '3', root='back'))
say('background restart', look('b3-restart', A, *picker, root='back'))
say('chat', look('b4-chat', 'chat.screen', root='back', size='1100x800'))
say('seed', look('e1-seed', A, *picker, '--tap', 'default', '--wait', '3', root='emoji', app=here + '/seed/Telegram'))
say('emoji restart', look('e2-restart', A, *picker, root='emoji'))
say('emoji second restart', look('e3-restart', A, *picker, root='emoji'))
say('emoji default', look('e4-default', A, *picker, '--tap', 'default', '--wait', '3', root='emoji'))
say('emoji default restart', look('e5-default-restart', A, *picker, root='emoji'))

