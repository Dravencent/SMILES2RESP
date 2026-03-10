RESP2 v1.3 Batch Lab Implementation Plan 
 
Goal: ship v1.3 with corrected Gaussian directives, a real Excel Batch Lab, a usable Release page, a tighter About page, and packaged Windows release artifacts. 
 
Architecture: keep core logic in resp2_core and UI logic in resp2_desktop. Extend the core with workbook parsing and batch execution helpers, then wire them into the Qt shell. 
 
Files: resp2_core/generator.py, resp2_desktop.py, resp2_gui.py, build_release.py, VERSION, requirements.txt, tests/test_gjf_core.py, tests/test_batch_core.py, RESP2_v130_portable.spec. 
 
Chunk 1: add a failing test for single-percent directives, run it red, fix build_gjf_text minimally, rerun green, commit. 
Chunk 2: add failing tests for Excel parsing and batch continuation, implement workbook parsing with openpyxl and a resilient batch runner, rerun tests, commit. 
Chunk 3: replace the placeholder Batch page with an interactive Batch Lab, connect it to the core parser and runner, verify with one valid row and one invalid row, commit. 
Chunk 4: upgrade the Release page to target v130 and show output paths and logs, then tighten About into grouped blocks or cards, verify manually, commit. 
Chunk 5: promote metadata to v1.3 and v130, add or rename RESP2_v130_portable.spec, run py_compile, pytest, smoke checks, build_release.py --tag v130, verify packaged behavior, commit.
