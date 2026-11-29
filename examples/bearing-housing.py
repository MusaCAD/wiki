#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-3.0-or-later
# Copyright (C) 2026 Pranay Kiran
# This example is also CC0: copy it into your own work without credit.
"""Write a dimensioned bearing housing on a plain sheet, without a title block.

python3 bearing-housing.py bearing-housing.musa
musacad --check bearing-housing.musa --window 0,0,400,270
musacad --plot bearing-housing.musa bearing-housing.pdf --paper A3 --landscape \
    --window 0,0,400,270 --scale 1:1

The views are drawn in millimetres at full size. Section A-A passes through the
central bore, not the mounting holes. Change the dimensions here to make a variant.
The drawing is a drafting example; its tolerances are illustrative.
"""
import math
import sys

WIDTH, DEPTH, THICKNESS = 120.0, 80.0, 24.0
CORNER_RADIUS = 8.0
BORE, RECESS, RECESS_DEPTH = 40.0, 52.0, 8.0
HOLE, COUNTERBORE, COUNTERBORE_DEPTH = 9.0, 15.0, 9.0
HOLE_INSET = 15.0
# No overrides: take arrow, precision, colours and text size from the style.
OVERRIDES = '0 0 2 1 3 2 0 0 0 0 0 0 0 0 0 0'


def drawing():
    records = ['MUSACAD 23', 'UNITS mm', 'CURRENT 0', 'LTSCALE 1']
    # Object, annotation, centre, hidden and hatch layers, all black on the sheet.
    for name, weight, linetype in [('OUTLINE', 35, 0), ('ANNOTATION', 18, 0),
                                    ('CENTRE', 13, 2), ('HIDDEN', 13, 1),
                                    ('SECTION', 13, 0)]:
        records.append(f'LAYER 0 0 0 {linetype} {weight} 1 0 0 {name}')
    records.append('DIMSTYLE 3 2 0 0.8 1.5 2 1 18 1 0 0 0 1 0 0 0 1 0 0 0 1 0 0 0 Standard')

    def props(layer):
        return f'{layer} 7 0 0 0 0 18'

    def line(a, b, layer=0):
        records.append(f'LINE {a[0]:g} {a[1]:g} {b[0]:g} {b[1]:g} {props(layer)}')

    def poly(points, layer=0):
        coords = ' '.join(f'{x:g} {y:g}' for x, y in points)
        records.append(f'POLYLINE 1 {len(points)} {coords} {props(layer)}')

    def circle(x, y, radius, layer=0):
        records.append(f'CIRCLE {x:g} {y:g} {radius:g} {props(layer)}')

    def text(x, y, value, size=3):
        records.append(f'TEXT {x:g} {y:g} {size:g} 0 0 {props(1)}\n{value}\n')

    def leader(tip, knee, value):
        records.append(f'LEADER {tip[0]:g} {tip[1]:g} {knee[0]:g} {knee[1]:g} 3 0 {props(1)}\n{value}\n')

    def dim(a, b, pos, kind=0, tol=0, upper=0, lower=0, suffix='', vertical=False):
        # v23 adds an axis angle; tolerance and suffix are part of the dimension.
        coords = ' '.join(f'{v:g}' for pair in (a, b, pos) for v in pair)
        angle = math.pi / 2 if vertical else 0
        overrides = OVERRIDES.replace('0 0 2', '8 0 3', 1) if tol == 5 else OVERRIDES
        records.append(f'DIM {kind} {coords} 0 {props(1)} {overrides} {tol} {upper:g} {lower:g} 0 0 {angle:g}\n\n{suffix}\n')
        records.append('')  # no text override: display the measured value

    def hatch(points, pattern="ANSI31", layer=4):
        coords = ' '.join(f'{x:g} {y:g}' for x, y in points)
        records.append(f'HATCH 1 {len(points)} {coords} 25 0 0 0 {props(layer)}\n{pattern}')

    def rounded_rectangle(x, y, w, h, r):
        line((x+r,y),(x+w-r,y)); line((x+w,y+r),(x+w,y+h-r))
        line((x+w-r,y+h),(x+r,y+h)); line((x,y+h-r),(x,y+r))
        for cx,cy,a in [(x+w-r,y+r,-90),(x+w-r,y+h-r,0),
                        (x+r,y+h-r,90),(x+r,y+r,180)]:
            records.append(f'ARC {cx:g} {cy:g} {r:g} {math.radians(a):g} {math.radians(a+90):g} {props(0)}')

    # Plan view, above the section so X positions line up.
    x,y = 42,154
    cx,cy = x+WIDTH/2,y+DEPTH/2
    rounded_rectangle(x,y,WIDTH,DEPTH,CORNER_RADIUS)
    circle(cx,cy,BORE/2);circle(cx,cy,RECESS/2)
    for hx in (x+HOLE_INSET,x+WIDTH-HOLE_INSET):
        for hy in (y+HOLE_INSET,y+DEPTH-HOLE_INSET):
            circle(hx,hy,HOLE/2);circle(hx,hy,COUNTERBORE/2)
            line((hx-11,hy),(hx+11,hy),2);line((hx,hy-11),(hx,hy+11),2)
    line((cx,y-6),(cx,y+DEPTH+6),2)
    line((x-8,cy),(x+WIDTH+8,cy),2)
    dim((x,y),(x+WIDTH,y),(cx,132))
    dim((x,y),(x,y+DEPTH),(20,cy),vertical=True)
    dim((x+HOLE_INSET,y+DEPTH-HOLE_INSET),(x+WIDTH-HOLE_INSET,y+DEPTH-HOLE_INSET),(cx,246))
    dim((x+WIDTH-HOLE_INSET,y+HOLE_INSET),(x+WIDTH-HOLE_INSET,y+DEPTH-HOLE_INSET),(180,cy),vertical=True)
    dim((x,y),(x+HOLE_INSET,y),(x+HOLE_INSET/2,143))
    dim((x+WIDTH,y),(x+WIDTH,y+HOLE_INSET),(172,y+HOLE_INSET/2),vertical=True)
    leader((x+2.34,y+DEPTH-2.34),(33,252),f'4X R{CORNER_RADIUS:g}')
    # Hole callout sits to the right, with room for both lines.
    leader((x+WIDTH-HOLE_INSET+5, y+DEPTH-HOLE_INSET+5),(204,240),f'4X %%c{HOLE:g} THRU')
    text(207,234,f'COUNTERBORE %%c{COUNTERBORE:g} X {COUNTERBORE_DEPTH:g} DEEP')
    text(207,228,'FROM TOP FACE')
    for ax in (x-9,x+WIDTH+9):
        line((ax,cy+10),(ax,cy-10))
        hatch([(ax,cy+10),(ax-1.3,cy+6),(ax+1.3,cy+6)], "SOLID", 0)
        text(ax-1,cy+13,'A',4)
    text(80,118,'TOP VIEW',3.5)

    # Section A-A: bore through the centre, recessed from the top.
    sy=59
    left=[(x,sy),(cx-BORE/2,sy),(cx-BORE/2,sy+THICKNESS-RECESS_DEPTH),
          (cx-RECESS/2,sy+THICKNESS-RECESS_DEPTH),(cx-RECESS/2,sy+THICKNESS),(x,sy+THICKNESS)]
    right=[(2*cx-px,py) for px,py in reversed(left)]
    for points in (left,right): hatch(points);poly(points)
    line((cx,sy-3),(cx,sy+THICKNESS+7),2)
    dim((cx-BORE/2,sy),(cx+BORE/2,sy),(cx,45),tol=5,upper=0.025,lower=0,suffix=' H7')
    # Prefix handled by a short leader so the linear section dimensions remain literal widths.
    leader((cx-RECESS/2,sy+THICKNESS),(75,103),f'%%c{RECESS:g} RECESS')
    dim((x+WIDTH,sy),(x+WIDTH,sy+THICKNESS),(190,sy+THICKNESS/2),vertical=True)
    dim((cx+RECESS/2,sy+THICKNESS-RECESS_DEPTH),(cx+RECESS/2,sy+THICKNESS),(174,sy+THICKNESS),vertical=True)
    records.append(f'DATUM {x+18} {sy} {x+18} {sy-17} 0 0 {props(1)} {OVERRIDES}\nA')
    records.append(f'FCF 2 {x+4} {sy+THICKNESS+7} 0 0 {props(1)} {OVERRIDES}\n\\U+23E5\n0.05')
    line((x+9,sy+THICKNESS),(x+9,sy+THICKNESS+7),1)
    text(75,28,'SECTION A-A',3.5)

    # End view: depth along the horizontal axis, thickness vertical.
    ex,ey=252,165
    poly([(ex,ey),(ex+DEPTH,ey),(ex+DEPTH,ey+THICKNESS),(ex,ey+THICKNESS)])
    for offset in (CORNER_RADIUS,DEPTH-CORNER_RADIUS):line((ex+offset,ey),(ex+offset,ey+THICKNESS))
    for radius in (BORE/2,):
        for sign in (-1,1):line((ex+DEPTH/2+sign*radius,ey),(ex+DEPTH/2+sign*radius,ey+THICKNESS),3)
    for sign in (-1,1):
        xx=ex+DEPTH/2+sign*RECESS/2
        line((xx,ey+THICKNESS-RECESS_DEPTH),(xx,ey+THICKNESS),3)
        line((xx,ey+THICKNESS-RECESS_DEPTH),(ex+DEPTH/2+sign*BORE/2,ey+THICKNESS-RECESS_DEPTH),3)
    for hy in (HOLE_INSET,DEPTH-HOLE_INSET):
        for sign in (-1,1):
            xx=ex+hy+sign*HOLE/2
            line((xx,ey),(xx,ey+THICKNESS-COUNTERBORE_DEPTH),3)
            bx=ex+hy+sign*COUNTERBORE/2
            line((bx,ey+THICKNESS-COUNTERBORE_DEPTH),(bx,ey+THICKNESS),3)
            line((xx,ey+THICKNESS-COUNTERBORE_DEPTH),(bx,ey+THICKNESS-COUNTERBORE_DEPTH),3)
    line((ex+DEPTH/2,ey-7),(ex+DEPTH/2,ey+THICKNESS+7),2)
    text(273,151,'END VIEW',3.5)
    text(220,123,'BEARING HOUSING',5)
    text(220,113,'All dimensions in mm. Scale 1:1 on A3.')
    text(220,102,'Material: aluminium 6061-T6.')
    text(220,94,'General tolerance: +/-0.1 mm; angles +/-0.5 deg.')
    text(220,86,'Bore: %%c40 H7, 40.000 to 40.025 mm.')
    text(220,78,'Bore surface finish: Ra 1.6 um.')
    text(220,70,'Other machined surfaces: Ra 3.2 um.')
    text(220,62,'Break sharp edges 0.5 X 45%%d. Remove burrs.')
    text(220,54,'Bore and recess centred on the plate.')
    text(220,42,'DRAFTING EXAMPLE',3.5)
    text(220,34,'Check the design and tolerances before manufacture.')
    records.append('END')
    return '\n'.join(records)+'\n'


if __name__ == '__main__':
    path=sys.argv[1] if len(sys.argv)>1 else 'bearing-housing.musa'
    with open(path,'w',encoding='utf-8') as f:
        f.write(drawing())
    print(f'wrote {path}')
