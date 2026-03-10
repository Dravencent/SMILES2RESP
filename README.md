# RESP2 Gaussian GJF Generator v1.1 
 
A desktop tool for building RESP2-oriented Gaussian GJF files from SMILES with RDKit. 
 
## Core Workflow 
 
- Parse SMILES with RDKit and build 3D coordinates. 
- Write the optimization job with default header: 
  %nprocshared=96 
  %mem=384GB 
  %chk=opt.chk 
  # B3LYP/TZVP em=GD3BJ opt 
- Append gas-phase and solvated single-point link1 sections for RESP2. 
- Keep strict blank-line rules: one blank line before the first --link1--, two blank lines before the second --link1--, and two blank lines at EOF. 
 
## UI Direction in v1.1 
 
- Younger and cleaner visual language with low-saturation teal and stone colors. 
- Monument Valley style geometry mood plus Duolingo-like forward momentum, without looking childish. 
- Mission-style generate page, route preview, output preview, batch center, history, and profiles. 
 
## CLI Example 
 
python resp2_gui.py --batch --smiles CCO --filename ethanol_test --title Ethanol_RESP2 --outdir verify_out 
 
## Repository Plan 
 
- Local repo: D:\Doctor\Code\RESP2 
- Recommended future remote: Dravencent/RESP2 
- Keep SMILE2gjf in its own repo to avoid mixed tags and release assets. 
