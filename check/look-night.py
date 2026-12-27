# Ночной режим, поиск по настройкам и виджет оформления в полном приложении. Лежит в check/, запускает look-night.yml
import json, os, re, subprocess, sys
here, app = os.getcwd(), sys.argv[1]
os.makedirs('shots', exist_ok=True)


def look(name, screen, *steps, root='night', size='1100x1500'):
    cmd = ['xvfb-run', '-a', '-s', '-screen 0 1400x1700x24', app, '--root', f'{here}/roots/{root}', '--sample', here + '/media', '--day', '--size', size, '--open', screen, '--wait', '5', *steps, '--wait', '2', '--shot', f'{here}/shots/{name}.png', '--tree', f'{here}/shots/{name}.json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors='replace', timeout=120)
        code, log = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        code, log = 'timeout', str(e.stderr)[-1500:]
    print('FACT', name, 'exit', code, flush=True)
    if code != 0:
        print('\n'.join('FACT    ' + l[:260] for l in log.splitlines()[-8:]), flush=True)
    try:
        return json.load(open(f'shots/{name}.json', encoding='utf8'))
    except Exception:
        return []


def texts(tree):
    out = []
    for e in tree:
        t = e.get('text') or e.get('label')
        x = (e.get('frame') or [0])
        x = x[0] if isinstance(x, list) else x.get('x', 0)
        if t and x >= PANE and str(t) not in out: out.append(str(t))
    return out


PANE = 0
night = lambda t: ' / '.join(texts(t)[-34:])[:900]
A = 'settings.autonight'
t = look('n1-opened', A); print('FACT    frame', t and t[0].get('frame'), 'texts', night(t))
for name, taps in [('n2-scheduled', ['scheduled']), ('n3-theme', ['monochromeDark']), ('n4-restart', []), ('n5-sunrise', ['sunrise']), ('n6-off', ['disabled'])]:
    steps = [s for x in taps for s in ('--tap', x, '--wait', '2')]
    t = look(name, A, *steps)
    cards = [e['id'] for e in t if e.get('role') in ('radio', 'button') and e.get('value') in (True, 'true') and e.get('id')]
    print('FACT   ', 'selected', cards, 'has', [i for i in ('sunrise', 'from', 'to', 'update', 'nightAccent') if any(str(e.get('id')) == i for e in t)], '|', night(t), flush=True)
t = look('w1-system', 'widget.appearance', '--tap', 'system', '--wait', '1')
print('FACT    widget', [(e['id'], e.get('value')) for e in t if e.get('id') in ('system', 'dark', 'light')])
t = look('w2-night-page', A); print('FACT   ', night(t))
S = 'settings.root'
t = look('s1-empty', S, '--tap', 'search', '--wait', '2', root='search'); print('FACT   ', night(t))
t = look('s2-typed', S, '--tap', 'search', '--wait', '1', '--commit', 'Auto-Night', '--wait', '2', root='search')
rows = [(str(e['id']), e.get('text') or e.get('label')) for e in t if e.get('id') and e.get('tappable') and re.fullmatch(r'(.*[:.])?-?\d{5,}(:\d+)?', str(e['id'])) and not str(e['id']).startswith(('cp', 'avatar'))]
print('FACT    results', rows[:12], '|', night(t), flush=True)
if rows:
    t = look('s3-opened', S, '--tap', 'search', '--wait', '1', '--commit', 'Auto-Night', '--wait', '2', '--tap', rows[0][0], '--wait', '2', root='search'); print('FACT   ', night(t))
else:
    print('FACT    all ids', sorted({str(e['id']) for e in t if e.get('id')})[:140])
t = look('s4-recent', S, '--tap', 'search', '--wait', '2', root='search'); print('FACT   ', night(t))
if any(e.get('id') == 'clear' for e in t):
    t = look('s5-cleared', S, '--tap', 'search', '--wait', '2', '--tap', 'clear', '--wait', '1', root='search'); print('FACT   ', night(t))
t = look('s6-restart', S, '--tap', 'search', '--wait', '2', root='search'); print('FACT   ', night(t))
