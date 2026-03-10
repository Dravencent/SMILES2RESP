# README Homepage Refresh Implementation Plan
 
> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking. 
 
**Goal:** Rewrite the GitHub homepage README so download-first users can quickly understand the software and find the latest release. 
 
**Architecture:** Replace the current developer-leaning README with a product-style landing page for GitHub. Keep release links, quick-start usage, Excel batch format, and output expectations near the top, and compress developer-focused instructions into a short final section. 
 
**Tech Stack:** Markdown, GitHub Releases links, existing RESP2 desktop distribution outputs 
 
---  
 
## Chunk 1: README rewrite 
 
### Task 1: Replace homepage content with download-first structure 
 
**Files:** 
- Modify: `README.md` 
- Review: `RELEASE_NOTES_v130.md` 
 
- [ ] **Step 1: Draft the new README structure** 
Use sections for overview, downloads, quick start, Excel batch format, features, output description, and developer notes. 
 
- [ ] **Step 2: Replace outdated version references** 
Ensure all copy references `v1.3` and the current release zip instead of `v1.2` or `v120`. 
 
- [ ] **Step 3: Keep developer information brief** 
Limit local-run notes to a short section at the end. 
 
- [ ] **Step 4: Verify rendered readability** 
Read the Markdown source to confirm section order, link targets, and short-paragraph flow. 
 
### Task 2: Remove temporary release-helper clutter from the repo root 
 
**Files:** 
- Delete: temporary helper files created during release publishing 
- Preserve: user files such as `FEC.gjf` 
 
- [ ] **Step 1: Remove temporary helper files** 
Delete stray `run_*.cmd`, malformed helper filenames, and token-upload scratch files created during GitHub release publishing. 
 
- [ ] **Step 2: Re-check git status** 
Confirm only intentional documentation changes remain, aside from user-owned local files.
