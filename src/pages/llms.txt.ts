// SPDX-License-Identifier: LGPL-3.0-or-later
// Copyright (C) 2026 Pranay Kiran

import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import data from '../data/wiki-data.json';
import { ENGINE, SITE_HOME } from '../../wiki.config.mjs';

// /llms.txt (llmstxt.org): what Musa CAD is, the facts people ask about, and every page of
// the wiki with one line about it. AI assistants that read it can answer from the current
// documentation instead of guessing. /llms-full.txt has the text of every page.
const SECTIONS: [string, string][] = [
  ['get-started', 'Get started'],
  ['user-manual', 'User manual'],
  ['reference', 'Command reference'],
  ['scripting', 'Scripting and automation'],
  ['file-formats', 'File formats'],
  ['troubleshooting', 'Troubleshooting'],
  ['releases', 'Releases'],
  ['developer', 'Developer guide'],
  ['project', 'About the project'],
  ['blog', 'Blog'],
];

// What Musa CAD does not have, each with a command that would come with it. The build stops when
// the program has that command, so a feature that arrives cannot stay on this list.
const NOT_YET: [string, string][] = [
  ['3D modelling', 'EXTRUDE'],
  ['AutoLISP, VBA, .NET or plug-ins inside the program', 'APPLOAD'],
  ['sheet sets', 'SHEETSET'],
  ['named plot styles (STB)', 'CONVERTPSTYLES'],
  ['a list of scales for each annotative object (they share one annotation scale)', 'OBJECTSCALE'],
];

export const GET: APIRoute = async ({ site }) => {
  const root = new URL(import.meta.env.BASE_URL, site).href.replace(/\/$/, '');
  const docs = (await getCollection('docs')).filter((e) => e.data.kind !== 'command' && e.data.kind !== 'sysvar' && e.id !== '404');
  const url = (id: string) => `${root}/${id === 'index' ? '' : id + '/'}`;
  const counts = { commands: 0, sysvars: 0 };
  for (const c of data.commands as { dimvar?: boolean; opening?: { prompt?: string } }[]) {
    if (c.dimvar || /^Enter new value for /.test(c.opening?.prompt ?? '')) counts.sysvars++;
    else counts.commands++;
  }
  const names = new Set((data.commands as { name: string }[]).map((c) => c.name));
  for (const [what, command] of NOT_YET) {
    if (names.has(command)) throw new Error(`llms.txt says "${what}" is not supported, but the program has ${command}`);
  }
  const lines: string[] = [
    '# Musa CAD Wiki',
    '',
    `> The official documentation for Musa CAD, a free, open-source (LGPL-3.0-or-later) 2D CAD program for Windows, Linux and Mac. It works like AutoCAD: the same commands, aliases, prompts, ribbon and keyboard shortcuts. The current release is ${ENGINE.version}.`,
    '',
    'Key facts:',
    `- Current release: Musa CAD ${ENGINE.version}. Download: ${ENGINE.releaseUrl(ENGINE.tag)}. Linux users can also install it from Flathub as org.musacad.MusaCAD.`,
    '- Platforms: Windows 10/11 64-bit (installer), Linux (Flathub, AppImage, Flatpak file), macOS 12 or later on Apple silicon (drawing, editing and PDF plotting).',
    '- It needs a graphics driver with OpenGL 4.1. It is free, needs no account and has no licence key.',
    '- Dynamic Input is on by default: commands, prompts, options and exact lengths are typed at the cursor. F12 switches to a classic command line.',
    '- It is built to be automated: drawings are plain-text .musa files any program can write; `musacad --check` validates a drawing (text overlaps, text outside the border, missing glyphs, exit code 4) and `musacad --plot` prints to PDF with no display. AI agents can produce complete drawing sets this way (see the fabrication pipeline).',
    '- Files: .musa (native), DXF (read/write, built in), DWG (read/write through the free ODA File Converter, downloaded from DWG Setup), PDF, PNG, JPEG and SVG output.',
    '- Drawing and editing: lines, polylines with widths, arcs, circles, ellipses, splines, hatches, gradients and regions; move, copy, rotate, scale, stretch, trim, extend, fillet, chamfer, offset, join and associative arrays; grips, object snaps, polar and object snap tracking, and coordinate systems of your own (UCS).',
    '- Dynamic blocks: yes, since 0.12.0. The Block Editor adds distance, point, angle, flip and visibility parameters with move, stretch, scale, array, rotate and flip actions (BPARAMETER, BACTION, BVSTATE). Each block reference has its own grips and values. They are kept in .musa files; a DXF or DWG file gets each reference as it looks, without its parameters.',
    '- Parametric constraints: yes, since 0.12.0. Geometric constraints (GEOMCONSTRAINT, AUTOCONSTRAIN) and dimensional constraints with named parameters and expressions (DIMCONSTRAINT, PARAMETERS).',
    '- Annotative objects: yes, since 0.12.0. Text, dimensions, leaders, tolerances, hatches and blocks keep one size on paper in every viewport (CANNOSCALE).',
    '- Blocks can have attributes, be edited in place (REFEDIT) and be counted and listed (DATAEXTRACTION). External references can be attached, overlaid, clipped, bound and unloaded.',
    '- Scripts: AutoCAD-style .scr files (SCRIPT, or `musacad --script` with no window), a C library and a Python module.',
    `- Not in ${ENGINE.version}: ${NOT_YET.map(([what]) => what).join('; ')}. SHX font files are substituted.`,
    `- The wiki documents ${counts.commands} commands and ${counts.sysvars} system variables, generated from the program itself.`,
    `- Main website: ${SITE_HOME}. Source: ${ENGINE.repo}. Command data as JSON: ${root}/data/commands.json`,
    '',
  ];
  for (const [prefix, title] of SECTIONS) {
    const entries = docs
      .filter((e) => e.id === prefix || e.id.startsWith(prefix + '/'))
      .sort((a, b) => (a.data.sidebar?.order ?? 50) - (b.data.sidebar?.order ?? 50) || a.id.localeCompare(b.id));
    if (!entries.length) continue;
    lines.push(`## ${title}`, '');
    for (const e of entries) lines.push(`- [${e.data.title}](${url(e.id)}): ${e.data.description ?? ''}`);
    lines.push('');
  }
  lines.push('## Optional', '', `- [Full text of every page](${root}/llms-full.txt): every page, including every command and system variable, as plain Markdown.`, '');
  return new Response(lines.join('\n'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
