#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-3.0-or-later
# Copyright (C) 2026 Pranay Kiran
"""Check the plain-sheet example with fabrication_pipeline and MusaCAD.

Run after npm run render:
  python3 scripts/audit-bearing-housing.py /path/to/fabrication_pipeline

This checks the drawing, not a 3D model or manufacturing process. Title-block,
assembly, parts-list and pictorial checks do not apply to this plain-sheet example.
The end view is retained to demonstrate hidden lines. No findings are waived.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(sys.argv[1]).resolve() / 'src'))
import common
import layout_check
import verify

source = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT / 'public/examples/bearing-housing.musa'
text = source.read_text()
# The pipeline normally identifies annotations by its magenta property string.
# This drawing uses a dedicated black layer; change classification, not the ink.
layout_check.P_ANNO = '1 7 0 0 0 0 18'
findings = layout_check.check_sheet(text, (0, 0, 400, 270), unit_mm=1)

# Independent drawing requirements, not values extracted from the generated file.
notes = [
    '4X R8', '4X %%c9 THRU', 'COUNTERBORE %%c15 X 9 DEEP',
    'FROM TOP FACE', '%%c52 RECESS',
    'All dimensions in mm. Scale 1:1 on A3.',
    'Material: aluminium 6061-T6.',
    'General tolerance: +/-0.1 mm; angles +/-0.5 deg.',
    'Bore: %%c40 H7, 40.000 to 40.025 mm.',
    'Bore surface finish: Ra 1.6 um.',
    'Other machined surfaces: Ra 3.2 um.',
    'Break sharp edges 0.5 X 45%%d. Remove burrs.',
    'Bore and recess centred on the plate.',
]
claims = [{'kind': 'note', 'text': n, 'where': ''} for n in notes]
dims = common.dump_dims(source)
findings += verify.check_sheet({}, {}, text, dims=dims, bbox=(120, 80, 24), claims=claims)
expected = [120, 80, 90, 50, 15, 15, 40, 24, 8]
if len(dims) != len(expected):
    findings.append({'kind': 'dimension count', 'found': len(dims)})
for d, value in zip(dims, expected):
    label = f'{value:.2f}' if value != 40 else '40.000 H7 +0.025'
    if abs(d['measure'] - value) > 1e-6 or d['label'] != label:
        findings.append({'kind': 'dimension', 'expected': label, 'found': d})

# verify.py does not read native DATUM/FCF records. Check their structure and
# attachment here; MusaCAD's check below checks their rendered text and lines.
lines = text.splitlines()
frames = [(l.split()[1:], lines[i+1:i+3]) for i,l in enumerate(lines) if l.startswith('FCF ')]
datums = [(l.split()[1:], lines[i+1]) for i,l in enumerate(lines) if l.startswith('DATUM ')]
if len(frames) != 1 or list(map(float, frames[0][0][:4])) != [2, 46, 90, 0] or frames[0][1] != ['\\U+23E5', '0.05']:
    findings.append({'kind': 'flatness frame', 'found': frames})
if len(datums) != 1 or datums[0][0][:4] != ['60', '59', '60', '42'] or datums[0][1] != 'A':
    findings.append({'kind': 'datum A on bottom face', 'found': datums})
native_dims = [l.split()[1:] for l in lines if l.startswith('DIM ')]
if len(native_dims) == 9 and native_dims[6][31:34] != ['5', '0.025', '0']:
    findings.append({'kind': 'bore limits', 'found': native_dims[6][31:34]})

engine = ROOT / '.cache/engine/0.10.0/squashfs-root/AppRun'
proc = subprocess.run([str(engine), '--check', str(source), '--window', '0,0,400,270', '--lines', '--json'], capture_output=True, text=True)
check = json.loads(proc.stdout)
if proc.returncode or check['problems_found']:
    findings.append({'kind': 'MusaCAD text and line check', 'found': check})

output = ROOT / '.cache/bearing-housing-audit'
output.mkdir(exist_ok=True)
plot = common.run_musa_plot(source, output / 'pipeline.pdf', scale=(1,1), window=(0,0,400,270), paper='A3', orientation='landscape')
if abs(float(plot['mm_per_unit']) - 1) > 0.0001:
    findings.append({'kind': 'scale', 'found': plot})
for pdf in (output / 'pipeline.pdf', ROOT / 'public/examples/bearing-housing.pdf'):
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    size = next(l for l in info.splitlines() if l.startswith('Page size:')).split()
    if abs(float(size[2])-1190.55)>1 or abs(float(size[4])-841.89)>1:
        findings.append({'kind': 'A3 landscape paper', 'found': str(pdf)})
report = {'scope': 'Plain-sheet drawing checks; no model, assembly or title block.', 'findings': findings, 'dimensions': dims, 'pipeline_plot': plot, 'MusaCAD': check}
(output / 'report.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report, indent=2))
sys.exit(bool(findings))
