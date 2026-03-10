# RESP2 v1.2 Mission Control Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:executing-plans to implement this plan. Steps use checkbox syntax for tracking.

**Goal:** Build the PySide6 Mission Control desktop rewrite, move generation logic into a shared core module, fix EOF blank lines, and ship v1.2 release artifacts.

**Architecture:** Split the current single-file app into a UI-agnostic core package plus a PySide6 desktop shell. Keep the CLI path, but route both CLI and GUI through the same core service so formatting and validation behavior stay consistent.

**Tech Stack:** Python 3.10, RDKit, PySide6, pytest, PyInstaller

---

## Chunk 1: Core Extraction and GJF Formatting

### Task 1: Add failing tests for GJF formatting
**Files:**
- Create: `tests/test_gjf_core.py`
- Modify: `requirements.txt` if pytest is missing

- [ ] Step 1: Write tests for route line generation, link1 spacing, and EOF blank lines.
- [ ] Step 2: Run `python -m pytest tests/test_gjf_core.py -v` and confirm failure for the current monolithic implementation.
- [ ] Step 3: Commit with `git add tests/test_gjf_core.py` and `git commit -m test:add_gjf_core_regressions`.

### Task 2: Extract the core module
**Files:**
- Create: `resp2_core/__init__.py`
- Create: `resp2_core/generator.py`
- Modify: `resp2_gui.py`
- Test: `tests/test_gjf_core.py`

- [ ] Step 1: Move canonicalization, naming, route building, GJF text building, and file writing into `resp2_core/generator.py`.
- [ ] Step 2: Make `build_gjf_text` explicitly preserve two trailing blank lines at EOF.
- [ ] Step 3: Re-run `python -m pytest tests/test_gjf_core.py -v` until green.
- [ ] Step 4: Commit with `git add resp2_core tests/test_gjf_core.py resp2_gui.py` and `git commit -m feat:extract_resp2_core`.

## Chunk 2: PySide6 Desktop Shell

### Task 3: Add failing smoke coverage for the new desktop entry path
**Files:**
- Create: `tests/test_cli_entry.py`
- Modify: `resp2_gui.py` or new entry module

- [ ] Step 1: Add tests that CLI batch mode still produces output through the shared core.
- [ ] Step 2: Run `python -m pytest tests/test_cli_entry.py -v` and confirm the test fails before the refactor is complete.
- [ ] Step 3: Commit with `git add tests/test_cli_entry.py` and `git commit -m test:add_cli_entry_coverage`.

### Task 4: Build the PySide6 Mission Control UI
**Files:**
- Create: `resp2_app/__init__.py`
- Create: `resp2_app/theme.py`
- Create: `resp2_app/main_window.py`
- Create: `resp2_app/views/generate_view.py`
- Create: `resp2_app/views/batch_view.py`
- Create: `resp2_app/views/history_view.py`
- Create: `resp2_app/views/release_view.py`
- Create: `resp2_app/views/about_view.py`
- Modify: `resp2_gui.py`

- [ ] Step 1: Create the left-rail Mission Control shell with stacked pages and a preview panel.
- [ ] Step 2: Wire Generate and Batch pages to the shared core without blocking the UI.
- [ ] Step 3: Add history restore and release status surfaces.
- [ ] Step 4: Run focused smoke commands and manual verification.
- [ ] Step 5: Commit with `git add resp2_app resp2_gui.py` and `git commit -m feat:add_pyside6_mission_control_ui`.

## Chunk 3: Versioning and Release

### Task 5: Update v1.2 metadata and build pipeline
**Files:**
- Modify: `VERSION`
- Modify: `README.md`
- Modify: `RELEASE_PROCESS.md`
- Modify: `build_release.py`
- Modify: `bump_version.py`
- Create or modify: `RESP2_v120_portable.spec` and related spec files

- [ ] Step 1: Update version strings to v1.2 / v120.
- [ ] Step 2: Ensure the build script targets the new PySide6 portable layout and zip name.
- [ ] Step 3: Run release smoke checks and commit with `git add VERSION README.md RELEASE_PROCESS.md build_release.py bump_version.py *.spec` and `git commit -m chore:prepare_v120_release`.

## Chunk 4: Verification

### Task 6: End-to-end verification and release build
**Files:**
- Output only under `dist/`, `build/`, and `releases/`

- [ ] Step 1: Run `python -m pytest tests -v`.
- [ ] Step 2: Run `python resp2_gui.py --batch --smiles CCO --filename ethanol_verify --title Ethanol_verify --outdir verify_out`.
- [ ] Step 3: Run the v1.2 release build and confirm the portable directory and zip are produced.
- [ ] Step 4: Inspect the generated GJF to verify two blank lines at EOF.
- [ ] Step 5: Commit final verified changes with `git add -A` and `git commit -m release:v120_mission_control`. 
