<!-- SPDX-License-Identifier: LGPL-3.0-or-later -->
<!-- Copyright (C) 2026 Pranay Kiran -->

# Example drawings

Every `.musa` here (and every `.py` program that writes one) is plotted by the pinned Musa CAD release at build time
(`scripts/render-examples.mjs`) and embedded by `<Figure id="...">`. A drawing that stops
plotting fails the build.

- `<id>.musa` — the drawing, or `<id>.py` — a program that writes it (run as `python3 -I <id>.py <out.musa>`). CC0 except the SHF08 example (see LICENSE).
- `<id>.plotargs` — optional, one line of `musacad --plot` options for the render
  (default `--paper A4 --landscape`).

The files use the native text format. Older format versions load in every newer release, so an
example written in a simple early version keeps rendering across releases; the version the
file declares is the version it was written in, not the version it was last rendered with.

`shf08_shaft_holder.musa` is the audited SHF08 shaft holder drawing. Its plot settings
show the drawing alone; `shf08_shaft_holder_sheet.musa` is the identical source with
settings for the whole A4 portrait sheet. Both are plotted at 2:1.
The generator in `provenance/shf08/` needs FreeCAD and fabrication_pipeline v0.17.2;
it is published as source and never run by the wiki build.

Model: SHF08, FreeCAD Parts Library, CC BY 3.0. The derived drawings retain that
credit; they are not CC0. The generator is LGPL-3.0-or-later. See the provenance
README for the model link and checksum.
