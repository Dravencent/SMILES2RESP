# RESP2 Gaussian GJF Generator v1.2 
 
RESP2 is a desktop tool for building Gaussian GJF files from SMILES with RDKit. v1.2 moves generation logic into a shared core layer, fixes the EOF blank-line bug, and introduces a PySide6 Mission Control desktop shell. 
 
## Core workflow 
- Parse SMILES with RDKit and build 3D coordinates. 
- Write the optimization step and two RESP2 link1 single-point steps. 
- Preserve one blank line before the first --link1--, two blank lines before the second --link1--, and two blank lines at EOF. 
 
## CLI example 
python resp2_gui.py --batch --smiles CCO --filename ethanol_v120 --title Ethanol_v120 --outdir verify_out 
 
## Release outputs 
- dist/RESP2_v120_portable/ 
- releases/RESP2_v120_timestamp/ 
- releases/RESP2_v120_timestamp.zip
