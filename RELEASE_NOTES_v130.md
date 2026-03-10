RESP2 v1.3 Release Notes 
 
Highlights: 
- Fixed Gaussian directive formatting so GJF files now use a single percent sign in the header and both --link1-- sections. 
- Preserved the corrected trailing blank-line behavior at the end of generated files. 
- Added a usable Batch Lab desktop workflow with Excel import, shared chemistry settings, preflight checks, and row-by-row result reporting. 
- Batch generation now skips failed rows instead of aborting the whole run, and reports failure reasons in the result table. 
- Improved the Release page with version-aware packaging feedback and improved the About page with tighter grouped layout. 
 
Verification: 
- Automated tests passed. 
- Source CLI smoke test passed. 
- Packaged executable smoke test passed. 
 
Distribution artifacts: 
- Portable Windows build folder: releases/RESP2_v130_20260310_1855 
