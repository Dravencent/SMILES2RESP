# RESP2 Gaussian GJF Generator v1.0

A desktop tool for building RESP2-oriented Gaussian GJF files from SMILES with RDKit.

## Core Workflow

- Parse SMILES with RDKit and build 3D coordinates.
- Write the optimization job with default header:
  %nprocshared=96
  %mem=384GB
  %chk=opt.chk
  # B3LYP/TZVP em=GD3BJ opt
- Append two RESP2 single-point link1 sections for gas and solvated phases.
- Keep strict blank-line rules:
  - line 5 and line 7 are blank
  - one blank line before the first --link1--
  - two blank lines before the second --link1--
  - two blank lines at EOF

## GUI Features

- SMILES input, filename, title line, charge, multiplicity, memory, core count.
- Shared functional and extra keywords, separate opt/sp basis selection.
- RESP2 solvent selector for the second link1 job.
- Preview panel, batch center, recent history, theme switch.

## CLI Example

python resp2_gui.py --batch --smiles CCO --filename ethanol_test --title Ethanol_RESP2 --outdir verify_out

## Repository Plan

- Local repo: D:\Doctor\Code\RESP2
- Recommended future remote: Dravencent/RESP2
- Keep SMILE2gjf in its own repo to avoid mixed tags and release assets.
