RESP2 v1.3 Batch Lab Design 
 
Goal: ship v1.3 with the percent-sign fix, a real Excel Batch Lab, a usable Release page, a tighter About page, and packaged Windows artifacts. 
 
Requirements: 
- GJF header and link sections use a single percent sign. 
- EOF blank-line behavior stays correct. 
- Batch import reads Excel column 1 as SMILES and column 2 as filename. 
- Batch exposes output path, nproc, mem, basis sets, functional, solvent, charge, multiplicity, and extra keywords. 
- Failed rows do not stop the batch; failures are summarized. 
- Release explains its purpose and builds v130 output. 
- About uses tighter grouped layout. 
 
Architecture: resp2_core owns generation, workbook parsing, batch execution, and summaries; resp2_desktop owns Qt pages, dialogs, preview, result presentation, and release actions. 
 
Page design: Generate stays as the single-molecule path; Batch becomes Batch Lab with import, parameter, preflight, and result zones; Release shows purpose, version, build action, output paths, and logs; About uses grouped cards or blocks with tighter spacing. 
 
Core changes: fix build_gjf_text to emit single-percent directives, add Excel parsing for first-sheet first-two-column batch input, and add a batch runner that catches per-row exceptions and returns structured results. 
 
Testing: cover single-percent directives, EOF blank lines, Excel parsing, blank-row skipping, batch continuation, and batch summaries. 
 
Packaging: promote metadata and release outputs to v1.3 and v130, then ship a portable app folder and zip.
