<!-- SPDX-License-Identifier: LGPL-3.0-or-later -->
<!-- Copyright (C) 2026 Pranay Kiran -->

# SHF08 drawing source

`make_drawing.py` records the drafting decisions and runs fabrication_pipeline v0.17.2.
It is provided as source, not run during the wiki build. It needs Python 3.12,
headless FreeCAD 1.1.1, the pipeline's built `tools/bin/musa_plot`, and Poppler.
Use the FreeCAD path configured in the pipeline's `src/common.py`.

Place the pipeline checkout in `fabrication_pipeline/` beside the script, or set
`FABPIPE` to its path. Place the model in `model/SHF08.FCStd`. The supplied template
belongs in `template/template_musacad.musa`. Then run `python3 make_drawing.py`.
Set `MUSACAD` to the Musa CAD executable if it is not on PATH.

Model: SHF08, [FreeCAD Parts Library](https://github.com/FreeCAD/FreeCAD-library/tree/master/Mechanical%20Parts/Mountings/SHF08),
[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
[Download the model](https://raw.githubusercontent.com/FreeCAD/FreeCAD-library/master/Mechanical%20Parts/Mountings/SHF08/SHF08.FCStd).
SHA-256: `73354b227dcb51427df83e169306b465f171e9c48e9f34be39f33732bd902a13`.
The drawing adds views, dimensions, tolerances and fabrication notes to this model.
The model and derived drawing are not covered by the wiki's CC0 dedication.
The generator is LGPL-3.0-or-later.
