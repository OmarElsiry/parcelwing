#!/usr/bin/env python3
"""Render Parcelwing's original vector wordmark using the bundled Lilita One font."""
from pathlib import Path
import gi
gi.require_version('Rsvg', '2.0')
from gi.repository import Rsvg
import cairo
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

root = Path(__file__).resolve().parent.parent
font = TTFont(root / 'src' / 'LilitaOne-Regular.ttf')
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
metrics = font['hmtx'].metrics
pen = SVGPathPen(glyphs)
bounds = BoundsPen(glyphs)
x = 0
for ch in 'Parcelwing':
    name = cmap[ord(ch)]
    glyphs[name].draw(TransformPen(pen, (1, 0, 0, 1, x, 0)))
    glyphs[name].draw(TransformPen(bounds, (1, 0, 0, 1, x, 0)))
    x += metrics[name][0] - 13
xmin, ymin, xmax, ymax = bounds.bounds
scale = 1000 / (xmax - xmin)
path = pen.getCommands()
# Glyph outlines share a transform, so all colored layers register precisely.
transform = f'translate(100 280) rotate(-3) scale({scale:.8f} {-scale:.8f}) translate({-xmin} {-ymin})'
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="400" viewBox="0 0 1200 400">
<g transform="translate(0 40)" stroke-linejoin="round" stroke-linecap="round">
  <path d="M35 200 L81 196 M29 219 L69 216 M35 238 L61 236" fill="none" stroke="#d74c34" stroke-width="9"/>
  <g transform="translate(12 16)"><g transform="{transform}"><path d="{path}" fill="#d74c34" stroke="#d74c34" stroke-width="55" paint-order="stroke"/></g></g>
  <g transform="{transform}"><path d="{path}" fill="#153447" stroke="#fff1d1" stroke-width="55" paint-order="stroke"/></g>
  <path d="M1044 116 C1083 85 1116 68 1164 64 C1148 79 1133 89 1118 94 C1145 90 1161 90 1175 94 C1150 113 1122 121 1091 121" fill="#fff1d1" stroke="#153447" stroke-width="6"/>
  <path d="M1091 115 Q1125 99 1151 91" fill="none" stroke="#d74c34" stroke-width="6"/>
</g></svg>'''
handle = Rsvg.Handle.new_from_data(svg.encode())
surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1200, 400)
rect = Rsvg.Rectangle(); rect.x, rect.y, rect.width, rect.height = 0, 0, 1200, 400
handle.render_document(cairo.Context(surface), rect)
surface.write_to_png(str(root / 'assets' / 'wordmark.png'))
