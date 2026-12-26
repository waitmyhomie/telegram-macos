import subprocess, sys, os, time
import uiautomation as ui
here = os.getcwd().replace('\\', '/')
app, name = sys.argv[1], sys.argv[2]
def say(*a): print('FACT', name, *a, flush=True)
def walk(c, depth=0, out=None):
    out = [] if out is None else out
    for x in c.GetChildren():
        out.append(x); walk(x, depth + 1, out)
    return out
def show(title, root):
    items = walk(root)
    say(title, len(items), 'controls')
    for x in items:
        if x.ControlTypeName in ('EditControl',) or 'lear' in (x.Name or '') or 'earch' in (x.Name or ''):
            r = x.BoundingRectangle
            say('   ', x.ControlTypeName, repr(x.Name), (r.left, r.top, r.right, r.bottom), 'value', repr(x.GetValuePattern().Value) if x.ControlTypeName == 'EditControl' and x.GetValuePattern() else '')
    return items
p = subprocess.Popen([app, '--root', f'{here}/roots/{name}', '--sample', here + '/media', '--day', '--size', '1100x800', '--open', 'chat.screen', '--peer', '7770002'], stdout=open(name + '.log', 'w'), stderr=subprocess.STDOUT)
try:
    w = None
    for _ in range(60):
        time.sleep(1)
        w = next((c for c in ui.GetRootControl().GetChildren() if c.ProcessId == p.pid), None)
        if w: break
    say('window', w and w.Name, 'exit', p.poll())
    time.sleep(12)
    w.SetActive()
    items = show('chat', w)
    say('all', [(x.ControlTypeName[:-7], (x.Name or '')[:30]) for x in items][:70])
    ui.SendKeys('{Ctrl}f', waitTime=2)
    show('search open', w)
    ui.SendKeys('an', waitTime=3)
    items = show('typed', w)
    w.CaptureToImage(f'shots/{name}-typed.png')
    b = next((x for x in items if x.ControlTypeName == 'ButtonControl' and 'lear' in (x.Name or '')), None)
    if b:
        i = b.GetInvokePattern()
        say('invoke', bool(i), i and i.Invoke()); time.sleep(2)
        show('after clear', w)
        w.CaptureToImage(f'shots/{name}-cleared.png')
    else:
        say('NO CLEAR BUTTON'); say('buttons', [(x.Name or '')[:40] for x in items if x.ControlTypeName == 'ButtonControl'][:60])
finally:
    p.kill(); say('log', open(name + '.log', errors='replace').read()[-600:].replace('\n', ' | '))
