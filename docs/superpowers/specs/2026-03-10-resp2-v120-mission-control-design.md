# RESP2 v1.2 Mission Control Dashboard Design

Goal: Replace the Tkinter GUI with a PySide6 desktop app, keep CLI support through a shared core layer, fix the GJF EOF blank-line bug, and ship shareable Windows release artifacts for v1.2 / v120.

Architecture
- Core layer: SMILES canonicalization, naming, 3D generation, route lines, GJF text, file writing, validation. No Qt dependency.
- Desktop layer: PySide6 Widgets shell with navigation, form state, preview panels, async tasks, history, and release UX.

UI Structure
- Left rail: Generate, Batch, History, Release, About.
- Center workspace: active form or queue.
- Right panel: route preview, GJF preview, validation, status.

Visual Direction
- Geometric Mission Control with mint, mist blue, warm off-white, and restrained orange.
- Young, optimistic, precise, lightly game-like, not childish.

Key Rules
- Preserve one blank line before first --link1--.
- Preserve two blank lines before second --link1--.
- Preserve two blank lines at EOF.
- Route GUI and CLI through the same core generation logic.

Testing
- Add automated core tests for route lines, GJF structure, blank-line placement, EOF behavior, and validation failures.
- Use manual verification plus build smoke tests for the GUI.

Release
- Primary outputs: portable dist folder, release folder, and release zip.
- Single-file exe is optional secondary output.

Success Criteria
- Working PySide6 GUI replaces Tkinter.
- GJF files always end with two blank lines.
- v1.2 build produces a portable exe directory and zip archive.
