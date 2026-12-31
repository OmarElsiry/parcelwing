"""Original, locally rendered vector harbor art for Parcelwing."""
from pathlib import Path
import math, random, argparse
import gi
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
import cairo

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
W,H=1280,720
SCENES=[
 dict(name='coast0',sky='#8bd9d2',sky2='#d2eee0',haze='#f4d9a8',sea='#258b9a',sea2='#69c4b8',far='#a7c9b5',land='#e9a077',roof='#c55e55',light='#ffe5af',ink='#24566a',palm='#2f716c',cloud='#f4efd9',sun='#ffd181',mood='morning'),
 dict(name='coast1',sky='#efb48f',sky2='#f6d4aa',haze='#ffe3b5',sea='#347b8d',sea2='#68aaa5',far='#b2b2a2',land='#d98761',roof='#aa5149',light='#ffebc2',ink='#465567',palm='#55766a',cloud='#fff0d5',sun='#ffbf72',mood='afternoon'),
 dict(name='coast2',sky='#465b89',sky2='#a07f9e',haze='#d99a8c',sea='#243f6c',sea2='#527e8d',far='#777f96',land='#84647a',roof='#594b70',light='#ffd596',ink='#293650',palm='#375b64',cloud='#c9c6d3',sun='#ffe0a2',mood='dusk')]

def start(w=1280,h=720): return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
def P(d,f,stroke='none',sw=1,o=1): return f'<path d="{d}" fill="{f}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def R(x,y,w,h,f,rx=0,o=1): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" opacity="{o}"/>'
def C(x,y,r,f,o=1): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" opacity="{o}"/>'
def L(x,y,a,b,c,sw=2,o=1): return f'<path d="M{x},{y} L{a},{b}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" opacity="{o}"/>'
def done(p): return ''.join(p+['</svg>'])

def cloud(p,x,y,s,c,o=.28):
 p.append(P(f'M{x} {y+9*s} C{x+15*s} {y+2*s} {x+30*s} {y+4*s} {x+40*s} {y+8*s} C{x+54*s} {y-2*s} {x+72*s} {y+2*s} {x+80*s} {y+8*s} C{x+93*s} {y+2*s} {x+110*s} {y+6*s} {x+119*s} {y+12*s} Q{x+70*s} {y+20*s} {x} {y+9*s}Z',c,o=o))
def sun(p,x,y,r,c):
 p.extend([C(x,y,r*1.5,c,.12),C(x,y,r,c,.83),P(f'M{x-r*.48} {y+r*.15} Q{x} {y+r*.47} {x+r*.48} {y+r*.15}','none','#fff4d5',2,.6)])
def birds(p,x,y,s,c,o=.45):
 p.append(P(f'M{x} {y} q{9*s} {-8*s} {18*s} 0 q{10*s} {-9*s} {20*s} 0', 'none',c,1.5*s,o))

def palm(p,x,y,s,c,accent):
 # trunk emerges from the visible land/quay; crown fronds fan asymmetrically
 p.append(P(f'M{x-4*s} {y} Q{x+2*s} {y-30*s} {x+5*s} {y-79*s} L{x+10*s} {y-78*s} Q{x+8*s} {y-30*s} {x+8*s} {y}Z',c))
 cx=x+7*s; cy=y-78*s
 for a in [-163,-139,-116,-91,-66,-42,-18,8,31,57,82,111,139,163]:
  q=math.radians(a); ex=cx+math.cos(q)*43*s; ey=cy+math.sin(q)*26*s
  p.append(P(f'M{cx} {cy} Q{cx+math.cos(q)*19*s} {cy+math.sin(q)*12*s} {ex} {ey} Q{cx+math.cos(q+.4)*18*s} {cy+math.sin(q+.4)*15*s} {cx} {cy}Z',c))
  p.append(L(cx,cy,ex,ey,accent,1*s,.36))

def house(p,x,base,w,h,c,kind=0,seed=0,front=True):
 # Every roof, dome, opening, tank and awning is physically tied to this wall.
 rng=random.Random(seed); wall=[c['light'],c['land'],c['roof'],c['far']][seed%4]
 top=base-h; shade=c['roof'] if wall!=c['roof'] else c['ink']
 p.append(R(x,top,w,h,wall,1)); p.append(R(x+w*.78,top,w*.22,h,shade,0,.20))
 p.append(L(x+3,top+3,x+w-3,top+3,'#fff2d3',1,.55))
 if kind==0:
  p.append(P(f'M{x-4} {top+2} L{x+w*.49} {top-13} L{x+w+4} {top+2}Z',shade))
  p.append(L(x+5,top+1,x+w-5,top+1,'#fff1d0',1,.4))
 elif kind==1: # attached dome and little finial
  r=min(w*.30,18); p.append(P(f'M{x+w*.5-r} {top+3} Q{x+w*.5-r*.7} {top-r*.9} {x+w*.5} {top-r} Q{x+w*.5+r*.75} {top-r*.7} {x+w*.5+r} {top+3}Z',shade))
  p.append(R(x+w*.5-3,top-r-5,6,7,c['light'],2)); p.append(C(x+w*.5,top-r-6,2,c['roof']))
 elif kind==2: # rooftop water tank and pipes
  p.append(R(x+w*.56,top-16,w*.29,16,c['far'],3)); p.append(R(x+w*.56,top-16,w*.29,4,c['light'],2)); p.append(L(x+w*.61,top-2,x+w*.61,top+2,c['ink'],2))
 else:
  p.append(P(f'M{x+4} {top+2} L{x+w*.5} {top-20} L{x+w-3} {top+2}Z',shade)); p.append(R(x+w*.36,top-10,w*.28,4,c['light'],2))
 # openings with colored lintels, varying doors/windows
 for wx in [x+w*.20,x+w*.60]:
  ww=max(6,w*.13); wy=top+min(20,h*.28)
  p.append(P(f'M{wx} {wy+12} v-6 a{ww/2} {ww/2} 0 0 1 {ww} 0 v6Z',c['ink'],o=.76))
  p.append(L(wx+ww/2,wy+2,wx+ww/2,wy+12,c['light'],1,.65))
 if w>48 and h>46:
  dx=x+w*.42; dw=max(10,w*.18)
  p.append(P(f'M{dx} {base} v-20 a{dw/2} {dw/2} 0 0 1 {dw} 0 v20Z',c['ink'],o=.83))
  p.append(L(dx+dw/2,base-18,dx+dw/2,base-2,c['light'],1,.65))
 # striped cloth awning and posts on selected street-facing buildings
 if seed%3==0 and w>42:
  ax=x+w*.12; ay=top+h*.53; aw=w*.70
  p.append(P(f'M{ax} {ay} Q{ax+aw*.5} {ay-7} {ax+aw} {ay} L{ax+aw-2} {ay+9} L{ax+2} {ay+9}Z',c['light']))
  for q in range(3): p.append(P(f'M{ax+q*aw/3} {ay+1} l{aw/6} -2 l0 9 l{-aw/6} 0Z',c['roof']))

def skyline(p,c,idx):
 # Two overlapping hills replace a hard horizon stripe; the far village is bleached by haze.
 p.append(P('M0 477 Q115 449 244 470 T476 458 T730 471 T976 451 T1280 461 L1280 592 L0 592Z',c['far'],o=.72))
 p.append(P('M0 516 Q136 480 257 506 T492 488 T742 507 T990 482 T1280 502 L1280 613 L0 613Z',c['land'],o=.56))
 # distant miniature houses tucked into the pale ridge
 rng=random.Random(301+idx)
 for j in range(13):
  x=j*101+rng.randint(-12,12); w=rng.randint(35,65); h=rng.randint(22,41); y=535+rng.randint(-12,12)
  col=[c['far'],c['light'],c['land']][j%3]
  p.append(R(x,y-h,w,h,col,1,.78)); p.append(P(f'M{x-3} {y-h+1} l{w*.5} -9 l{w*.5} 9Z',c['roof'],o=.68))
  p.append(R(x+8,y-h+9,5,7,c['ink'],2,.45)); p.append(R(x+w-14,y-h+9,5,7,c['ink'],2,.45))
 # continuous waterfront fabric: varied rooflines share a sloped, connected quayside.
 xs=[-25,40,108,173,236,302,369,437,502,570,640,706,775,842,911,978,1044,1111,1177,1244]
 for j,x in enumerate(xs):
  w=[69,72,68,65,70,67,74,67,72,66,71,69,68,74,67,70,67,72,70,76][j]
  base=553+int(8*math.sin(j*.7))+ (8 if idx==1 and 650<x<1000 else 0)
  h=[48,66,55,72,43,63,51,76,48,61,54,70,46,64,56,75,47,62,53,72][(j+idx*3)%20]
  kind=(j*7+idx)%4
  house(p,x,base,w,h,c,kind,seed=j+idx*17)
 # intimate rooftops: water jars, rooftop screen, laundry lines, one cafe parasol fixed to roof terrace
 for x,y in [(176,489),(527,481),(736,488),(1084,477)]:
  p.append(R(x,y,27,8,c['roof'],3)); p.append(R(x+4,y-17,18,17,c['light'],4)); p.append(R(x+4,y-18,18,4,c['ink'],2))
 # laundry cord between two grounded roof corners; draped cloth panels
 p.append(L(373,488,470,478,c['ink'],1.4,.6))
 for j,(x,y,col) in enumerate([(385,486,c['light']),(401,484,c['roof']),(419,482,c['light']),(438,480,c['land'])]):
  p.append(P(f'M{x} {y} l13 -1 l-1 17 q-6 4 -12 0Z',col,o=.86)); p.append(L(x+2,y+2,x+11,y+1,c['ink'],.7,.4))
 # Cafe umbrella sits on a terrace and its pole visibly meets a table.
 if idx==0:
  x=642; y=506; p.append(P(f'M{x-28} {y} Q{x} {y-28} {x+29} {y}Z','#e26f5c')); p.append(L(x,y,x,y+24,c['ink'],2)); p.append(P(f'M{x-19} {y+25} Q{x} {y+18} {x+20} {y+25}Z',c['light']))
 # palm trunks root into the actual foreground quay, kept to outer quarters
 palm(p,92,566,.83,c['palm'],c['light']); palm(p,1183,567,.72,c['palm'],c['light'])
 if idx==1:
  # Ottoman-inspired minaret grows from broad attached mosque wall
  p.append(R(993,495,117,60,c['light'])); p.append(P('M985 497 Q1051 460 1118 497Z',c['roof']))
  p.append(R(1036,414,24,82,c['light'])); p.append(R(1032,449,32,6,c['roof'])); p.append(R(1033,418,30,5,c['roof']))
  p.append(P('M1036 414 L1048 383 L1060 414Z',c['roof'])); p.append(L(1048,383,1048,371,c['ink'],2)); p.append(C(1048,369,2,c['sun']))
  # smaller neighboring dome is attached directly to a low annex
  p.append(R(1120,518,63,37,c['land'])); p.append(P('M1125 520 Q1151 483 1178 520Z',c['roof']))
 elif idx==2:
  # fishing village crane and net gantry rooted in the quay
  p.append(R(1065,492,14,63,c['ink'])); p.append(L(1072,496,1168,473,c['ink'],5)); p.append(L(1158,476,1158,531,c['ink'],2)); p.append(L(1158,531,1170,531,c['light'],2))
  for q in range(5): p.append(L(1148+q*6,531,1148+q*6,548,c['light'],.8,.5))
  # clustered roof lanterns / tiled fish-market vents
  for x in [892,919,945]:
   p.append(R(x,529,20,26,c['roof'])); p.append(P(f'M{x-2} 529 l12 -10 l12 10Z',c['light'])); p.append(R(x+7,535,5,8,c['ink'],2))
 if idx==1:
  # broad old stone bridge, both abutments join the land; the arch remains open to the water.
  p.append(P('M762 559 L762 534 Q854 473 948 534 L948 559Z','#dfb181'))
  p.append(P('M791 559 Q855 499 919 559Z',c['land']))
  p.append(P('M762 534 Q854 473 948 534','none',c['roof'],5))
  for x in range(778,940,22): p.append(R(x,537,8,5,c['roof'],2,.75))
  p.append(R(750,556,210,8,c['roof'],2))

def lighthouse(p,x,y,s,c,lit=True):
 # lighthouse with plinth, alternating warm stripes, balcony brackets and glazed lantern room
 p.append(P(f'M{x-30*s} {y} L{x-21*s} {y-126*s} L{x+21*s} {y-126*s} L{x+30*s} {y}Z',c['light']))
 for yy in [-105,-67,-29]:
  p.append(P(f'M{x-25*s} {y+yy*s} L{x+25*s} {y+(yy+6)*s} L{x+26*s} {y+(yy+22)*s} L{x-26*s} {y+(yy+17)*s}Z',c['roof']))
 p.append(R(x-32*s,y-137*s,64*s,9*s,c['ink'],2)); p.append(L(x-35*s,y-126*s,x-35*s,y-116*s,c['ink'],2*s)); p.append(L(x+35*s,y-126*s,x+35*s,y-116*s,c['ink'],2*s))
 p.append(R(x-23*s,y-151*s,46*s,14*s,c['light'],2)); p.append(R(x-18*s,y-148*s,36*s,9*s,c['sun'],1,.48))
 p.append(P(f'M{x-26*s} {y-151*s} L{x} {y-174*s} L{x+26*s} {y-151*s}Z',c['roof']))
 p.append(C(x,y-160*s,3*s,c['sun']))
 if lit:
  p.append(P(f'M{x-20*s} {y-146*s} L{x-120*s} {y-161*s} L{x-120*s} {y-137*s}Z',c['sun'],o=.13))
  p.append(P(f'M{x+20*s} {y-146*s} L{x+106*s} {y-158*s} L{x+106*s} {y-137*s}Z',c['sun'],o=.10))
 p.append(P(f'M{x-43*s} {y} Q{x} {y-12*s} {x+43*s} {y} L{x+56*s} {y+10*s} L{x-55*s} {y+10*s}Z',c['ink']))

def boat(p,x,y,s,c,variant=0):
 ink=c['ink']; sail=[c['light'],'#fff0d0','#e9c9a0'][variant%3]; flip=[1,-1,1,-1][variant%4]
 # reflected hull shadow, hull seam, mast, lateen spar, and two fine rigging stays
 p.append(P(f'M{x-54*s} {y+23*s} Q{x} {y+28*s} {x+57*s} {y+22*s} q-24 12 -47 10Z',ink,o=.16))
 p.append(P(f'M{x-59*s} {y} Q{x} {y+15*s} {x+62*s} {y} L{x+43*s} {y+14*s} Q{x} {y+21*s} {x-42*s} {y+13*s}Z',ink))
 p.append(P(f'M{x-40*s} {y+7*s} Q{x} {y+17*s} {x+43*s} {y+7*s}', 'none',c['roof'],1.2*s,.9))
 mx=x+7*s*flip; top=y-86*s
 p.append(L(mx,y-2*s,mx,top,ink,2.5*s)); p.append(L(mx-3*s,y-72*s,mx+57*s*flip,y-8*s,c['light'],2.6*s))
 p.append(P(f'M{mx} {y-76*s} Q{mx+22*s*flip} {y-60*s} {mx+54*s*flip} {y-9*s} Q{mx+29*s*flip} {y-22*s} {mx+2*s} {y-30*s}Z',sail,ink,.7*s,.98))
 p.append(L(mx,y-72*s,mx-32*s*flip,y-10*s,ink,1*s,.55)); p.append(L(mx,y-3*s,mx+54*s*flip,y-7*s,ink,.8*s,.6))
 p.append(L(mx,y-87*s,mx+12*s*flip,y-93*s,c['roof'],1.4*s)); p.append(P(f'M{mx+12*s*flip} {y-93*s} l{8*s*flip} {3*s} l{-8*s*flip} {3*s}Z',c['roof']))

def water(p,c,idx,hero=False):
 # curved shoreline avoids a ruler-straight teal horizon and gives each port a different tide edge.
 if idx==0: d='M0 568 Q128 548 270 565 T530 560 Q690 544 823 565 T1090 554 Q1190 545 1280 556 L1280 720 L0 720Z'
 elif idx==1: d='M0 580 Q145 559 265 574 T495 567 Q612 555 706 580 Q852 607 973 572 T1280 559 L1280 720 L0 720Z'
 elif idx==2: d='M0 552 Q144 570 276 553 T522 564 Q670 577 802 554 T1049 566 Q1167 576 1280 550 L1280 720 L0 720Z'
 else: d='M0 580 Q160 558 320 574 T655 568 T995 563 T1280 554 L1280 720 L0 720Z'
 p.append(P(d,'url(#water)'))
 rng=random.Random(708+idx)
 # broad broken glints, groups follow the light angle of each scene
 for j in range(24):
  x=rng.randint(20,1260); y=rng.randint(575,709); length=rng.randint(20,116)
  col=c['sun'] if (idx==2 or (idx==1 and x>700)) else c['light']
  p.append(P(f'M{x} {y} q{length*.25} -3 {length*.5} 0 t{length*.5} 0','none',col,rng.choice([1,1.3,1.8]),rng.uniform(.11,.28)))
 # drifting bands of subtle darker blue-green current
 for j in range(7):
  x=(j*183+idx*71)%1130; y=604+j*15
  p.append(P(f'M{x} {y} q72 8 152 0','none',c['ink'],1.4,.13))

def scene(c,idx,hero=False):
 p=start(); p.append(f'<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{c["sky"]}"/><stop offset=".7" stop-color="{c["sky2"]}"/><stop offset="1" stop-color="{c["haze"]}"/></linearGradient><linearGradient id="water" x2="0" y2="1"><stop stop-color="{c["sea2"]}"/><stop offset="1" stop-color="{c["sea"]}"/></linearGradient></defs>')
 p.append(R(0,0,W,H,'url(#sky)'))
 if idx==2:
  for x,y,r in [(109,85,2),(254,141,1.6),(380,74,1.5),(563,123,1.9),(722,92,1.4),(943,74,1.6),(1151,135,1.5),(1193,76,1.8),(844,186,1.1),(312,206,1.2)]: p.append(C(x,y,r,'#f5e8d2',.76))
  # crescent moon, high and quiet
  p.append(C(1032,158,36,c['sun'],.84)); p.append(C(1048,146,31,c['sky'],.94))
 elif idx==1: sun(p,1070,174,41,c['sun'])
 else: sun(p,1050 if not hero else 1092,161 if not hero else 126,46 if not hero else 38,c['sun'])
 # only very low contrast cloud wisps cross the quiet flight field
 if not hero:
  cloud(p,606,201,.8,c['cloud'],.22); cloud(p,900,296,.67,c['cloud'],.18); cloud(p,352,332,.76,c['cloud'],.17)
 else:
  cloud(p,760,182,.72,c['cloud'],.55); cloud(p,1040,250,.58,c['cloud'],.36)
 # tiny coastal birds set high and pale
 birds(p,475,285,.55,c['ink'],.20); birds(p,515,302,.40,c['ink'],.17)
 skyline(p,c,idx)
 if idx==1:
  # bridge sits behind the tide; two abutments are buried in the sloping banks
  p.append(P('M744 583 L744 536 Q854 463 966 536 L966 583Z','#e3b483'))
  p.append(P('M784 583 Q855 499 926 583Z',c['haze']))
  p.append(P('M744 536 Q854 463 966 536','none',c['roof'],5)); p.append(R(732,578,246,10,c['roof'],3))
  for x in range(757,960,24): p.append(R(x,539,8,6,c['roof'],2,.78))
 # coastline and its reflections
 water(p,c,idx,hero)
 if idx==0:
  boat(p,329,622,.76,c,0); boat(p,768,651,.54,c,1); boat(p,994,615,.68,c,2)
  # foam catches at the lighthouse rock; beacon is unmistakable only here and in hero
  for x,y in [(1018,577),(1037,584),(1232,578),(1250,588)]: p.append(C(x,y,3,c['light'],.54))
  lighthouse(p,1158,554,1.02,c)
 elif idx==1:
  boat(p,235,628,.62,c,2); boat(p,650,661,.48,c,0); boat(p,1041,628,.73,c,1)
 elif idx==2:
  boat(p,212,620,.64,c,1); boat(p,566,657,.50,c,2); boat(p,882,613,.72,c,0); boat(p,1110,667,.43,c,1)
  # lantern glow and a long broken moon path converge into the tide.
  p.append(C(1098,557,18,c['sun'],.14)); p.append(C(1098,557,8,c['sun'],.27))
  for j in range(10):
   yy=581+j*12; xx=1000+(j%3)*13
   p.append(P(f'M{xx} {yy} q32 -3 67 0','none',c['sun'],2,.25))
 # irregular foreground quay shadows and small reflected dock posts
 p.append(P('M0 707 Q163 686 298 704 T583 701 Q727 690 846 704 T1118 695 L1280 699 L1280 720 L0 720Z',c['ink'],o=.33))
 return done(p)

def render_fg(c,idx):
 p=start(1344,250)
 # architectural framing is rooted on the bottom edge; center stays open for flight.
 p.append(P('M0 250 L0 162 Q45 136 97 160 L131 250Z',c['ink']))
 p.append(P('M0 202 Q58 171 130 196 L145 250 L0 250Z',c['roof']))
 palm(p,78,229,1.06,c['palm'],c['light'])
 # stone pots and a broad-leaf citrus plant, all on the quay floor
 p.append(P('M131 247 Q126 229 137 218 L137 207 Q132 199 136 193 L160 193 Q164 199 159 207 L160 218 Q173 230 168 247Z',c['light']))
 p.append(R(136,214,24,5,c['roof'],2)); p.append(P('M133 231 Q151 222 168 231 L164 240 L137 240Z',c['roof']))
 for k in range(5): p.append(L(140+k*4,218,140+k*4,230,c['ink'],1,.54))
 # right architectural mass has attached parapet, roof pots, and clipped palm
 p.append(P('M1204 250 L1227 175 Q1275 145 1344 169 L1344 250Z',c['ink']))
 p.append(P('M1206 250 L1240 198 Q1290 172 1344 192 L1344 250Z',c['land']))
 p.append(P('M1195 231 Q1262 207 1344 226 L1344 250 L1195 250Z',c['roof']))
 palm(p,1282,231,.82,c['palm'],c['light'])
 for x in range(1222,1344,23): p.append(P(f'M{x} 239 v-8 a4 4 0 0 1 8 0 v8Z',c['ink'],o=.8))
 # spare paired ripple marks along the bottom edge
 for x in [246,321,1021,1085]: p.append(P(f'M{x} 241 q22 -7 48 0','none',c['light'],2,.45))
 return done(p)

def hero(c):
 # turquoise morning poster, open title field and clear bird landing air at (890,300).
 p=start(); p.append(f'<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{c["sky"]}"/><stop offset=".72" stop-color="{c["sky2"]}"/><stop offset="1" stop-color="{c["haze"]}"/></linearGradient><linearGradient id="water" x2="0" y2="1"><stop stop-color="{c["sea2"]}"/><stop offset="1" stop-color="{c["sea"]}"/></linearGradient></defs>')
 p.append(R(0,0,W,H,'url(#sky)'))
 # airy cream cloud bank stays right of the generous title field
 p.append(P('M726 153 C742 130 768 136 786 150 C799 117 837 112 858 141 C881 115 920 126 930 151 C955 139 979 148 989 169 Q900 182 726 169Z',c['cloud'],o=.84))
 p.append(P('M1036 258 Q1057 243 1074 255 Q1087 230 1112 249 Q1137 234 1150 256 Q1172 250 1196 274 Q1125 286 1036 274Z',c['cloud'],o=.42))
 sun(p,1090,128,38,c['sun']); birds(p,831,238,.52,c['ink'],.24)
 # layered island and waterfront town
 p.append(P('M0 505 Q127 465 260 491 T496 473 T744 488 T986 459 T1280 465 L1280 600 L0 600Z',c['far'],o=.82))
 p.append(P('M0 538 Q140 490 286 515 T550 493 T788 508 T1040 479 T1280 491 L1280 615 L0 615Z',c['land'],o=.72))
 # compact connected old-town row on the left, roof terraces and varied details
 for i,(x,b,w,h,k) in enumerate([(-12,562,81,63,0),(55,554,74,82,1),(117,567,69,59,2),(177,551,76,81,3),(241,562,70,66,1),(300,545,77,89,0),(366,558,72,70,2),(428,568,72,58,1)]): house(p,x,b,w,h,c,k,i+4)
 # sea-curved promenade, glints, and small harbor vessels
 water(p,c,0,True)
 boat(p,505,632,.74,c,0); boat(p,757,665,.49,c,2); boat(p,944,624,.75,c,1); boat(p,1062,679,.43,c,0)
 # distinctive beacon: lower gallery, warm light panes and fan-shaped rays to sea
 lighthouse(p,1187,565,1.12,c)
 for a in [-18,-9,0,9,18]:
  yy=398+abs(a)*.45; Lx=1165+math.sin(math.radians(a))*72
  p.append(L(1187,399,Lx,yy,c['sun'],1.5,.19))
 # foreground quay and left-edge palm; title sky remains undisturbed
 palm(p,34,614,1.03,c['palm'],c['light'])
 p.append(P('M0 672 Q83 636 173 661 L222 720 L0 720Z','#a96159'))
 p.append(P('M0 691 Q93 658 180 680 L207 720 L0 720Z','#e4a078'))
 for x in range(14,177,31): p.append(L(x,688+(x%3)*4,x+15,717,c['roof'],2,.42))
 p.append(P('M1134 687 Q1205 659 1280 680 L1280 720 L1118 720Z',c['ink'],o=.42))
 return done(p)

def write_png(svg,path,w,h):
 handle=Rsvg.Handle.new_from_data(svg.encode()); surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); ctx=cairo.Context(surf); handle.render_cairo(ctx); surf.write_to_png(str(path)); surf.finish()
def build(sheet=None):
 ASSETS.mkdir(parents=True,exist_ok=True)
 for i,c in enumerate(SCENES):
  write_png(scene(c,i),ASSETS/f'coast{i}.png',1280,720); write_png(render_fg(c,i),ASSETS/f'fg{i}.png',1344,250)
 write_png(hero(SCENES[0]),ASSETS/'hero.png',1280,720)
 if sheet:
  dest=Path(sheet); dest.parent.mkdir(parents=True,exist_ok=True)
  from PIL import Image
  names=['coast0.png','coast1.png','coast2.png','hero.png']; out=Image.new('RGB',(1280,720),'#f0e8d7')
  for i,n in enumerate(names): out.paste(Image.open(ASSETS/n).convert('RGB').resize((640,360),Image.Resampling.LANCZOS),((i%2)*640,(i//2)*360))
  out.save(dest,optimize=True)
 print('Wrote 7 harbor PNGs'+(f' and QA sheet {sheet}' if sheet else ''))
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--sheet',metavar='FILE',help='also write a 2x2 review sheet at FILE'); build(ap.parse_args().sheet)
