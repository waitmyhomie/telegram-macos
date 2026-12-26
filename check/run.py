import os,subprocess,sys,json
from pathlib import Path
out=Path('shots');out.mkdir(exist_ok=True)
def run(name,steps):
    if name!=sys.argv[2]:return
    cmd=[sys.argv[1],'--root',str(Path(name).resolve()),'--sample',str(Path('media').resolve()),'--day','--size','1100x800','--wait','7',*steps.split(),"--wait","2","--wait","2",'--shot',f'shots/{name}.png','--tree',f'shots/{name}.json']
    if os.name!='nt':cmd=['xvfb-run','-a',*cmd]
    p=subprocess.run(cmd,capture_output=True,timeout=140)
    print(name,p.returncode,p.stdout[-400:],p.stderr[-400:],flush=True)
    f=out/(name+'.json')
    if f.exists():
        a=json.loads(f.read_bytes())
        print([(e.get('id'),e.get('text'),e['frame']) for e in a if e.get('id') in ('header-compose','toolDraw','canvas-area','color-row') or 'New Story' in str(e.get('text'))],flush=True)
menu='--click 271,25 --wait 2'
story=menu+' --hover 330,45 --wait 1 --click 330,45 --wait 3'
photo=story+' --wait 2 --hover 480,300 --wait 2 --drop 480,300,'+Path('media/photo.png').resolve().as_posix()+' --wait 3 --wait 3 --wait 2'
run('photo',photo)
run('draw',photo+' --tap toolDraw --wait 3')
run('letters',photo+' --tap toolText --wait 2 --wait 2 --type CanvasABC --wait 3')
run('commit',photo+' --tap toolText --wait 2 --wait 2 --commit CanvasABC --wait 2 --wait 2')
run('stroke',photo+' --tap toolDraw --wait 2 --wait 2 --mouse-down 490,300 --mouse-drag 520,390 --mouse-drag 600,280 --mouse-up 600,280 --wait 2')
keys={'photo':'toolDraw','draw':'tool-pen','letters':'canvas-edit-scrim','commit':'canvas-edit-scrim','stroke':'undo'}
name=sys.argv[2];tree=json.loads((out/(name+'.json')).read_bytes())
assert any(e.get('id')==keys[name] and e.get('visible') for e in tree),name
