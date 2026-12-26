import json, os, subprocess, time
here = os.getcwd()
group = (1 << 32) + 7770100
missed, second = '7770002_0_9000', '7770003_0_9002'


def command(name, screen, peer):
    return [here + '/app/Telegram', '--root', f'{here}/roots/{name}', '--sample', here + '/media', '--day', '--size', '1100x760', '--open', screen, *(['--peer', str(peer)] if peer else [])]


def page(name, screen, *steps, peer=None):
    cmd = ['xvfb-run', '-a', *command(name, screen, peer), '--wait', '8', *steps, '--wait', '2', '--wait', '2', '--shot', f'shots/{name}.png', '--tree', f'shots/{name}.json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors='replace', timeout=150)
        code, log = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        code, log = 'timeout', str(e.stderr)[-2000:]
    open(f'shots/{name}.log', 'w').write(log)
    print('FACT', name, 'exit', code, *['\nFACT    ' + l[:240] for l in log.splitlines() if l.strip()][-8:])
    try:
        tree = json.load(open(f'shots/{name}.json'))
        print('FACT    first', json.dumps(tree[-1])[:300])
        print('FACT    ids', sorted({str(e['id'])[-50:] for e in tree if e.get('id')})[:80])
        print('FACT    texts', [str(e['text'])[:50] for e in tree if e.get('text')][:80], flush=True)
        return tree
    except Exception as e:
        print('FACT    no tree', repr(e), flush=True)
        return []


def windows(name, screen, steps, peer=None, before=''):
    lines = ['openbox & sleep 1', ' '.join(command(name, screen, peer)) + f' {before} > shots/{name}.log 2>&1 & A=$!',
             'for i in $(seq 60); do xdotool search --onlyvisible --name Telegram > /dev/null 2>&1 && break; sleep 1; done; sleep 25',
             f'n=0; shot() {{ n=$((n+1)); import -window root shots/{name}-$n-$1.png; for w in $(xdotool search --onlyvisible --name . 2>/dev/null); do echo "FACT {name} $n $1: $(xdotool getwindowname $w) $(xdotool getwindowgeometry --shell $w | tr "\\n" " ")"; done; }}',
             'press() { xdotool mousemove --sync --window $1 $2 $3 sleep .6 mousedown ${4:-1} sleep .15 mouseup ${4:-1}; }',
             'main() { press $(xdotool search --onlyvisible --name "^Telegram$" | head -1) $1 $2 $3; }',
             'other() { press $(xdotool getactivewindow) $1 $2 $3; }',
             *steps, f'kill -0 $A && echo "FACT {name} still runs" || echo "FACT {name} has ended"', 'kill $A; sleep 1; kill -9 $A 2>/dev/null; true']
    open(f'{name}.sh', 'w').write('\n'.join(lines))
    subprocess.run(['xvfb-run', '-a', '-s', '-screen 0 1500x950x24', 'timeout', '200', 'bash', f'{name}.sh'])


def middle(tree, ending):
    for e in tree:
        if str(e.get('id', '')).endswith(ending):
            f = e.get('frame') or e.get('rect') or [e.get(k, 0) for k in ('x', 'y', 'width', 'height')]
            if isinstance(f, dict):
                f = [f[k] for k in ('x', 'y', 'width', 'height')]
            return int(f[0] + f[2] / 2), int(f[1] + f[3] / 2)


def words(tree, *names):
    for e in tree:
        if str(e.get('text', '')).lower() in names:
            print('FACT    found', json.dumps({k: e.get(k) for k in ('text', 'frame', 'path', 'visible')})[:300], flush=True)


page('delete-asked', 'calls.recent', '--menu', '400,133', '--wait', '2', '--click', '458,153', '--wait', '3')
page('new-call', 'calls.recent', '--click', '405,69', '--wait', '4')
enter = 'main 420 32; sleep 5; main 604 251; sleep 8; '
windows('settings', 'chat.screen', [enter + 'other 352 27; sleep 4; shot settings'], peer=group)
windows('room', 'chat.screen', [enter + 'shot room; other 185 75; sleep 4; shot invite; xdotool key Escape; sleep 2; other 120 540; sleep 3; xdotool type hello; sleep 1; shot message; xdotool key Escape; sleep 2; other 200 120 3; sleep 2; shot person; xdotool key Escape; sleep 2; other 260 540; sleep 4; shot left'], peer=group)
page('list', 'calls.recent')
page('list-menu', 'calls.recent', '--menu', '400,133', '--wait', '3')
page('names', 'calls.displayas', peer=group)
page('rating', 'calls.rating')
page('settings-alone', 'calls.groupsettings')
windows('call-back', 'calls.recent', ['main 400 133; sleep 6; shot calling'])
