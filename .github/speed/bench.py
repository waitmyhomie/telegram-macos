from pathlib import Path
import re, subprocess as sp, time, statistics
from slow import collect
logs=Path("logs")
logs.mkdir(exist_ok=True)
patch=".github/speed/screen.patch"
files=[Path(l[6:]) for l in Path(patch).read_text().splitlines() if l.startswith('+++ b/')]
assert len(files)==3
args="--package-path packages/TelegramHost --scratch-path /d/b -Xswiftc -use-ld=lld -Xlinker -z -Xlinker nostart-stop-gc -Xlinker -lfreetype -Xlinker -lfontconfig -Xswiftc -Xfrontend -Xswiftc -warn-long-expression-type-checking=20 -Xswiftc -Xfrontend -Xswiftc -warn-long-function-bodies=20".split()
build=['swift','build','--target','TelegramStart',*args]
def run(name,cmd=build,fail=False):
    log=logs/(name+'.txt')
    with log.open('wb') as out:
        start=time.monotonic()
        result=sp.run(cmd,stdout=out,stderr=sp.STDOUT)
        elapsed=time.monotonic()-start
    text=log.read_text(errors='replace')
    print(name,elapsed,result.returncode)
    if fail:
        assert result.returncode and 'RebuildProbe4163' in text
        return
    if result.returncode:
        print(text[-1300:])
        print('\n'.join(l[:400] for l in text.splitlines() if 'error:' in l)[:2500])
        result.check_returncode()
    for key,ms in collect(text.splitlines()).items():
        if any(key[1].endswith(f.name) for f in files): print('TIME',name,ms,key)
    if cmd[1]=='test':
        print(text[-750:])
        assert re.search(r'Executed [1-9]\d* tests?, with 0 failures',text)
    return elapsed
for version in ['before','after']:
    sp.run(['git','apply',*(['-R'] if version=='before' else []),patch],check=True)
    run(version+'-warm')
    run(version+'-noop')
    for f in files:
        data=f.read_bytes()
        label=version+'-'+f.stem
        f.write_bytes(data+b'\n#error("RebuildProbe4163")\n')
        run(label+'-invalidation',fail=True)
        f.write_bytes(data)
        run(label+'-restore')
        times=[]
        for i in range(4):
            f.write_bytes(data+(b'\n' if i%2==0 else b''))
            times.append(run(label+str(i)))
        print('RESULT',label,statistics.median(times),min(times),max(times))
run('tests',['swift','test',*args,'--filter','StartWindowTests|StartLinksTests|StartThemeTests|StartMenuKeysTests'])
