#!/usr/bin/env python3
"""Compose the Parcelwing cover from the game's original art assets."""
import argparse
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
W, H, S = 1260, 1000, 2

def asset(name):
    im = Image.open(ASSETS / name).convert('RGBA')
    return im.crop(im.getbbox())

def paste_fit(canvas, im, width, xy, angle=0):
    height = round(im.height * width / im.width)
    im = im.resize((width*S, height*S), Image.Resampling.LANCZOS)
    if angle:
        im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(im, (round(xy[0]*S-im.width/2), round(xy[1]*S-im.height/2)))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    canvas = Image.new('RGBA', (W*S, H*S), '#8bd9d2')
    hero = Image.open(ASSETS / 'hero.png').convert('RGBA').resize((W*S, round(720*W/1280)*S), Image.Resampling.LANCZOS)
    canvas.alpha_composite(hero, (0, H*S-hero.height))
    # A translucent halo gives the courier a bright stage while retaining the coast.
    halo = Image.new('RGBA', canvas.size)
    ImageDraw.Draw(halo).ellipse((300*S, 250*S, 960*S, 830*S), fill=(250, 237, 190, 85))
    canvas.alpha_composite(halo)
    d = ImageDraw.Draw(canvas)
    # The dotted delivery path loops behind the courier and letters.
    points=[]
    for i in range(301):
        t=i/300*2*math.pi
        x=630+485*math.cos(t)
        y=540+160*math.sin(t)+36*math.sin(2*t)
        points.append((x,y))
    for i in range(0,len(points),6):
        x,y=points[i];r=4.3
        d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=(255,247,217,225))
    # Air currents and small illustrated stars echo the sprite's cream outlines.
    for box, start, end in [((75,325,300,418),195,333),((960,380,1190,468),205,340),((80,605,270,670),188,310),((1010,590,1190,660),210,345)]:
        d.arc(tuple(v*S for v in box),start,end,fill=(255,247,217,190),width=4*S)
    for x,y,r in [(160,300,10),(1078,300,11),(215,520,7),(1040,535,7),(330,285,6),(925,300,6)]:
        d.polygon([(x*S,(y-r)*S),((x+3)*S,(y-3)*S),((x+r)*S,y*S),((x+3)*S,(y+3)*S),(x*S,(y+r)*S),((x-3)*S,(y+3)*S),((x-r)*S,y*S),((x-3)*S,(y-3)*S)],fill=(255,250,224,235))
    paste_fit(canvas, asset('letter.png'), 165, (204, 515), 15)
    paste_fit(canvas, asset('letter.png'), 165, (1054, 508), -15)
    # Large raised-wing pose and the original navy-and-ivory logotype.
    paste_fit(canvas, asset('bird0.png'), 650, (630, 533))
    paste_fit(canvas, asset('wordmark.png'), 1060, (630, 145))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert('RGB').resize((W,H), Image.Resampling.LANCZOS).save(args.out)

if __name__ == '__main__':
    main()
