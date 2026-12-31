#!/usr/bin/env python3
"""Original Parcelwing vector sprites. Run with /usr/bin/python3."""
from pathlib import Path
import math, io, argparse
import gi
gi.require_version('Rsvg', '2.0')
from gi.repository import Rsvg
import cairo
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'
parser = argparse.ArgumentParser()
parser.add_argument('--sheet', type=Path, help='optional contact-sheet output path')
args = parser.parse_args()
ASSETS.mkdir(exist_ok=True)
DARK = '#392c35'

def render(name, w, h, content):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g stroke-linejoin="round" stroke-linecap="round">{content}</g></svg>'''
    handle = Rsvg.Handle.new_from_data(svg.encode())
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    rect = Rsvg.Rectangle()
    rect.x, rect.y, rect.width, rect.height = 0, 0, w, h
    handle.render_document(cairo.Context(surface), rect)
    surface.write_to_png(str(ASSETS / (name + '.png')))

# A consistent silhouette across all frames; only scarf, tail and wing vary.
def bird(frame=0, resting=False, blink=False):
    a = [0, 1, 2, 3, 2, 1][frame]
    wing = [
      'M247 260 C218 247 196 216 192 183 Q189 156 204 130 Q205 165 219 180 Q216 141 231 115 Q232 151 246 168 Q245 128 261 105 Q261 146 282 167 Q314 191 324 218 Q336 249 310 272 Q282 286 247 260 Z',
      'M246 258 C212 249 185 227 177 199 Q171 176 180 150 Q190 181 207 190 Q195 158 207 133 Q217 165 234 177 Q229 144 244 124 Q250 160 277 176 Q312 195 323 221 Q335 251 309 272 Q280 285 246 258 Z',
      'M245 255 C208 255 172 242 156 220 Q143 203 144 179 Q163 204 184 208 Q164 184 169 160 Q188 186 209 191 Q200 165 211 147 Q228 173 259 185 Q307 199 322 222 Q337 249 309 272 Q277 284 245 255 Z',
      'M250 248 C216 257 194 287 190 319 Q187 343 200 365 Q206 336 220 325 Q216 355 230 374 Q237 346 251 336 Q253 361 270 375 Q272 348 290 329 Q318 309 322 280 Q324 256 301 246 Q276 235 250 248 Z',
    ][a]
    if resting:
        wing = 'M244 252 C205 250 180 270 178 299 Q175 325 189 344 Q198 322 212 315 Q208 336 221 349 Q234 326 251 318 Q251 335 264 344 Q278 317 302 303 Q327 288 317 264 Q306 243 278 242 Z'
    bands = ('M204 292 Q211 315 210 326 M222 281 Q229 304 228 320 M240 274 Q247 296 247 309' if resting or a == 3 else 'M218 208 Q232 231 257 239 M231 188 Q242 219 267 229 M248 174 Q257 207 280 219')
    scarf_y = [0,-8,-14,-5,7,10][frame] if not resting else 8
    tail_y = [0,-4,-9,0,5,4][frame] if not resting else 8
    eye = '<path d="M396 229 Q410 240 424 228" fill="none" stroke="#392c35" stroke-width="9"/>' if blink else '<ellipse cx="410" cy="224" rx="17" ry="21" fill="#302935"/><circle cx="416" cy="216" r="5.5" fill="#fff9df"/><circle cx="405" cy="231" r="2.5" fill="#fff9df"/>'
    legs = '<path d="M297 345 l-5 25 -16 9 m16 -9 13 7 M336 346 l3 25 -12 8 m12 -8 14 6" fill="none" stroke="#a2532f" stroke-width="7"/>' if resting else '<path d="M302 343 q-6 15 -1 23 m-1 -3 -11 5 m11 -4 9 4 M335 342 q-2 12 5 19 m-1 -3 -8 6 m8 -5 9 2" fill="none" stroke="#a2532f" stroke-width="6"/>'
    return f'''<g stroke="{DARK}" stroke-width="5">
    <g transform="translate(0 {scarf_y})"><path d="M348 270 C298 270 222 292 172 277 C144 269 121 253 98 246 C108 263 106 279 91 295 C134 307 172 314 213 308 C249 304 306 304 348 298 Z" fill="#bd3c30"/><path d="M274 296 C224 310 178 328 123 317 C133 329 132 344 120 356 C173 365 231 346 294 321 Z" fill="#e45b3e"/><path d="M112 290 Q181 305 232 297 M142 345 Q193 349 246 329" fill="none" stroke="#f5a076" stroke-width="5"/></g>
    <path d="M245 {291+tail_y} Q200 {273+tail_y} 150 {291+tail_y} Q173 {303+tail_y} 178 {319+tail_y} L151 {329+tail_y} Q201 {345+tail_y} 248 {323+tail_y} Z" fill="#644238"/>
    <path d="M214 265 C217 208 266 169 330 173 C385 176 425 209 433 258 C447 321 405 358 341 367 C282 373 228 347 217 311 C212 294 211 280 214 265 Z" fill="#a8613e"/>
    <path d="M229 299 C254 321 267 340 312 348 C352 356 395 340 410 316 C387 348 367 362 339 365 C283 371 242 345 229 317 Z" fill="#864830" stroke="none"/>
    <path d="M354 285 C373 277 403 278 419 294 Q416 329 385 347 Q365 358 341 352 Q356 340 358 321 Q361 302 354 285 Z" fill="#edc997" stroke="none"/>
    {legs}<path d="M337 191 C340 164 350 151 364 147 L363 163 Q382 148 394 153 Q386 164 388 176" fill="#79442f"/>
    <path d="M336 191 C348 174 375 168 395 174 C420 181 434 198 435 221 C440 246 427 268 407 278 C380 292 347 280 333 259 C319 238 321 211 336 191 Z" fill="#bb784d"/>
    <path d="M382 245 C397 230 422 238 429 254 C434 270 419 285 402 286 C382 288 365 273 369 260 Q371 252 382 245 Z" fill="#f0d39e" stroke="none"/>
    <ellipse cx="397" cy="263" rx="12" ry="7" fill="#d78a70" opacity=".68" stroke="none"/><path d="M396 199 Q408 193 418 201" fill="none" stroke="#f0c995" stroke-width="5"/>
    <path d="M427 232 Q452 228 473 242 Q455 248 434 250 Z" fill="#ed9c40"/><path d="M435 249 Q450 248 463 245 Q454 257 438 258 Z" fill="#cb6b31"/>{eye}
    <path d="M367 272 Q383 287 409 282" fill="none" stroke="#864e37" stroke-width="3"/>
    <path d="M286 280 Q318 279 338 271 L354 282 Q328 300 297 301 Z" fill="#d34c39"/><path d="M316 285 Q333 276 353 276 L362 298 Q343 310 319 309 Z" fill="#e45b3e"/><path d="M325 286 Q334 292 345 291" fill="none" stroke="#ffb080" stroke-width="4"/>
    <path d="M261 273 Q303 315 348 329" fill="none" stroke="#70412f" stroke-width="14"/><path d="M261 273 Q303 315 348 329" fill="none" stroke="#d49b64" stroke-width="5"/>
    <path d="M300 302 l25 -5 4 17 -25 5 Z" fill="#f8e9c9" stroke-width="3"/><path d="M301 303 l13 8 11 -12" fill="none" stroke="#c4775c" stroke-width="2"/><path d="M288 308 Q310 303 337 314 L344 349 Q324 360 297 350 Z" fill="#9e5c34"/><path d="M288 308 Q313 316 338 314 L339 328 Q318 336 291 324 Z" fill="#c5824c"/><path d="M311 323 l8 2 -1 9 -8 -2 Z" fill="#efc570" stroke-width="3"/>
    <path d="{wing}" fill="#844d37"/><path d="{bands}" fill="none" stroke="#c89465" stroke-width="8"/><path d="M238 250 Q262 268 293 258" fill="none" stroke="#d9a675" stroke-width="6"/>

    </g>'''

for i in range(6): render(f'bird{i}',640,512,bird(i))
render('perch',640,512,bird(0,True))
render('blink',640,512,bird(0,True,True))
render('stamp',144,144,'''<path d="M23 15 Q28 22 33 15 L43 15 Q48 22 53 15 L63 15 Q68 22 73 15 L83 15 Q88 22 93 15 L103 15 Q108 22 113 15 L123 15 L123 25 Q116 30 123 35 L123 45 Q116 50 123 55 L123 65 Q116 70 123 75 L123 85 Q116 90 123 95 L123 105 Q116 110 123 115 L123 126 L113 126 Q108 119 103 126 L93 126 Q88 119 83 126 L73 126 Q68 119 63 126 L53 126 Q48 119 43 126 L33 126 Q28 119 23 126 L15 126 L15 115 Q22 110 15 105 L15 95 Q22 90 15 85 L15 75 Q22 70 15 65 L15 55 Q22 50 15 45 L15 35 Q22 30 15 25 L15 15 Z" fill="#f6cd6f" stroke="#89562e" stroke-width="4"/><rect x="27" y="27" width="84" height="87" rx="3" fill="#df9c48" stroke="#fff0bc" stroke-width="3"/><circle cx="69" cy="69" r="30" fill="#f6d485"/><path d="M39 74 Q63 72 72 45 Q74 61 91 53 Q84 68 96 69 Q81 76 72 88 Q60 99 47 91 Q58 88 62 82 Q50 85 39 74 Z" fill="#fff2d2" stroke="#9b5c36" stroke-width="3"/><path d="M43 104 H95" stroke="#fff0bc" stroke-width="3"/>''')
render('hoop',192,192,'''<circle cx="96" cy="87" r="69" fill="none" stroke="#80542d" stroke-width="15"/><circle cx="96" cy="87" r="69" fill="none" stroke="#e6b757" stroke-width="10"/><path d="M40 45 A69 69 0 0 1 93 18 M153 128 A69 69 0 0 1 125 151" fill="none" stroke="#fff0ac" stroke-width="4"/><path d="M67 148 L47 176 L70 170 L79 187 L91 155 Z M125 148 L145 176 L122 170 L113 187 L101 155 Z" fill="#cf5140" stroke="#704334" stroke-width="4"/><path d="M64 156 l-8 11 15 -3 4 7 5 -15 M128 156 l8 11 -15 -3 -4 7 -5 -15" fill="#fff0d4"/><circle cx="96" cy="157" r="12" fill="#edc36b" stroke="#80542d" stroke-width="4"/><path d="M90 157 l5 5 8 -10" fill="none" stroke="#fff5ce" stroke-width="3"/>''')
render('box',224,240,'''<path d="M80 194 L74 220 H151 L145 194" fill="#683e36" stroke="#382d35" stroke-width="5"/><path d="M48 95 V185 Q48 203 67 203 H159 Q176 203 176 185 V95 Q176 38 112 38 Q48 38 48 95 Z" fill="#c84a3b" stroke="#382d35" stroke-width="6"/><path d="M112 39 Q176 39 176 95 V184 Q176 201 158 203 H136 Q148 197 148 182 V96 Q148 53 112 39 Z" fill="#a83831"/><path d="M54 91 Q58 47 111 44 Q155 46 164 76 Q125 63 84 74 Z" fill="#e46a50"/><path d="M42 98 Q112 85 182 98 L182 112 Q111 100 42 112 Z" fill="#e8b881" stroke="#382d35" stroke-width="5"/><rect x="70" y="124" width="84" height="22" rx="5" fill="#f8e9ce" stroke="#70483b" stroke-width="4"/><rect x="79" y="130" width="66" height="8" rx="3" fill="#50353a"/><path d="M94 160 h37 v25 H94 Z" fill="#f8e9ce" stroke="#70483b" stroke-width="3"/><path d="M95 162 l18 13 18 -13" fill="none" stroke="#c75843" stroke-width="3"/><path d="M177 109 L187 109 V54" fill="none" stroke="#70483b" stroke-width="7"/><path d="M188 56 L207 56 L207 75 L188 75 Z" fill="#f2c56b" stroke="#70483b" stroke-width="4"/><circle cx="187" cy="109" r="5" fill="#f4d081"/>''')
render('storm',280,200,'''<path d="M51 131 C22 133 15 113 23 94 C28 81 40 76 54 77 C53 51 77 34 100 43 C114 13 150 16 164 39 C188 26 215 43 215 69 C242 67 257 83 254 103 C251 121 240 130 219 131 Z" fill="#4c587a" stroke="#30364d" stroke-width="6"/><path d="M31 109 Q49 125 72 108 Q93 126 116 108 Q139 124 160 107 Q182 124 205 106 Q225 120 248 103 Q251 126 220 132 H52 Q31 132 25 116 Z" fill="#394560"/><path d="M68 72 Q75 51 96 54 M170 49 Q195 43 205 65" fill="none" stroke="#8790a6" stroke-width="6"/><path d="M139 120 L110 161 H132 L123 192 L170 145 H147 L160 120 Z" fill="#f6c967" stroke="#805936" stroke-width="5"/><path d="M48 155 l-5 10 M76 150 l-5 10 M203 151 l-5 10 M229 144 l-5 10" stroke="#7697a7" stroke-width="5"/>''')
render('letter',160,120,'''<path d="M17 31 Q16 26 24 26 H133 Q141 26 141 34 V92 Q141 98 133 98 H24 Q17 98 17 92 Z" fill="#f9eaca" stroke="#6d5147" stroke-width="4"/><path d="M20 33 L79 70 L138 33 M20 92 L62 63 M138 92 L97 63" fill="none" stroke="#c3a481" stroke-width="3"/><path d="M28 32 h12 l-8 9 h-9 M49 32 h12 l-8 9 h-12 M116 91 h-12 l8 -9 h12 M95 91 h-12 l8 -9 h12" fill="#cb5544"/><circle cx="79" cy="70" r="12" fill="#bd4939" stroke="#844037" stroke-width="3"/><path d="M74 70 l4 4 6 -7" fill="none" stroke="#f1c68a" stroke-width="2"/>''')

# A contact sheet with full-size and real gameplay-size previews.
if args.sheet:
    args.sheet.parent.mkdir(parents=True,exist_ok=True)
    names = [f'bird{i}' for i in range(6)] + ['perch','blink','stamp','hoop','box','storm','letter']
    sheet=Image.new('RGB',(1000,800),'#c6e4df'); d=ImageDraw.Draw(sheet)
    for i,name in enumerate(names):
        x=(i%4)*250; y=(i//4)*195
        im=Image.open(ASSETS/(name+'.png')).convert('RGBA'); im.thumbnail((230,165),Image.Resampling.LANCZOS)
        sheet.paste(im,(x+(250-im.width)//2,y+14+(165-im.height)//2),im)
        d.text((x+10,y+4),name,fill='#34434b')
        if name.startswith('bird'):
            small=Image.open(ASSETS/(name+'.png')).convert('RGBA').resize((100,80),Image.Resampling.LANCZOS)
            sheet.paste(small,(x+145,y+108),small)
    sheet.save(args.sheet)
print('Rendered sprites to', ASSETS)
