"""Build Parcelwing from checked-in assets and pinned dependencies. No network I/O."""
from pathlib import Path
from hashlib import sha256
from soda_web import package, zipped

D = Path(__file__).resolve().parent
ROOT, OUT, ART = D.parent, D.parent/'dist', D.parent/'assets'
STYLE = """
body,html{background:#132f3d}
#status{background:linear-gradient(#88d2d8,#fdf1cd 80%);font:900 clamp(16px,3.4vmin,38px) system-ui;color:#183a49;letter-spacing:.03em}
#status:before{content:"";position:absolute;top:26%;width:12%;height:13%;box-shadow:0 4px 0 #cdad85;border:3px solid #21394c;border-radius:8%;
background:linear-gradient(148deg,transparent 49%,#ad7352 50% 51%,transparent 52%) 0 0 /50% 75% no-repeat,linear-gradient(212deg,transparent 49%,#ad7352 50% 51%,transparent 52%) 100% 0 /50% 75% no-repeat,#fff1d1;animation:air 2s ease-in-out infinite}
@keyframes air{0%,100%{transform:translate(-10%,0) rotate(-7deg)}50%{transform:translate(10%,-20%) rotate(6deg)}}
@media(prefers-reduced-motion:reduce){#status:before{animation:none}}
"""
def make(debug=False):
    ms = '\n'.join((D/(x+'.ms')).read_text() for x in ['main','routes','flight','paint','loop'])
    if debug:
        ms=ms.replace('// TEST FRAME', '''    print "QA|"+g.screen+"|"+g.i+"|"+g.phase+"|"+g.stop+"|"+g.x+"|"+g.y+"|"+g.slope+"|"+g.score+"|"+g.misses+"|"+g.down+"|"+g.aim+"|"+g.t+"|"+g.muted+"|"+g.gentle+"|"+g.focus+"|"+g.k''')
    sources = {p.name:p.read_bytes() for p in sorted(ART.glob('*.png'))}
    sources.update({'main.ms':ms,'flight.txt':'0','Lilita.ttf':(D/'LilitaOne-Regular.ttf').read_bytes(),
                    'Nunito.ttf':(ART/'NunitoHeavy.ttf').read_bytes()})
    js = (D/'sound.js').read_text()+'\n'+(D/'bridge.js').read_text()
    files = package(sources,1280,720,'Parcelwing',style=STYLE,prelude=js)
    page=files['index.html'].decode().replace('Loading…','Sorting the mail…')
    page=page.replace('aria-label="Parcelwing"', 'aria-label="Parcelwing. Tap or press Space to fly. Hold to slow the aim and release to launch. Up and Down adjust aim. P pauses, R restarts, M mutes, S toggles gentle mode, L opens routes, H opens help, Escape goes back."')
    files['index.html']=page.encode()
    files['licenses.txt']+=b'\n\n'+(D/'Lilita-OFL.txt').read_bytes()+b'\n\n'+(D/'Nunito-OFL.txt').read_bytes()+b'\n\n'+(ROOT/'LICENSE').read_bytes()+b'\n\nOriginal art and sound by Omar Motion, CC BY 4.0. https://creativecommons.org/licenses/by/4.0/\n'
    return files

if __name__ == '__main__':
    files = make()
    OUT.mkdir(exist_ok=True)
    for name,contents in files.items(): (OUT/name).write_bytes(contents)
    data=zipped(files,(2026,12,31))
    (OUT/'Parcelwing.zip').write_bytes(data)
    print('Parcelwing.zip',len(data),'bytes',sha256(data).hexdigest())
