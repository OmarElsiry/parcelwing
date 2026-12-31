"""General web packer for Joe Strout's open-source Soda and raylib-miniscript.
A project supplies its own directory with a main.ms. No external network at runtime.
"""
from pathlib import Path
from html import escape
import hashlib, json, zipfile, io
BASE = Path(__file__).resolve().parents[1]
LAB = BASE/'vendor'
RL = LAB/'raylib-miniscript'
SODA = LAB/'soda'

def package(sources, w, h, title, style="", prelude="", overlay="", extra=None):
    if not ('main.ms' in sources and 16 <= w <= 4096 and 16 <= h <= 4096):
        raise ValueError("Need main.ms and a valid canvas size")
    sources = dict(sources)
    blob = bytearray()
    manifest = []
    files = {'lib/'+p.name:p.read_bytes() for p in (SODA/'lib').glob('*') if p.suffix in ('.png','.ms')}
    for path, data in sources.items():
        if type(path) is not str or path.startswith(('lib/','/')) or '\\' in path or '..' in path or '<' in path or path in files:
            raise ValueError('Bad or reserved file name')
        files[path] = data.encode() if isinstance(data,str) else data
    for p, data in sorted(files.items()):
        manifest.append([p, len(blob), len(data)])
        blob.extend(data)
    licenses = []
    for name in ('soda', 'raylib-miniscript'):
        sha = json.loads((LAB/f'{name}-tree').read_text())['sha']
        licenses += ['https://github.com/JoeStrout/'+name+'/tree/'+sha, (LAB/name/'LICENSE').read_text()]
    licenses += ['This software uses raylib. https://www.raylib.com/']
    for f in ['raylib-license.txt','miniscript-license.txt','miniz-license.txt']:
        if (LAB/f).exists(): licenses.append((LAB/f).read_text())
    html = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>@TITLE@</title><style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body,html{width:100%;height:100%;margin:0;overflow:hidden;overscroll-behavior:none;background:#10141b;touch-action:none}
body{display:grid;place-items:center;color:#fff;font-family:system-ui,sans-serif}
#frame{position:relative;width:min(100vw,calc(100vh * @W@ / @H@));height:min(100vh,calc(100vw * @H@ / @W@));overflow:hidden}
#canvas{outline:0;border:0;user-select:none;display:block;position:absolute;inset:0;width:100%!important;height:100%!important;touch-action:none}
#canvas:focus-visible{outline:3px solid #fff3bc;outline-offset:-4px}
#portrait{display:none}
@media(orientation:portrait) and (max-aspect-ratio:9/10){
 #portrait{display:block;position:fixed;inset:auto 6vw calc(50% - 28.125vw - 88px);padding:16px 0;text-align:center;font:700 16px/1.45 system-ui,sans-serif;color:#fff1d1}
}
#status{position:absolute;inset:0;display:grid;place-items:center;text-align:center;background:#16191f}
#status[hidden]{display:none}
@STYLE@
</style></head><body>
<div id="frame"><canvas width="@W@" height="@H@" aria-label="@TITLE@" id="canvas" tabindex="0"></canvas>
<div role="status" id="status">Loading…</div>@OVERLAY@</div>
<div id="portrait">Turn your device sideways for a larger view.</div>
<script>
'use strict';
const surface=document.getElementById('canvas'),statusNode=document.getElementById('status');
const files=@FILES@;
function oops(){statusNode.hidden=false; statusNode.textContent='Unable to load. Try reloading in a browser with WebGL enabled.'}
surface.addEventListener('contextmenu',e=>e.preventDefault());
surface.addEventListener('webglcontextlost',oops);
surface.addEventListener('pointerdown',()=>{surface.focus({preventScroll:true})});
const packed=fetch('assets.bin').then(r=>{if(!r.ok)throw Error(r.status);return r.arrayBuffer()});
let bytes;
var Module={canvas:surface,print(line){if(line==='FRAME_READY'){statusNode.hidden=true;window.dispatchEvent(new Event('sodaready'))}else console.log(line)},printErr(s){console.warn(s)},onAbort:oops, preRun:[()=>{
  FS.mkdirTree('/assets');
  for(let [path,offset,size] of files) {
    const absolute='/assets/'+path;
    FS.mkdirTree(absolute.substring(0,absolute.lastIndexOf('/')));
    FS.writeFile(absolute, bytes.subarray(offset,offset+size));
  }
  bytes=null;
}]};
@PRELUDE@
packed.then(raw=>{bytes=new Uint8Array(raw);let js=document.createElement('script');js.src='raylib-miniscript.js';js.onerror=oops;document.body.append(js)}).catch(oops);
</script></body></html>"""
    for k,v in {'W':w,'H':h,'TITLE':escape(title),'STYLE':style,'OVERLAY':overlay,'PRELUDE':prelude,'FILES':json.dumps(manifest,separators=(',',':'))}.items():
        html = html.replace('@'+k+'@',str(v))
    out = {'index.html':html.encode(), 'assets.bin':bytes(blob),
           'licenses.txt':'\n\n'.join(licenses).encode()}
    for ext in ['js','wasm']:
        p=RL/'docs'/('raylib-miniscript.'+ext)
        out[p.name]=p.read_bytes()
    if extra:
        for k,v in extra.items():
            if '/' in k or k in out:raise ValueError('Reserved output name')
            out[k]=v
    return out

def zipped(files,ymd):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for k,v in sorted(files.items()):
            z=zipfile.ZipInfo(k,date_time=tuple(ymd)+(0,0,0))
            z.external_attr=0o100644<<16
            archive.writestr(z,v,compress_type=zipfile.ZIP_DEFLATED)
    return buf.getvalue()

